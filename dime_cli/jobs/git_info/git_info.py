from __future__ import annotations

import json
import subprocess


def _run_git_command(args: list[str]) -> str:
    result = subprocess.run(
        ["git", *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def _is_git_repo() -> bool:
    try:
        _run_git_command(["rev-parse", "--is-inside-work-tree"])
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def get_current_branch() -> str:
    try:
        branch = _run_git_command(["branch", "--show-current"])
        return branch or "(detached HEAD)"
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "Unknown"


def get_working_tree_files() -> tuple[list[str], list[str]]:
    try:
        output = _run_git_command(["status", "--porcelain"])
    except (subprocess.CalledProcessError, FileNotFoundError):
        return [], []

    staged: list[str] = []
    untracked: list[str] = []

    for line in output.splitlines():
        if not line:
            continue
        file_path = line[3:].strip()
        if line.startswith("??"):
            untracked.append(file_path)
        else:
            staged.append(file_path)

    return staged, untracked


def get_recent_commits(limit: int = 5) -> list[str]:
    try:
        output = _run_git_command(["log", f"-n{limit}", "--pretty=format:%h %s"])
        return [line for line in output.splitlines() if line.strip()]
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []


def get_current_branch_commits(limit: int = 8) -> list[str]:
    try:
        output = _run_git_command(
            [
                "log",
                f"-n{limit}",
                "--pretty=format:%h | %cr | %an | %s",
                "--decorate",
            ]
        )
        return [line for line in output.splitlines() if line.strip()]
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []


def get_repo_root() -> str:
    try:
        return _run_git_command(["rev-parse", "--show-toplevel"])
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "Unknown"


def get_remote_url() -> str:
    try:
        remote = _run_git_command(["remote", "get-url", "origin"])
        return remote or "(no origin remote)"
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "(no origin remote)"


def get_local_branch_overview(limit: int = 8) -> list[str]:
    try:
        output = _run_git_command(
            [
                "for-each-ref",
                "--sort=-committerdate",
                "--format=%(refname:short)|%(committerdate:relative)|%(authorname)|%(upstream:short)",
                "refs/heads",
            ]
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []

    lines: list[str] = []
    for row in output.splitlines():
        if not row.strip():
            continue
        name, when, author, upstream = (row.split("|", 3) + ["", "", "", ""])[:4]
        upstream_text = f" -> {upstream}" if upstream else ""
        lines.append(f"{name} ({when}) by {author}{upstream_text}")

    return lines[:limit]


def get_remote_branch_overview(limit: int = 8) -> list[str]:
    try:
        output = _run_git_command(
            [
                "for-each-ref",
                "--sort=-committerdate",
                "--format=%(refname:short)|%(committerdate:relative)|%(authorname)",
                "refs/remotes/origin",
            ]
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []

    lines: list[str] = []
    for row in output.splitlines():
        if not row.strip():
            continue
        name, when, author = (row.split("|", 2) + ["", "", ""])[:3]
        if name in {"origin", "origin/HEAD"}:
            continue
        lines.append(f"{name} ({when}) by {author}")

    return lines[:limit]


def get_active_prs(limit: int = 5) -> tuple[list[str], str | None]:
    try:
        result = subprocess.run(
            ["gh", "pr", "list", "--state", "open", "--limit", str(limit), "--json", "number,title,headRefName,author"],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        return [], "GitHub CLI not found. Install gh to show open PRs."
    except subprocess.CalledProcessError:
        return [], "Could not load open PRs (check gh auth and remote access)."

    try:
        payload = json.loads(result.stdout or "[]")
    except json.JSONDecodeError:
        return [], "Could not parse open PR response from gh."

    prs: list[str] = []
    for item in payload:
        number = item.get("number")
        title = str(item.get("title") or "").strip()
        head = str(item.get("headRefName") or "").strip()
        author = (item.get("author") or {}).get("login") or "unknown"
        prs.append(f"#{number} {title} [{head}] by {author}")

    return prs, None


def get_upstream_sync_status() -> str:
    try:
        output = _run_git_command(["rev-list", "--left-right", "--count", "@{upstream}...HEAD"])
        parts = output.split()
        if len(parts) != 2:
            return "unknown"
        behind, ahead = parts
        return f"ahead {ahead}, behind {behind}"
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "no upstream tracking branch"


def get_stash_count() -> int:
    try:
        output = _run_git_command(["stash", "list"])
    except (subprocess.CalledProcessError, FileNotFoundError):
        return 0
    return len([line for line in output.splitlines() if line.strip()])


def get_latest_tag() -> str:
    try:
        tag = _run_git_command(["describe", "--tags", "--abbrev=0"])
        return tag or "none"
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "none"


def _format_multi_column(items: list[str], columns: int = 2) -> list[str]:
    if not items:
        return []

    rows: list[str] = []
    for index in range(0, len(items), columns):
        chunk = items[index:index + columns]
        rows.append("  - " + "  |  ".join(chunk))
    return rows


def build_git_report() -> str:
    if not _is_git_repo():
        return "Git analysis unavailable: current directory is not a Git repository."

    branch = get_current_branch()
    staged, untracked = get_working_tree_files()
    commits = get_recent_commits(5)
    branch_commits = get_current_branch_commits(8)
    repo_root = get_repo_root()
    remote = get_remote_url()
    local_branches = get_local_branch_overview(8)
    remote_branches = get_remote_branch_overview(8)
    prs, prs_note = get_active_prs(5)
    sync_status = get_upstream_sync_status()
    stash_count = get_stash_count()
    latest_tag = get_latest_tag()

    lines = [
        "GIT REPOSITORY OVERVIEW",
        "=" * 72,
        "",
        "[SUMMARY]",
        f"Current branch         : {branch}",
        f"Repo root              : {repo_root}",
        f"Origin remote          : {remote}",
        f"Files modified/staged  : {len(staged)}    |    Files untracked : {len(untracked)}",
        f"Branch sync            : {sync_status}",
        f"Branches local/remote  : {len(local_branches)} / {len(remote_branches)}    |    Stashes : {stash_count}",
        f"Latest tag             : {latest_tag}",
    ]

    if staged:
        lines.append("")
        lines.append("[MODIFIED/STAGED FILES]")
        lines.extend(_format_multi_column(staged[:8], columns=2))
        if len(staged) > 8:
            lines.append(f"  ... and {len(staged) - 8} more")

    if untracked:
        lines.append("")
        lines.append("[UNTRACKED FILES]")
        lines.extend(_format_multi_column(untracked[:8], columns=2))
        if len(untracked) > 8:
            lines.append(f"  ... and {len(untracked) - 8} more")

    lines.append("")
    lines.append("[RECENT COMMITS]")
    if commits:
        lines.extend(f"  - {line}" for line in commits)
    else:
        lines.append("  - No commits yet.")

    lines.append("")
    lines.append(f"[LATEST WORK ON BRANCH: {branch}]")
    if branch_commits:
        lines.extend(f"  - {line}" for line in branch_commits)
    else:
        lines.append("  - No commits found on current branch.")

    lines.append("")
    lines.append("[LOCAL BRANCH ACTIVITY]")
    if local_branches:
        lines.extend(_format_multi_column(local_branches, columns=2))
    else:
        lines.append("  - No local branches found.")

    lines.append("")
    lines.append("[REMOTE BRANCH ACTIVITY: ORIGIN]")
    if remote_branches:
        lines.extend(_format_multi_column(remote_branches, columns=2))
    else:
        lines.append("  - No remote origin branches found.")

    lines.append("")
    lines.append("[OPEN PULL REQUESTS]")
    if prs:
        lines.extend(f"  - {line}" for line in prs)
    elif prs_note:
        lines.append(f"  - {prs_note}")
    else:
        lines.append("  - No open pull requests.")

    return "\n".join(lines)


def run(action: str = "analyse") -> None:
    selected = (action or "analyse").lower()

    if selected in {"analyse", "analyze", "init"}:
        print(build_git_report())
        return
    if selected == "branch":
        print(f"Current branch: {get_current_branch()}")
        return
    if selected == "status":
        staged, untracked = get_working_tree_files()
        print(f"Modified/Staged files: {len(staged)}")
        print(f"Untracked files: {len(untracked)}")
        return
    if selected == "log":
        commits = get_recent_commits(10)
        if commits:
            for line in commits:
                print(line)
        else:
            print("No commits found.")
        return
    if selected == "branches":
        local_branches = get_local_branch_overview(12)
        remote_branches = get_remote_branch_overview(12)
        print("Local branch activity:")
        if local_branches:
            for line in local_branches:
                print(f"- {line}")
        else:
            print("- No local branches found.")

        print("\nRemote branch activity (origin):")
        if remote_branches:
            for line in remote_branches:
                print(f"- {line}")
        else:
            print("- No remote origin branches found.")
        return
    if selected == "prs":
        prs, note = get_active_prs(10)
        print("Open pull requests:")
        if prs:
            for line in prs:
                print(f"- {line}")
        elif note:
            print(f"- {note}")
        else:
            print("- No open pull requests.")
        return

    print("Unknown git action.")
    print("Use: analyse, status, log, branch, branches, prs")