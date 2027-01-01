#!/usr/bin/env python3
"""Say where a change and each of its stages stand. Reads only.

Usage: change-state.py <change issue number>, from inside the change's repository.
It fetches origin, then prints the change and one row per stage, in stage-number order:

    change #<n>: <title>
    approval: by @<login> | none
    notes: Through the plan | Through stage <k>; <count> showing; <URL of the newest> | none
    owed: #<issue> stage <k> (PR #<p>), ... | none
    #<issue> stage <k>: <state>[; branch <b>][; PR #<p> | by #<blocker>][; changed <comment URL> ...]

The first state that matches:

- dropped: closed as not planned.
- merged: a pull request of its work has merged, and the issue is closed, or open and never reopened.
  Its work is a linked one or, with none merged, one from its branch since the issue was opened.
- closed without a merge: closed otherwise. Finished, never claimable.
- at its gate: open, assigned, with an open pull request on its branch.
- building: assigned; a commit on its branch, here or on origin, ends `(<k>.<n>)`; and the steps have
  not been posted since the word to build: there is no `Steps ready` newer than the newest
  `Steps approved to build`, and where there is no approval there is no `Steps ready` at all.
- approved to build: assigned; that approval is newer than the newest `Steps ready`.
- waiting for the word to build: assigned; `Steps ready` is posted.
- steps unfinished: assigned.
- blocked: unassigned, with an open blocker.
- free: unassigned.

A change of one pull request has one row, `#<n> change: ...`, its branch read from its steps comment.

`approval` counts a `Plan approved.` comment only from an author with admin permission. `owed` lists the
merged stages the newest showing build notes do not yet cover, oldest merge first, whatever state their
issues are in; a change of one pull request owes nothing. The notes cover what had merged when they
were posted, up to the stage they name.

`changed` names each `Changed by stage` comment newer than the newest approval to build, or every one
with no approval.
Comments count only from an OWNER, MEMBER or COLLABORATOR author, hidden ones included.
When something cannot be read it prints no state, says why on stderr and exits 1.
"""

from __future__ import annotations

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


def stage_of(issue: dict) -> str | None:
    """The URL of the change this issue is a stage of: its parent, where that is labelled `change`."""
    parent = issue["parent"]
    if not parent:
        return None
    # By URL: a parent can be in another repository, where its number is another's.
    labels = view(parent["url"], "labels")["labels"]
    return parent["url"] if any(label["name"] == "change" for label in labels) else None


def stage_number(issue: dict) -> int:
    found = re.match(r"Stage (\d+)\b", issue["title"])
    if not found:
        raise Unreadable(f"#{issue['number']} is a sub-issue whose title does not open `Stage <k>`")
    return int(found[1])


def merges(issue: dict, branch: str | None) -> list[dict]:
    """The pull requests that have merged this issue's work."""
    # By URL: a linked pull request can be in another repository, where its number is another's.
    linked_prs = [
        json.loads(run("gh", "pr", "view", ref["url"], "--json", "number,state,mergedAt"))
        for ref in issue["closedByPullRequestsReferences"]
    ]
    merged = [pr for pr in linked_prs if pr["state"] == "MERGED"]
    if merged or not branch:
        return merged
    # GitHub can be slow to link a merge, or never do it, so the branch is asked too. An older merge is
    # of an earlier branch by the same name.
    listed = run("gh", "pr", "list", "--head", branch, "--state", "merged", "--json", "number,state,mergedAt")
    return [pr for pr in json.loads(listed) if pr["mergedAt"] > issue["createdAt"]]


def latest(merged: list[dict]) -> dict:
    return max(merged, key=lambda pr: pr["mergedAt"])


def trusted(issue: dict) -> list[dict]:
    """The comments whose authors are heard, hidden or not, oldest first."""
    heard = [c for c in issue["comments"] if c["authorAssociation"] in TRUSTED]
    return sorted(heard, key=lambda c: c["createdAt"])


def said(issue: dict, opening: str) -> list[dict]:
    """The trusted comments whose first line opens with `opening`, oldest first."""
    return [c for c in trusted(issue) if c["body"].startswith(opening)]


def newest(issue: dict, opening: str) -> dict | None:
    return (said(issue, opening) or [None])[-1]


def newer(comment: dict | None, than: dict | None) -> bool:
    """Whether there is a `comment` and `than` is missing or older."""
    return comment is not None and (than is None or comment["createdAt"] > than["createdAt"])


def branch_of(body: str) -> str | None:
    """The branch named under `## Branch`: the first `type/name` there that is not one of origin's."""
    section = re.search(r"^## Branch\s*$(.*?)(?=^## |\Z)", body, re.MULTILINE | re.DOTALL)
    if not section:
        return None
    names = re.findall(r"`([^`\s]+)`", section[1]) or [word.strip("`.,:;()") for word in section[1].split()]
    return next((name for name in names if "/" in name and not name.startswith("origin/")), None)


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
    if (ready or approved) and not branch:
        raise Unreadable(f"#{issue['number']} has posted steps but names no branch under `## Branch`")
    # Steps posted again since the word to build: that word no longer stands.
    unapproved = newer(ready, approved)
    if branch and not unapproved and has_step_commit(branch, k):
        return "building", []
    if approved and not unapproved:
        return "approved to build", []
    return ("waiting for the word to build" if ready else "steps unfinished"), []


