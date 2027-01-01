# Written records

Issues, ADRs, specs and convention docs outlive the conversation that produced them and are acted on by someone who never saw it.

## The body stands alone

- Everything needed to act belongs in the body: open decisions, docs that must change alongside the code, the reasoning behind a choice that looks arbitrary, and whatever the conversation built that the reader would otherwise rebuild (a prompt or script that worked, where each change goes, what it cost).
- Before filing, read it as the person who will act: it is finished when they could start the first step without asking. Planning to brief them means something is missing.
- A later finding that changes the body is edited into it, not left in a comment beneath, where a reader of the body alone would miss it.
- When a design changes partway through a PR, search the tree, the PR body and the issues it links for the old design's names and its description, and fix what turns up before the next review. A review run before the move does not cover the new text.

## Exemptions and violations

- An exemption list gives each entry's reason in terms of the rule it escapes, so the reason could refuse an entry. A reason describing what the code does instead ("uses the raw driver", "runs at startup") can't be audited, and the list grows by precedent.
- Known violations of a convention live in the issue tracker, not the convention doc: the doc outlives them, and a stale list of files reads as permission.
- When the cause of a linter or type-checker complaint is wider than the change in hand, fix it on the branch unless it is large or needs a decision (`KIT.md`, "Findings"). Until it is fixed, don't rewrite locally when the rewrite's only gain is a quiet tool, and don't suppress because a neighbouring function does. Suppress with the reason beside it, in terms of the rule the code escapes (as for an exemption's reason, above), and raise the cause as that section says, naming the suppression.

## Convention docs

A convention doc is read by people as well as agents. It states git and GitHub mechanics as plain facts and leaves the agent-instruction vocabulary (act-then-show, ask first, dispatching a subagent) to `KIT.md` and the skills, so it reads without either open.

## Citing a heading

In the kit's own instruction files, a quoted phrase that starts with a capital cites a heading or bold lead-in, and `just lint` checks that it is there ([ADR 085](../docs/decisions/085-lint-checks-citations-not-size.md)). Name the file beside the quote, joined by "in", "of", a comma, a bracket or a possessive, as in `"The brief" in specs-plan.md`. With no file beside it, the name must be in the citing file or in one it names before its first section or list item, and in only one of them. A quote that cites nothing is reworded, or added to the allow-list in `scripts/check_citations.py` with its reason. Quotes inside code are not read. A line with an unpaired quote or backtick fails, so write a lone one inside code.

That a cited heading exists does not show that a run is sent to it. A new rule, or a new route to an old one, also needs a line, in each run that acts on it, naming its file.

## Style follows the primary reader

([ADR 066](../docs/decisions/066-style-follows-the-primary-reader.md))

- **Agents first** (`KIT.md`, `CLAUDE.md`, `docs/reviews.md`, skill bodies): telegraphic. No articles or filler, clauses folded with a colon, fragments in bullets and steps.
- **People first** (`conventions/`, ADRs, `README.md`): concise full sentences.
- Either way, keep each rule's conditions and exceptions ("unless", "only when") explicit, and write a full sentence where a fragment could be read two ways. Never shorten away step order, "Done when" criteria, headings other files cite, or strings a script matches.
- A file with both audiences takes the first reader's style; when unsure, full sentences.
