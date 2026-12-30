#!/usr/bin/env python3
"""Say where a change and each of its stages stand. Reads only.

Usage: change-state.py <change issue number>, from inside the change's repository.
It fetches origin, then prints one row per stage, in the brief's order:

    #<issue> stage <k>: <state>[; branch <b>][; PR #<p> | by #<blocker>][; changed <comment URL>]

The first state that matches:

- dropped: closed as not planned.
- merged: a linked pull request has merged, and the issue is closed, or open and never reopened.
- closed without a merge: closed otherwise. Finished, never claimable.
- at its gate: open, assigned, with an open pull request on its branch.
- building: assigned; a commit on its branch, here or on origin, ends `(<k>.<n>)`; no `Steps ready` is
  newer than the newest `Steps approved to build`, any `Steps ready` counting as newer with no approval.
- approved to build: assigned; that approval is newer than the newest `Steps ready`.
- waiting for the word to build: assigned; `Steps ready` is posted.
- steps unfinished: assigned.
- blocked: unassigned, with an open blocker.
- free: unassigned.

`changed` marks a `Changed by stage` comment with no approval to build, or only older ones.
Comments count only from an OWNER, MEMBER or COLLABORATOR author, hidden ones included.
When something cannot be read it prints no state, says why on stderr and exits 1.
"""

import functools
import json
import os
import re
import subprocess
import sys

# What would make gh colour its JSON, which no parser then reads.
COLOUR_VARS = ("CLICOLOR_FORCE", "GH_FORCE_TTY")
# Whose comments are state: anyone can write to a public issue.
TRUSTED = ("OWNER", "MEMBER", "COLLABORATOR")


class Unreadable(Exception):
    """Something the answer depends on could not be read."""


def run(*command: str) -> str:
    env = {key: value for key, value in os.environ.items() if key not in COLOUR_VARS}
    env.update(NO_COLOR="1", GH_PROMPT_DISABLED="1", GIT_TERMINAL_PROMPT="0")
    done = subprocess.run(command, capture_output=True, text=True, check=False, env=env)
    if done.returncode != 0:
        reason = (done.stderr.strip().splitlines() or [f"exit status {done.returncode}"])[0]
        raise Unreadable(f"`{' '.join(command[:3])}` failed: {reason}")
    return done.stdout


def view(number: int | str, fields: str) -> dict:
    return json.loads(run("gh", "issue", "view", str(number), "--json", fields))


def linked(connection: dict, what: str) -> list[dict]:
    """The nodes of a linked list, refusing one GitHub cut short."""
    if connection["totalCount"] > len(connection["nodes"]):
        raise Unreadable(f"GitHub returned only some of the {what}")
    return connection["nodes"]


def stage_number(issue: dict) -> int:
    found = re.match(r"Stage (\d+)\b", issue["title"])
    if not found:
        raise Unreadable(f"#{issue['number']} is a sub-issue whose title does not open `Stage <k>`")
    return int(found[1])


def merges(issue: dict) -> list[dict]:
    """The linked pull requests that have merged."""
    # By URL: a linked pull request can be in another repository, where its number is another's.
    linked_prs = [
        json.loads(run("gh", "pr", "view", ref["url"], "--json", "number,state,mergedAt"))
        for ref in issue["closedByPullRequestsReferences"]
    ]
    return [pr for pr in linked_prs if pr["state"] == "MERGED"]


def newest(issue: dict, opening: str) -> dict | None:
    """The newest comment from a trusted author whose first line opens with `opening`, hidden or not."""
    hits = [
        c for c in issue["comments"] if c["authorAssociation"] in TRUSTED and c["body"].startswith(opening)
    ]
    return max(hits, key=lambda c: c["createdAt"], default=None)


def newer(comment: dict | None, than: dict | None) -> bool:
    """Whether there is a `comment` and `than` is missing or older."""
    return comment is not None and (than is None or comment["createdAt"] > than["createdAt"])