def state(issue: dict, k: int, branch: str | None, merged: list[dict]) -> tuple[str, list[str]]:
    """The issue's state, and the pull request or blockers its row names."""
    closed = issue["state"] == "CLOSED"
    if closed and issue["stateReason"] == "NOT_PLANNED":
        return "dropped", []
    # A reopened issue is not done because its old pull request merged.
    if merged and (closed or issue["stateReason"] != "REOPENED"):
        return "merged", [f"PR #{latest(merged)['number']}"]
    if closed:
        return "closed without a merge", []
    if issue["assignees"]:
        return claimed_state(issue, k, branch)
    blockers = [f"#{b['number']}" for b in linked(issue["blockedBy"], "blockers") if b["state"] == "OPEN"]
    if blockers:
        return "blocked", [f"by {', '.join(blockers)}"]
    return "free", []


def row(label: str, issue: dict, k: int, branch: str | None, merged: list[dict]) -> str:
    name, beside = state(issue, k, branch, merged)
    parts = [f"{label}: {name}"]
    if branch:
        parts.append(f"branch {branch}")
    parts += beside
    approved = newest(issue, "Steps approved to build")
    changed = [c["url"] for c in said(issue, "Changed by stage") if newer(c, approved)]
    if changed:
        parts.append(f"changed {' '.join(changed)}")
    return "; ".join(parts)


def approval(change: dict) -> str:
    """`by @<login>` where an admin approved the plan, else `none`."""
    approvals = [c for c in trusted(change) if c["body"].split("\n")[0].strip() == "Plan approved."]
    for login in dict.fromkeys(c["author"]["login"] for c in reversed(approvals)):
        path = f"repos/{{owner}}/{{repo}}/collaborators/{login}/permission"
        if run("gh", "api", path, "-q", ".permission").strip() == "admin":
            return f"by @{login}"
    return "none"


def build_notes(change: dict) -> tuple[str, int, str]:
    """The notes line, the stage they run through (0: none, so every merge is owed) and when posted."""
    showing = [c for c in said(change, "## Build notes") if not c["isMinimized"]]
    if not showing:
        return "none", 0, ""
    notes = showing[-1]
    position = next((line.strip() for line in notes["body"].splitlines()[1:] if line.strip()), "")
    found = re.match(r"Through the plan\b|Through stage (\d+)\b", position)
    if not found:
        raise Unreadable(f"the build notes' second line says neither the plan nor a stage: {notes['url']}")
    return f"{found[0]}; {len(showing)} showing; {notes['url']}", int(found[1] or 0), notes["createdAt"]


def owed(stages: list[tuple[int, dict, list[dict]]], through: int, posted: str) -> str:
    """The merged stages the notes do not yet cover, oldest merge first."""
    merged = sorted(
        (latest(prs)["mergedAt"], k, issue["number"], latest(prs)["number"]) for k, issue, prs in stages if prs
    )
    if through:
        # The merge the notes saw, not one since: a stage merged again must not hide those merged between.
        seen = [pr["mergedAt"] for k, _, prs in stages if k == through for pr in prs if pr["mergedAt"] <= posted]
        if not seen:
            raise Unreadable(
                f"the build notes run through stage {through}, which has no merged pull request from before them"
            )
        merged = [stage for stage in merged if stage[0] > max(seen)]
    return ", ".join(f"#{number} stage {k} (PR #{pr})" for _, k, number, pr in merged) or "none"


def steps_branch(change: dict) -> str | None:
    """The branch a change of one pull request names, in its steps comment."""
    named = [c for c in trusted(change) if not c["isMinimized"] and branch_of(c["body"])]
    return branch_of(named[-1]["body"]) if named else None


ISSUE_FIELDS = "number,createdAt,title,body,state,stateReason,assignees,blockedBy,comments,closedByPullRequestsReferences"


def report(number: int) -> list[str]:
    change = view(number, f"{ISSUE_FIELDS},parent,subIssues")
    above = stage_of(change)
    if above:
        raise Unreadable(f"#{number} is a stage of {above}: run this on the change")
    if not re.search(r"^## Stages\s*$", change["body"], re.MULTILINE):
        reason = f"#{number} is not a change: its body has no `## Stages` heading"
        if change["parent"]:
            # A stage, if the change above it has only lost its label.
            reason += f", and its parent {change['parent']['url']} is not labelled `change`"
        raise Unreadable(reason)
    # Every branch, whatever the clone was set to fetch, and no ref of one since deleted.
    run("git", "fetch", "--quiet", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*")
    notes, through, posted = build_notes(change)
    lines = [f"change #{number}: {change['title']}", f"approval: {approval(change)}", f"notes: {notes}"]

    if re.search(r"^## Stages\s+`?One pull request\b", change["body"], re.MULTILINE):
        # It has no posting after a merge, so it never owes one. Its steps are numbered as stage 1's.
        branch = steps_branch(change)
        return [*lines, "owed: none", row(f"#{number} change", change, 1, branch, merges(change, branch))]

    stages = []
    for node in linked(change["subIssues"], "sub-issues"):
        issue = view(node["number"], ISSUE_FIELDS)
        stages.append((stage_number(issue), issue, merges(issue, branch_of(issue["body"]))))
    stages.sort(key=lambda stage: stage[0])
    lines.append(f"owed: {owed(stages, through, posted)}")
    for k, issue, merged in stages:
        lines.append(row(f"#{issue['number']} stage {k}", issue, k, branch_of(issue["body"]), merged))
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
