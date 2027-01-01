"""Test what scripts/change-state.py prints, over a fake gh and throwaway repositories.

Run via `just test-change-state`. Each case describes a change's issues and pull
requests, and runs the script by its path in a clone of a bare `origin`, with a
fake `gh` first on PATH, so no network is touched.
"""

import json
import os
import pathlib
import subprocess
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).with_name("change-state.py")

# Answers the calls the script makes, from the JSON file $FAKE_GH names. It gives
# only the fields asked for, so a field the script forgets to ask for is missing.
# A call holding $FAKE_GH_FAILS fails.
FAKE_GH = """#!/usr/bin/env python3
import json, os, sys

args = sys.argv[1:]
data = json.load(open(os.environ["FAKE_GH"]))
failing = os.environ.get("FAKE_GH_FAILS")
if failing and failing in " ".join(args):
    sys.exit("gh: HTTP 502")


def only(record):
    fields = args[args.index("--json") + 1].split(",")
    return {name: record[name] for name in fields}


if args[:2] == ["issue", "view"]:
    print(json.dumps(only(data["issues"][args[2]])))
elif args[:2] == ["pr", "view"]:
    print(json.dumps(only(data["prs"][args[2]])))
elif args[:2] == ["pr", "list"]:
    head = args[args.index("--head") + 1]
    wanted = args[args.index("--state") + 1].upper()
    print(json.dumps([only(pr) for pr in data["prs"].values() if pr["headRefName"] == head and pr["state"] == wanted]))
elif args[:2] == ["repo", "view"]:
    print("main")
elif args[0] == "api":
    login = args[1].split("/")[-2]
    print("admin" if login in data["admins"] else "write")
else:
    sys.exit(f"fake gh: unexpected call: {args}")
"""

CHANGE = 10
CHANGE_URL = f"https://github.test/issues/{CHANGE}"
# In another repository, where its number could be any issue's here.
ROADMAP_URL = "https://github.test/roadmap/issues/3"
BRIEF = "## Why\n\nBecause.\n\n## Stages\n\n1. One.\n2. Two.\n"


def comment(
    body: str, minute: int = 0, *, day: int = 1, by: str = "bot", association: str = "COLLABORATOR", hidden: bool = False
) -> dict:
    return {
        "body": body,
        "createdAt": f"2026-01-{day:02}T00:{minute:02}:00Z",
        "authorAssociation": association,
        "author": {"login": by},
        "isMinimized": hidden,
        "url": f"https://github.test/comment/{minute}",
    }


