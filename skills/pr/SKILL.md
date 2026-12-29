---
name: pr
description: Draft and open a pull request for the current branch
argument-hint: "[short summary of the change, optional]"
---

# Open a pull request

Reaching this skill means opening the PR is approved (user typed `/pr`, caller asked and got a yes, or a change's stage reached its gate): open with no draft review; the closing report is where it gets corrected.

`$ARGUMENTS`, if given, is extra context for the draft. In this turn:

1. **Get the branch pushed.** Uncommitted work, unpushed branch, or still on the default branch: follow `skills/push/SKILL.md` first.
2. **Check for an existing PR:** `gh pr list --head <branch>`. One open: report its URL and stop.
3. **Run the repo's full local check**, as `KIT.md`'s "Linting and formatting" says.
4. **Audit `git diff <base>...HEAD` for what CI cannot see.** CI never reads prose, so doc drift merges as easily as code: docs teaching a pattern the branch changed, review-enforced conventions, a doc page the repo's guidance ties to a file the branch touched. Search the tree for the branch's name too: a sentence calling the work unmerged or in review turns false at the merge. Fix what turns up and push it, unless it is large or needs a decision (`KIT.md`, "Findings"): that one waits, listed under **Waiting on you** in the body drafted next. Reached from `merge`, a push here voids the approval, and `merge` asks again.
5. **Draft title and body** from that diff, `git log <base>..HEAD` if you need the full change set, and `conventions/git.md`/`conventions/github.md`:
   - Title: `conventions/git.md`'s commit subject rules, at most 72 characters once `(#<PR>)` is appended (it becomes the squash subject). Breaking change: `!` plus a `BREAKING CHANGE:` body line saying what consumers must do. CI checks both.
   - **A change's pull request** is one whose branch is named under `## Branch` by an open stage of an open `change` issue or, for a change of one pull request, by that issue's steps comment from an `OWNER`, `MEMBER` or `COLLABORATOR` author. Look every time, told of a change or not. For each `<n>` from `gh issue list --label change --state open --limit 1000 --json number`:

     ```sh
     gh api --paginate 'repos/{owner}/{repo}/issues/<n>/sub_issues' -q '.[] | select(.state == "open" and ((.body // "") | contains("<branch>"))) | {number, body}'
     gh issue view <n> --json comments -q '.comments[] | select((.isMinimized | not) and (.body | contains("## Branch")) and (.body | contains("<branch>"))) | {authorAssociation, body}'
     ```

     The match also gives the number the body closes: the stage's issue, or else `<n>`.
   - Body: 1-3 bullet summary points plus a test plan checklist, naming each unrelated fix and listing each waiting finding under **Waiting on you** (`KIT.md`, "Findings"). A change's pull request takes the body `conventions/specs.md`, "The PR body", gives instead, written against the brief, the steps and the unhidden comments on their issues, and `mattpocock-skills:pr` is not used for it.
   - `Closes #X` for each issue merging finishes. Read `conventions/git.md`'s `Closes #X` rule first: confirm every number is an issue. No number in hand: no such line.
   - Both are published verbatim, every line written for a reader who never saw this conversation, saying what the change is. Notes to yourself and accounts of what was left out stay in the conversation, waiting findings aside.
6. **Open it:** `gh pr create` against the default branch (`gh repo view --json defaultBranchRef -q .defaultBranchRef.name`), title and body verbatim; body via `--body-file` or heredoc, keeping formatting.
7. **Read the body back** (`gh pr view --json body`) as that reader. Catches lines that only answer your own reasoning; fix with `gh pr edit`.
8. **Report** PR number and URL, and the title and body as opened. Then the reviews. The request turned them down ("no reviews"): name none, say the pull request has not been reviewed, and comment the ending on it (`conventions/specs.md`, "What is said at a gate"). A decline or "no more reviews" in answer: comment it likewise.
   - An ordinary pull request: where the repo's `CLAUDE.md` names reviews under `## Reviews` (or in the doc that heading points to), name those the diff matches, each with its size, its reason, and the agent and effort proposed ("Sizing a suggestion" in `skills/change-stage/GATE.md`), or say in one line that none is worth running.
   - A change's pull request (step 5) that `change-stage` did not call this skill to open: name, in the same form, those `conventions/specs.md`, "Review", "Which skills" picks, including its default when the repo has no table. Say the pull request has not been reviewed, then write the record ("Writing the record" in `skills/change-stage/GATE.md`).
   - A change's pull request `change-stage` called this skill to open: leave the reviews and the record to it.
