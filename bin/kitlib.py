"""Shared helpers for kueche and bonleiste (Python 3.8+, stdlib only)."""
import datetime as dt
import json
import os
import subprocess
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("RATATOUILLE_CONFIG", Path.home() / ".config" / "ratatouille"))
LEGACY_CONFIG_DIR = Path.home() / ".config" / "beads-agent-kit"
STATE_DIR = Path(os.environ.get("RATATOUILLE_STATE", Path.home() / ".local" / "state" / "ratatouille"))
REPOS_FILE = CONFIG_DIR / "repos"
SETTINGS_FILE = CONFIG_DIR / "config"
STANDARD_DIR = CONFIG_DIR / "hausstandard"
ROLES = ("kuechenchef", "koch", "abschmecker")


def read_repos(cli_repos=()):
    """Returns [(path, is_planning)] from explicit paths or the repo list."""
    if cli_repos:
        return [(Path(os.path.expanduser(r)), False) for r in cli_repos]
    repos = []
    if REPOS_FILE.exists():
        for line in REPOS_FILE.read_text().splitlines():
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            planning = line.startswith("planning:")
            if planning:
                line = line[len("planning:"):].strip()
            repos.append((Path(os.path.expanduser(line)), planning))
    if not repos and (Path.cwd() / ".beads").is_dir():
        repos.append((Path.cwd(), False))
    return repos


def planning_repo():
    for path, planning in read_repos():
        if planning:
            return path
    return None


def settings():
    """key=value settings from the config file; lines starting with '#' are comments."""
    out = {}
    if SETTINGS_FILE.exists():
        for line in SETTINGS_FILE.read_text().splitlines():
            line = line.strip()
            if "=" not in line or line.startswith("#"):
                continue
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def ticket_link(ref, cfg=None):
    if not ref:
        return ""
    if ref.startswith(("http://", "https://")):
        return ref
    tpl = (cfg if cfg is not None else settings()).get("ticket_url", "")
    return tpl.replace("{ref}", ref) if "{ref}" in tpl else ""


def bd(repo, *args, json_out=True, check=True):
    cmd = ["bd", "-C", str(repo), *args] + (["--json"] if json_out else [])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60,
                       env={**os.environ, "BD_NON_INTERACTIVE": "1"})
    if check and r.returncode != 0:
        msg = (r.stderr or r.stdout).strip().splitlines()
        raise RuntimeError(msg[-1] if msg else "bd failed: " + " ".join(args))
    if not json_out:
        return r.stdout.strip()
    out = r.stdout.strip()
    for start in ("[", "{"):
        if start in out:
            return json.loads(out[out.index(start):])
    return []


def parse_time(s):
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None


def last_workday(today=None):
    """Start of the previous working day (Monday -> Friday)."""
    today = today or dt.date.today()
    back = {0: 3, 6: 2}.get(today.weekday(), 1)
    return today - dt.timedelta(days=back)


def find_issue(issue_id, repos=None):
    """Returns (repo, issue) for an ID, searching the given or configured repos."""
    for repo, _ in repos or read_repos():
        if not (repo / ".beads").is_dir():
            continue
        try:
            res = bd(repo, "show", issue_id)
        except RuntimeError:
            continue
        issue = res[0] if isinstance(res, list) and res else res
        if isinstance(issue, dict) and issue.get("id") == issue_id:
            return repo, issue
    return None, None


def standard_for(repo):
    """Hausstandard (Definition of Done) for a repo: <repo-name>.md, else default.md."""
    for name in (Path(repo).name + ".md", "default.md"):
        f = STANDARD_DIR / name
        if f.exists():
            return f, f.read_text()
    return None, ""


JOURNAL = STATE_DIR / "laeufe.jsonl"


def journal_add(entry):
    """Append one finished run (one JSON line). Never raises: bookkeeping must not break a run."""
    try:
        JOURNAL.parent.mkdir(parents=True, exist_ok=True)
        with open(JOURNAL, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass


def journal_read():
    runs = []
    try:
        for line in JOURNAL.read_text(encoding="utf-8").splitlines():
            try:
                runs.append(json.loads(line))
            except ValueError:
                continue
    except OSError:
        pass
    return runs