class ChangeCase(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_SYSTEM=os.devnull,
            GIT_AUTHOR_NAME="t",
            GIT_AUTHOR_EMAIL="t@t",
            GIT_COMMITTER_NAME="t",
            GIT_COMMITTER_EMAIL="t@t",
        )
        self.work = self.root / "work"
        self.git("init", "--quiet", "--bare", "--initial-branch=main", str(self.root / "origin.git"), at=self.root)
        self.git("clone", "--quiet", str(self.root / "origin.git"), str(self.work), at=self.root)
        self.commit("feat: start")
        self.git("push", "--quiet", "origin", "HEAD:main")
        fake = self.root / "bin" / "gh"
        fake.parent.mkdir()
        fake.write_text(FAKE_GH)
        fake.chmod(0o755)
        self.env["PATH"] = f"{fake.parent}{os.pathsep}{self.env['PATH']}"
        self.env["FAKE_GH"] = str(self.root / "gh.json")
        self.issues: dict[str, dict] = {}
        self.prs: dict[str, dict] = {}
        self.admins = ["owner"]
        self.change = self.issue(CHANGE, "A change", BRIEF)
        self.change["labels"] = [{"name": "change"}]

    def git(self, *args: str, at: pathlib.Path | None = None) -> None:
        subprocess.run(["git", "-C", str(at or self.work), *args], check=True, capture_output=True, env=self.env)

    def commit(self, subject: str) -> None:
        self.git("commit", "--quiet", "--allow-empty", "-m", subject)

    def issue(self, number: int, title: str, body: str = "") -> dict:
        record = {
            "number": number,
            "createdAt": "2026-01-01T00:00:00Z",
            "title": title,
            "body": body,
            "state": "OPEN",
            "stateReason": "",
            "assignees": [],
            "labels": [],
            "parent": None,
            "subIssues": {"nodes": [], "totalCount": 0},
            "blockedBy": {"nodes": [], "totalCount": 0},
            "comments": [],
            "closedByPullRequestsReferences": [],
        }
        self.issues[str(number)] = record
        return record

    def stage(self, number: int, k: int, *, branch: str | None = None, assigned: bool = False, comments: tuple = ()) -> dict:
        body = f"Delivers R{k}.\n"
        if branch:
            body += f"\n## Steps\n\n1. Do it.\n\n## Branch\n\n`{branch}`\n"
        record = self.issue(number, f"Stage {k} - Part {k}", body)
        record["parent"] = {"number": CHANGE, "url": CHANGE_URL}
        record["comments"] = list(comments)
        if assigned:
            record["assignees"] = [{"login": "bot"}]
        nodes = self.change["subIssues"]["nodes"]
        nodes.append({"number": number})
        self.change["subIssues"]["totalCount"] = len(nodes)
        return record

    def pr(self, number: int, head: str, *, merged: int | None = None, closes: dict | None = None) -> None:
        url = f"https://github.test/pull/{number}"
        self.prs[url] = {
            "number": number,
            "headRefName": head,
            "state": "OPEN" if merged is None else "MERGED",
            "mergedAt": None if merged is None else f"2026-01-02T00:{merged:02}:00Z",
        }
        if closes is not None:
            closes["closedByPullRequestsReferences"].append({"number": number, "url": url})

    def run_script(self, number: int = CHANGE) -> subprocess.CompletedProcess[str]:
        # `gh issue view` takes a URL as well as a number.
        issues = {**self.issues, CHANGE_URL: self.change}
        data = {"issues": issues, "prs": self.prs, "admins": self.admins}
        (self.root / "gh.json").write_text(json.dumps(data))
        return subprocess.run([str(SCRIPT), str(number)], cwd=self.work, capture_output=True, text=True, env=self.env)

    def output(self) -> list[str]:
        result = self.run_script()
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        return result.stdout.splitlines()

    def rows(self) -> list[str]:
        return [line for line in self.output() if line.startswith("#")]


class UnassignedStageTest(ChangeCase):
    def test_a_stage_nobody_has_claimed_is_free(self) -> None:
        self.stage(11, 1)
        self.assertEqual(self.rows(), ["#11 stage 1: free"])

    def test_a_stage_with_an_open_blocker_names_it(self) -> None:
        self.stage(11, 1)
        second = self.stage(12, 2)
        second["blockedBy"] = {"nodes": [{"number": 11, "state": "OPEN"}, {"number": 9, "state": "CLOSED"}], "totalCount": 2}
        self.assertEqual(self.rows(), ["#11 stage 1: free", "#12 stage 2: blocked; by #11"])

    def test_rows_come_in_the_briefs_order(self) -> None:
        self.stage(12, 2)
        self.stage(11, 1)
        self.assertEqual(self.rows(), ["#11 stage 1: free", "#12 stage 2: free"])


class ClosedStageTest(ChangeCase):
    def closed(self, reason: str = "COMPLETED", *, merged: bool = True) -> dict:
        stage = self.stage(11, 1)
        stage.update(state="CLOSED", stateReason=reason)
        if merged:
            self.pr(5, "feature/x", merged=1, closes=stage)
        return stage

    def test_closed_as_not_planned_is_dropped_whatever_merged(self) -> None:
        self.closed("NOT_PLANNED")
        self.assertEqual(self.rows(), ["#11 stage 1: dropped"])

    def test_closed_with_a_merged_pull_request_is_merged(self) -> None:
        self.closed()
        self.assertEqual(self.rows(), ["#11 stage 1: merged; PR #5"])

    def test_closed_by_hand_or_without_a_closes_line_is_finished_not_free(self) -> None:
        self.closed(merged=False)
        self.assertEqual(self.rows(), ["#11 stage 1: closed without a merge"])

    def test_merged_with_the_issue_not_yet_closed_is_merged(self) -> None:
        stage = self.stage(11, 1, assigned=True)
        self.pr(5, "feature/x", merged=1, closes=stage)
        self.assertEqual(self.rows(), ["#11 stage 1: merged; PR #5"])

    def test_reopened_after_a_revert_is_not_merged_by_its_old_pull_request(self) -> None:
        stage = self.stage(11, 1)
        stage["stateReason"] = "REOPENED"
        self.pr(5, "feature/x", merged=1, closes=stage)
        self.assertEqual(self.rows(), ["#11 stage 1: free"])

    def test_a_linked_pull_request_still_open_has_not_merged(self) -> None:
        stage = self.stage(11, 1)
        self.pr(5, "feature/x", closes=stage)
        self.assertEqual(self.rows(), ["#11 stage 1: free"])