def branch_of(body: str) -> str | None:
    """The branch named under `## Branch`: its first code span, else its first word."""
    section = re.search(r"^## Branch\s*$(.*?)(?=^## |\Z)", body, re.MULTILINE | re.DOTALL)
    if not section:
        return None
    span = re.search(r"`([^`\s]+)`", section[1])
    words = section[1].split()
    return span[1] if span else words[0] if words else None


@functools.cache
def default_branch() -> str:
    return run("gh", "repo", "view", "--json", "defaultBranchRef", "-q", ".defaultBranchRef.name").strip()


def has_step_commit(branch: str, k: int) -> bool:
    """Whether the branch, here or on origin, holds a commit ending `(<k>.<n>)`."""
    for ref in (f"refs/heads/{branch}", f"refs/remotes/origin/{branch}"):
        if ref not in run("git", "for-each-ref", "--format=%(refname)", ref).splitlines():
            continue
        subjects = run("git", "log", "--format=%s", f"refs/remotes/origin/{default_branch()}..{ref}", "--")
        if any(re.search(rf"\({k}\.\d+\)$", subject) for subject in subjects.splitlines()):
            return True
    return False


def claimed_state(issue: dict, k: int, branch: str | None) -> tuple[str, list[str]]:
    if branch:
        open_prs = json.loads(run("gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number"))
        if open_prs:
            return "at its gate", [f"PR #{open_prs[0]['number']}"]
    ready, approved = newest(issue, "Steps ready"), newest(issue, "Steps approved to build")
    # Steps posted again since the word to build: that word no longer stands.
    unapproved = newer(ready, approved)
    if branch and not unapproved and has_step_commit(branch, k):
        return "building", []
    if approved and not unapproved:
        return "approved to build", []
    return ("waiting for the word to build" if ready else "steps unfinished"), []


def state(issue: dict, k: int, branch: str | None) -> tuple[str, list[str]]:
    """The issue's state, and the pull request or blockers its row names."""
    closed = issue["state"] == "CLOSED"
    if closed and issue["stateReason"] == "NOT_PLANNED":
        return "dropped", []
    # A reopened issue is not done because its old pull request merged.
    merged = merges(issue) if closed or issue["stateReason"] != "REOPENED" else []
    if merged:
        latest = max(merged, key=lambda pr: pr["mergedAt"])
        return "merged", [f"PR #{latest['number']}"]
    if closed:
        return "closed without a merge", []
    if issue["assignees"]:
        return claimed_state(issue, k, branch)
    blockers = [f"#{b['number']}" for b in linked(issue["blockedBy"], "blockers") if b["state"] == "OPEN"]
    if blockers:
        return "blocked", [f"by {', '.join(blockers)}"]
    return "free", []


def row(label: str, issue: dict, k: int) -> str:
    branch = branch_of(issue["body"])
    name, beside = state(issue, k, branch)
    parts = [f"{label}: {name}"]
    if branch:
        parts.append(f"branch {branch}")
    parts += beside
    changed = newest(issue, "Changed by stage")
    if newer(changed, newest(issue, "Steps approved to build")):
        parts.append(f"changed {changed['url']}")
    return "; ".join(parts)


STAGE_FIELDS = "number,title,body,state,stateReason,assignees,blockedBy,comments,closedByPullRequestsReferences"


def report(number: int) -> list[str]:
    change = view(number, "title,body,parent,subIssues")
    if change["parent"]:
        raise Unreadable(f"#{number} is a stage of #{change['parent']['number']}: run this on the change")
    if not re.search(r"^## Stages\s*$", change["body"], re.MULTILINE):
        raise Unreadable(f"#{number} is not a change: its body has no `## Stages` heading")
    run("git", "fetch", "--quiet", "origin")
    stages = [view(node["number"], STAGE_FIELDS) for node in linked(change["subIssues"], "sub-issues")]
    lines = [f"change #{number}: {change['title']}"]
    for stage in sorted(stages, key=stage_number):
        k = stage_number(stage)
        lines.append(row(f"#{stage['number']} stage {k}", stage, k))
    return lines


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        print("usage: change-state.py <change issue number>", file=sys.stderr)
        return 2
    try:
        lines = report(int(sys.argv[1]))
    except Unreadable as error:
        print(f"change-state: {error}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
