---
name: push
description: Commit and push the current changes to a branch
argument-hint: "[short summary of what changed and why]"
---

# Commit and push

Decide, from context in hand plus `conventions/git.md`'s branch and commit rules (run `git status`/`git diff` if needed):

- branch name: the current branch, unless it is the default branch or breaks git.md's branch-name rules (`worktree-<name>` from a worktree Claude Code made itself, a sub-agent's or `claude --worktree`'s): then a new `type/short-description`, reusing `<name>` where it fits
- commit message
- exact list of files to stage

If the branch has an open PR (`gh pr view --json number,url,title,body,comments,reviewDecision`), check its description against what you're about to push, including `Closes #X` for an issue the push finishes. If stale, draft a revised title/body, keeping the human's wording where it still holds. A **Review** line is rewritten from the PR's comments (`conventions/specs.md`, "The PR body"). `reviewDecision` `APPROVED`: push no finding's fix without the reviewer's yes. The reviewer has ended the reviews (a decline, "no more reviews") and no ending comment says so yet: comment it first (`conventions/specs.md`, "What is said at a gate"). `$ARGUMENTS`, if given, is extra context.

Then run it, in this turn:

1. `git status`. Unexpected tree (mid-merge, or a change you did not make, listed or not): stop and ask. Your own changes meant for another commit stay unstaged.
2. Branch name needs changing:
   - on the default branch (`gh repo view --json defaultBranchRef -q .defaultBranchRef.name`): recovery only, as `KIT.md` has a session make its worktree before its first edit: the edits are already in this checkout and a worktree would leave them behind. Create and switch to the new branch here, not in a worktree.
   - on a branch that breaks the rules, no remote branch yet (`git ls-remote --exit-code --heads origin <branch>` fails): `git branch -m <new name>`.
   - on a branch that breaks the rules and is pushed: stop and ask, a rename would orphan the remote branch.
3. Stage exactly the listed files by name, never `git add -A` or `.`.
4. Commit with the message via heredoc, keeping its line breaks.
5. Push, with `-u origin <branch>` on the branch's first push.
6. PR description needed revising: apply with `gh pr edit`.
7. Stop. Opening a PR and merging are their own skills.

Report the commit (short hash and subject), the branch, whether the push succeeded, and any PR edit made.

A review's fixes, or changes the reviewer asked for, all pushed to an open PR: with the report, suggest, once for them all, each review "Which skills" gives (`conventions/specs.md`, "Review", "After a fix"), sized by "Sizing a suggestion" in `skills/change-stage/GATE.md`. Not where a change skill called this (it closes its own stop), or the same request asked for a review (run it). Reviews ended for this PR, in this session or by an ending comment that governs ("What is said at a gate", "Which governs"): suggest nothing, say what has not been reviewed. A decline or "no more reviews" in answer: comment it on the PR, in that section's form.