STEPS_READY = "Steps ready"
APPROVED = "Steps approved to build by @owner."


class AssignedStageTest(ChangeCase):
    def claimed(self, *comments: dict) -> dict:
        return self.stage(11, 1, branch="feature/x", assigned=True, comments=comments)

    def branch_with(self, subject: str, *, local: bool = True, pushed: bool = True) -> None:
        self.git("switch", "--quiet", "--create", "feature/x")
        self.commit(subject)
        if pushed:
            self.git("push", "--quiet", "origin", "feature/x")
        self.git("switch", "--quiet", "main")
        if not local:
            self.git("branch", "--quiet", "--delete", "--force", "feature/x")

    def assert_state(self, expected: str) -> None:
        self.assertEqual(self.rows(), [f"#11 stage 1: {expected}; branch feature/x"])

    def test_claimed_with_no_steps_posted_is_unfinished(self) -> None:
        self.claimed()
        self.assert_state("steps unfinished")

    def test_steps_ready_waits_for_the_word_to_build(self) -> None:
        self.claimed(comment(STEPS_READY, 1))
        self.assert_state("waiting for the word to build")

    def test_an_approval_newer_than_the_steps_is_approved_to_build(self) -> None:
        self.claimed(comment(STEPS_READY, 1), comment(APPROVED, 2))
        self.assert_state("approved to build")

    def test_an_approval_with_no_steps_ready_is_approved_to_build(self) -> None:
        self.claimed(comment(APPROVED, 2))
        self.assert_state("approved to build")

    def test_steps_changed_after_the_word_to_build_wait_again(self) -> None:
        self.claimed(comment(STEPS_READY, 1), comment(APPROVED, 2), comment(STEPS_READY, 3))
        self.assert_state("waiting for the word to build")

    def test_a_hidden_approval_still_counts(self) -> None:
        self.claimed(comment(STEPS_READY, 1), comment(APPROVED, 2, hidden=True))
        self.assert_state("approved to build")

    def test_an_outside_authors_comment_is_ignored(self) -> None:
        self.claimed(comment(STEPS_READY, 1), comment(APPROVED, 2, by="stranger", association="NONE"))
        self.assert_state("waiting for the word to build")

    def test_a_commit_carrying_a_step_number_is_building(self) -> None:
        self.claimed(comment(STEPS_READY, 1), comment(APPROVED, 2))
        self.branch_with("feat: do it (1.1)")
        self.assert_state("building")

    def test_a_commit_on_origin_only_is_building(self) -> None:
        self.claimed(comment(STEPS_READY, 1), comment(APPROVED, 2))
        self.branch_with("feat: do it (1.1)", local=False)
        self.assert_state("building")

    def test_a_commit_not_yet_pushed_is_building(self) -> None:
        self.claimed(comment(STEPS_READY, 1), comment(APPROVED, 2))
        self.branch_with("feat: do it (1.1)", pushed=False)
        self.assert_state("building")

    def test_commits_and_steps_ready_with_no_approval_still_wait_for_the_word(self) -> None:
        self.claimed(comment(STEPS_READY, 1))
        self.branch_with("feat: do it (1.1)")
        self.assert_state("waiting for the word to build")

    def test_another_stages_step_number_is_not_this_ones(self) -> None:
        self.claimed()
        self.branch_with("feat: do it (2.1)")
        self.assert_state("steps unfinished")

    def test_the_default_branchs_own_commits_are_not_the_stages(self) -> None:
        self.commit("feat: an older change's step (1.1)")
        self.git("push", "--quiet", "origin", "HEAD:main")
        self.claimed()
        self.branch_with("chore: nothing yet")
        self.assert_state("steps unfinished")

    def test_an_open_pull_request_on_the_branch_is_at_its_gate(self) -> None:
        self.claimed(comment(STEPS_READY, 1), comment(APPROVED, 2))
        self.pr(5, "feature/x")
        self.assertEqual(self.rows(), ["#11 stage 1: at its gate; branch feature/x; PR #5"])

    def test_the_branch_is_read_from_under_its_heading_past_the_prose(self) -> None:
        stage = self.claimed()
        stage["body"] = "## Branch\n\n`feature/x`, cut from `origin/main`.\n\n## Notes\n\n`other`\n"
        self.assert_state("steps unfinished")


class ChangedFlagTest(ChangeCase):
    CHANGED = "Changed by stage 1.\n\nStep 2 moved."

    def row_for(self, *comments: dict) -> str:
        self.stage(11, 1, branch="feature/x", assigned=True, comments=comments)
        return self.rows()[0].replace("; branch feature/x", "")

    def test_a_change_newer_than_the_word_to_build_is_flagged(self) -> None:
        row = self.row_for(comment(APPROVED, 1), comment(self.CHANGED, 2))
        self.assertEqual(row, "#11 stage 1: approved to build; changed https://github.test/comment/2")

    def test_a_change_with_no_word_to_build_is_flagged(self) -> None:
        row = self.row_for(comment(self.CHANGED, 2))
        self.assertEqual(row, "#11 stage 1: steps unfinished; changed https://github.test/comment/2")

    def test_a_word_to_build_newer_than_the_change_clears_it(self) -> None:
        row = self.row_for(comment(self.CHANGED, 1), comment(APPROVED, 2))
        self.assertEqual(row, "#11 stage 1: approved to build")

    def test_every_change_newer_than_the_word_to_build_is_named_oldest_first(self) -> None:
        row = self.row_for(comment(self.CHANGED, 4), comment(APPROVED, 2), comment(self.CHANGED, 3), comment(self.CHANGED, 1))
        self.assertEqual(
            row,
            "#11 stage 1: approved to build; changed https://github.test/comment/3 https://github.test/comment/4",
        )

    def test_no_change_comment_is_no_flag(self) -> None:
        self.assertEqual(self.row_for(), "#11 stage 1: steps unfinished")


class ParentedChangeTest(ChangeCase):
    def setUp(self) -> None:
        super().setUp()
        self.change["parent"] = {"number": 3, "url": ROADMAP_URL}
        self.roadmap = self.issue(3, "Roadmap")
        self.roadmap["labels"] = [{"name": "enhancement"}]
        self.issues[ROADMAP_URL] = self.issues.pop("3")
        # This repository's #3, which a read by number would take for the roadmap.
        self.issue(3, "Another change")["labels"] = [{"name": "change"}]

    def test_a_change_under_an_issue_that_is_not_a_change_is_reported(self) -> None:
        self.stage(11, 1)
        self.assertEqual(self.rows(), ["#11 stage 1: free"])

    def test_a_parent_change_in_another_repository_is_named_by_its_url(self) -> None:
        self.roadmap["labels"] = [{"name": "change"}]
        result = self.run_script()
        self.assertEqual((result.returncode, result.stdout), (1, ""), result.stderr)
        self.assertIn(f"#10 is a stage of {ROADMAP_URL}", result.stderr)


class UnreadableTest(ChangeCase):
    def assert_unreadable(self, expected: str, number: int = CHANGE) -> None:
        result = self.run_script(number)
        self.assertEqual((result.returncode, result.stdout), (1, ""), result.stderr)
        self.assertIn(expected, result.stderr)

    def test_a_failed_issue_read_prints_no_state(self) -> None:
        self.stage(11, 1)
        self.env["FAKE_GH_FAILS"] = "issue view 11"
        self.assert_unreadable("`gh issue view` failed: gh: HTTP 502")

    def test_a_failed_pull_request_read_prints_no_state(self) -> None:
        stage = self.stage(11, 1)
        self.pr(5, "feature/x", merged=1, closes=stage)
        self.env["FAKE_GH_FAILS"] = "pr view"
        self.assert_unreadable("`gh pr view` failed")

    def test_a_failed_fetch_prints_no_state(self) -> None:
        self.stage(11, 1)
        self.git("remote", "set-url", "origin", str(self.root / "gone.git"))
        self.assert_unreadable("`git fetch")

    def test_a_list_github_cut_short_is_not_taken_as_whole(self) -> None:
        self.stage(11, 1)
        self.change["subIssues"]["totalCount"] = 2
        self.assert_unreadable("only some of the sub-issues")

    def test_a_stage_given_as_the_change_names_the_change(self) -> None:
        self.stage(11, 1)
        self.assert_unreadable(f"#11 is a stage of {CHANGE_URL}", 11)

    def test_a_stage_of_a_change_missing_its_label_names_the_parent(self) -> None:
        self.change["labels"] = []
        self.stage(11, 1)
        self.assert_unreadable(f"its parent {CHANGE_URL} is not labelled `change`", 11)

    def test_a_failed_read_of_the_parents_labels_prints_no_state(self) -> None:
        self.stage(11, 1)
        self.env["FAKE_GH_FAILS"] = f"issue view {CHANGE_URL}"
        self.assert_unreadable("`gh issue view` failed", 11)

    def test_an_issue_that_is_not_a_change_is_refused(self) -> None:
        self.issue(12, "A bug", "## Steps to reproduce\n\nRun it.\n")
        self.assert_unreadable("#12 is not a change", 12)


PLAN_NOTES = "## Build notes\nThrough the plan.\n"


def notes(through: int, minute: int = 0, *, day: int = 3, **kwargs: object) -> dict:
    return comment(f"## Build notes\nThrough stage {through}.\n", minute, day=day, **kwargs)


class ChangeLineCase(ChangeCase):
    def line(self, name: str) -> str:
        found = [line for line in self.output() if line.startswith(f"{name}: ")]
        self.assertEqual(len(found), 1, found)
        return found[0].removeprefix(f"{name}: ")


class ApprovalTest(ChangeLineCase):
    APPROVED = "Plan approved."

    def approval(self, *comments: dict) -> str:
        self.change["comments"] = list(comments)
        return self.line("approval")

    def test_no_approval_comment_is_none(self) -> None:
        self.assertEqual(self.approval(), "none")

    def test_an_admins_approval_names_them(self) -> None:
        said = comment(self.APPROVED, by="owner", association="OWNER")
        self.assertEqual(self.approval(said), "by @owner")

    def test_a_hidden_approval_still_counts(self) -> None:
        said = comment(self.APPROVED, by="owner", association="OWNER", hidden=True)
        self.assertEqual(self.approval(said), "by @owner")

    def test_an_approval_from_a_non_admin_is_none(self) -> None:
        self.assertEqual(self.approval(comment(self.APPROVED, by="bot")), "none")

    def test_an_admins_approval_counts_beside_a_newer_non_admins(self) -> None:
        said = comment(self.APPROVED, 1, by="owner", association="OWNER")
        self.assertEqual(self.approval(said, comment(self.APPROVED, 2, by="bot")), "by @owner")

    def test_a_first_line_saying_more_is_not_the_approval(self) -> None:
        said = comment("Plan approved. Once step 2 is fixed.", by="owner", association="OWNER")
        self.assertEqual(self.approval(said), "none")


class NotesTest(ChangeLineCase):
    def merged_stage(self, number: int, k: int, at: int) -> dict:
        stage = self.stage(number, k)
        stage.update(state="CLOSED", stateReason="COMPLETED")
        self.pr(number + 100, f"feature/{k}", merged=at, closes=stage)
        return stage

    def test_no_notes_are_said_to_be_none(self) -> None:
        self.assertEqual(self.line("notes"), "none")

    def test_the_newest_showing_notes_give_the_position(self) -> None:
        self.merged_stage(11, 1, at=1)
        self.change["comments"] = [comment(PLAN_NOTES, 1, hidden=True), notes(1, 2)]
        self.assertEqual(self.line("notes"), "Through stage 1; 1 showing; https://github.test/comment/2")

    def test_hidden_notes_are_never_the_newest(self) -> None:
        self.change["comments"] = [comment(PLAN_NOTES, 1), notes(1, 2, hidden=True)]
        self.assertEqual(self.line("notes"), "Through the plan; 1 showing; https://github.test/comment/1")

    def test_an_outside_authors_notes_are_not_read(self) -> None:
        self.change["comments"] = [comment(PLAN_NOTES, 1), notes(1, 2, association="NONE")]
        self.assertEqual(self.line("notes"), "Through the plan; 1 showing; https://github.test/comment/1")

    def test_two_showing_are_counted(self) -> None:
        self.change["comments"] = [comment(PLAN_NOTES, 1), comment(PLAN_NOTES, 2)]
        self.assertEqual(self.line("notes"), "Through the plan; 2 showing; https://github.test/comment/2")

    def test_a_second_line_saying_more_is_still_read(self) -> None:
        self.merged_stage(11, 1, at=1)
        self.change["comments"] = [comment("## Build notes\nThrough stage 1 (Stage 1 - Part 1, merged).\n", day=3)]
        self.assertEqual(self.line("notes"), "Through stage 1; 1 showing; https://github.test/comment/0")
        self.assertEqual(self.line("owed"), "none")

    def test_through_the_plan_owes_every_merged_stage_oldest_merge_first(self) -> None:
        self.merged_stage(11, 1, at=2)
        self.merged_stage(12, 2, at=1)
        self.stage(13, 3)
        self.change["comments"] = [comment(PLAN_NOTES)]
        self.assertEqual(self.line("owed"), "#12 stage 2 (PR #112), #11 stage 1 (PR #111)")

    def test_through_a_stage_owes_only_those_merged_after_it(self) -> None:
        self.merged_stage(11, 1, at=1)
        self.merged_stage(12, 2, at=3)
        self.merged_stage(13, 3, at=2)
        self.change["comments"] = [notes(3)]
        self.assertEqual(self.line("owed"), "#12 stage 2 (PR #112)")

    def test_a_merged_stage_is_owed_whatever_its_issues_state(self) -> None:
        stage = self.merged_stage(11, 1, at=1)
        stage.update(state="OPEN", stateReason="REOPENED")
        self.change["comments"] = [comment(PLAN_NOTES)]
        self.assertEqual(self.line("owed"), "#11 stage 1 (PR #111)")
        self.assertEqual(self.rows(), ["#11 stage 1: free"])


class NotesUnreadableTest(ChangeCase):
    def assert_unreadable(self, expected: str) -> None:
        result = self.run_script()
        self.assertEqual((result.returncode, result.stdout), (1, ""), result.stderr)
        self.assertIn(expected, result.stderr)

    def test_a_second_line_that_places_nothing_is_not_guessed_at(self) -> None:
        self.change["comments"] = [comment("## Build notes\nMost of the way.\n")]
        self.assert_unreadable("second line")

    def test_notes_through_a_stage_with_no_merge_are_not_guessed_at(self) -> None:
        self.stage(11, 1)
        self.change["comments"] = [notes(1)]
        self.assert_unreadable("stage 1, which has no merged pull request from before them")

    def test_a_failed_permission_read_prints_nothing(self) -> None:
        self.change["comments"] = [comment("Plan approved.", by="owner", association="OWNER")]
        self.env["FAKE_GH_FAILS"] = "/permission"
        self.assert_unreadable("`gh api")


class OnePullRequestTest(ChangeLineCase):
    STEPS = "## Steps\n\n1. Do it.\n\n## Branch\n\n`feature/x`\n"

    def setUp(self) -> None:
        super().setUp()
        self.change["body"] = "## Stages\n\nOne pull request.\n"
        self.change["assignees"] = [{"login": "bot"}]

    def steps(self, *comments: dict) -> None:
        self.change["comments"] = [comment(self.STEPS), *comments]

    def assert_row(self, expected: str) -> None:
        self.assertEqual(self.rows(), [f"#10 change: {expected}"])

    def test_free_and_blocked(self) -> None:
        self.change["assignees"] = []
        self.assert_row("free")
        self.change["blockedBy"] = {"nodes": [{"number": 9, "state": "OPEN"}], "totalCount": 1}
        self.assert_row("blocked; by #9")

    def test_claimed_with_no_steps(self) -> None:
        self.assert_row("steps unfinished")

    def test_waiting_approved_and_building(self) -> None:
        self.steps(comment(STEPS_READY, 1))
        self.assert_row("waiting for the word to build; branch feature/x")
        self.steps(comment(STEPS_READY, 1), comment(APPROVED, 2))
        self.assert_row("approved to build; branch feature/x")
        self.git("switch", "--quiet", "--create", "feature/x")
        self.commit("feat: do it (1.1)")
        self.assert_row("building; branch feature/x")

    def test_at_its_gate(self) -> None:
        self.steps()
        self.pr(5, "feature/x")
        self.assert_row("at its gate; branch feature/x; PR #5")

    def test_merged_and_owing_nothing(self) -> None:
        self.change.update(state="CLOSED", stateReason="COMPLETED")
        self.steps()
        self.pr(5, "feature/x", merged=1, closes=self.change)
        self.change["comments"].append(comment(PLAN_NOTES, 1))
        self.assert_row("merged; branch feature/x; PR #5")
        self.assertEqual(self.line("owed"), "none")

    def test_closed_without_a_merge_and_dropped(self) -> None:
        self.change.update(state="CLOSED", stateReason="COMPLETED")
        self.assert_row("closed without a merge")
        self.change["stateReason"] = "NOT_PLANNED"
        self.assert_row("dropped")

    def test_a_hidden_or_outside_steps_comment_names_no_branch(self) -> None:
        self.change["comments"] = [comment(self.STEPS, 1, hidden=True), comment(self.STEPS, 2, association="NONE")]
        self.assert_row("steps unfinished")


class ReviewFindingsTest(ChangeLineCase):
    """Each case a review of the script reproduced."""

    def merged_stage(self, number: int, k: int, at: int, *, linked: bool = True) -> dict:
        stage = self.stage(number, k, branch=f"feature/{k}")
        stage.update(state="CLOSED", stateReason="COMPLETED")
        self.pr(number + 100, f"feature/{k}", merged=at, closes=stage if linked else None)
        return stage

    def test_a_merge_github_has_not_linked_still_counts_and_is_owed(self) -> None:
        self.merged_stage(11, 1, at=1, linked=False)
        self.change["comments"] = [comment(PLAN_NOTES)]
        self.assertEqual(self.rows(), ["#11 stage 1: merged; branch feature/1; PR #111"])
        self.assertEqual(self.line("owed"), "#11 stage 1 (PR #111)")

    def test_an_unlinked_merge_counts_before_github_closes_the_issue(self) -> None:
        stage = self.merged_stage(11, 1, at=1, linked=False)
        stage.update(state="OPEN", stateReason="", assignees=[{"login": "bot"}])
        self.assertEqual(self.rows(), ["#11 stage 1: merged; branch feature/1; PR #111"])

    def test_a_merge_older_than_the_stage_on_a_reused_branch_name_is_not_its_own(self) -> None:
        stage = self.stage(11, 1, branch="feature/1")
        stage["createdAt"] = "2026-01-05T00:00:00Z"
        self.pr(111, "feature/1", merged=1)
        self.assertEqual(self.rows(), ["#11 stage 1: free; branch feature/1"])

    def test_a_stage_merged_again_does_not_hide_one_merged_between(self) -> None:
        first = self.merged_stage(11, 1, at=1)
        self.merged_stage(12, 2, at=2)
        self.change["comments"] = [notes(1, day=2, minute=1)]
        self.prs["https://github.test/pull/111"]["mergedAt"] = "2026-01-02T00:00:00Z"
        self.pr(121, "feature/1", merged=3, closes=first)
        self.assertEqual(self.line("owed"), "#12 stage 2 (PR #112), #11 stage 1 (PR #121)")

    def test_notes_naming_a_stage_that_had_not_merged_when_posted_stop_the_run(self) -> None:
        self.merged_stage(11, 1, at=1)
        self.change["comments"] = [notes(1, day=1)]
        result = self.run_script()
        self.assertEqual((result.returncode, result.stdout), (1, ""), result.stderr)
        self.assertIn("stage 1", result.stderr)

    def test_a_blank_line_above_the_position_is_passed_over(self) -> None:
        self.change["comments"] = [comment("## Build notes\n\nThrough the plan.\n", 1)]
        self.assertEqual(self.line("notes"), "Through the plan; 1 showing; https://github.test/comment/1")

    def test_one_pull_request_without_its_full_stop_is_still_one_row(self) -> None:
        self.change["body"] = "## Stages\n\nOne pull request: the doc and the check.\n"
        self.assertEqual(self.rows(), ["#10 change: free"])

    def test_the_branch_is_not_the_one_it_was_cut_from(self) -> None:
        stage = self.stage(11, 1, assigned=True)
        stage["body"] = "## Branch\n\nCut from `main` and `origin/main`: `feature/x`.\n"
        self.pr(5, "feature/x")
        self.assertEqual(self.rows(), ["#11 stage 1: at its gate; branch feature/x; PR #5"])

    def test_posted_steps_naming_no_branch_stop_the_run(self) -> None:
        self.stage(11, 1, assigned=True, comments=(comment(STEPS_READY, 1),))
        result = self.run_script()
        self.assertEqual((result.returncode, result.stdout), (1, ""), result.stderr)
        self.assertIn("names no branch", result.stderr)

    def test_a_branch_deleted_on_origin_is_not_read_from_a_stale_ref(self) -> None:
        self.stage(11, 1, branch="feature/x", assigned=True)
        self.git("switch", "--quiet", "--create", "feature/x")
        self.commit("feat: do it (1.1)")
        self.git("push", "--quiet", "origin", "feature/x")
        self.git("switch", "--quiet", "main")
        self.git("branch", "--quiet", "--delete", "--force", "feature/x")
        self.git("-C", str(self.root / "origin.git"), "branch", "--quiet", "--delete", "--force", "feature/x")
        self.assertEqual(self.rows(), ["#11 stage 1: steps unfinished; branch feature/x"])

    def test_a_clone_of_one_branch_still_sees_pushed_step_commits(self) -> None:
        self.stage(11, 1, branch="feature/x", assigned=True)
        self.git("switch", "--quiet", "--create", "feature/x")
        self.commit("feat: do it (1.1)")
        self.git("push", "--quiet", "origin", "feature/x")
        self.git("switch", "--quiet", "main")
        self.git("branch", "--quiet", "--delete", "--force", "feature/x")
        self.git("update-ref", "-d", "refs/remotes/origin/feature/x")
        self.git("config", "remote.origin.fetch", "+refs/heads/main:refs/remotes/origin/main")
        self.assertEqual(self.rows(), ["#11 stage 1: building; branch feature/x"])


class UntestedRuleTest(ChangeLineCase):
    """Rules the script held that no case failed without."""

    def test_the_newest_of_two_merges_names_the_stage(self) -> None:
        stage = self.stage(11, 1)
        stage.update(state="CLOSED", stateReason="COMPLETED")
        self.pr(5, "feature/a", merged=1, closes=stage)
        self.pr(6, "feature/b", merged=2, closes=stage)
        self.change["comments"] = [comment(PLAN_NOTES)]
        self.assertEqual(self.rows(), ["#11 stage 1: merged; PR #6"])
        self.assertEqual(self.line("owed"), "#11 stage 1 (PR #6)")

    def test_a_list_of_blockers_cut_short_is_not_taken_as_whole(self) -> None:
        stage = self.stage(11, 1)
        stage["blockedBy"] = {"nodes": [], "totalCount": 1}
        result = self.run_script()
        self.assertEqual((result.returncode, result.stdout), (1, ""), result.stderr)
        self.assertIn("blockers", result.stderr)

    def test_an_owner_and_a_member_are_heard(self) -> None:
        for association in ("OWNER", "MEMBER"):
            with self.subTest(association):
                self.change["comments"] = [comment(PLAN_NOTES, 1, association=association)]
                self.assertEqual(self.line("notes"), "Through the plan; 1 showing; https://github.test/comment/1")


if __name__ == "__main__":
    unittest.main()
