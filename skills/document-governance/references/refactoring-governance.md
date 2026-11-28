# Refactoring-Style Document Governance

## Scope And Acceptance

Use this workflow for large-scale restructuring, migration, or simplification of an existing documentation system. Small local corrections can use the main skill's scoped workflow.

Perform the reconstruction in a separate Git worktree. An independent subagent must compare the original and candidate documentation for information completeness and internal consistency. Only a passing review permits treating the reconstruction as successful and merging it into the original branch. Self-review and mechanical checks do not replace this gate.

## Establish The Baseline

Record the original repository, branch, baseline commit, and approved scope. Inspect uncommitted and concurrent changes; never discard, stash, or silently include unrelated work. If in-scope information is uncommitted, preserve an agreed reviewable snapshot so the reviewer compares the actual starting material, not an older HEAD.

Create the worktree from that baseline using a dedicated branch or detached worktree. For unversioned source documents, explain and use an isolated temporary snapshot repository; do not initialize or replace the live directory's repository implicitly. The same comparison gate applies before copying an accepted result back.

Identify the intended responsibilities and reading path before rewriting. Record known uncertainties and explicitly authorized removals; unresolved design or archival decisions remain unresolved.

## Refactor In The Worktree

Restructure and simplify only inside the worktree. Keep file count small; use sections and existing topical files before splitting responsibilities into additional documents.

Keep a concise comparison aid showing where important source content goes: retained, consolidated, moved, or explicitly removed with the reason. Preserve original records and evidence boundaries; do not turn proposals into decisions, observations into verification, or old-version results into current acceptance. Apply the repository's agreed archival policy rather than inventing a new one during relocation.

Install repository-level rules and self-contained Fact/State/Record headers. Deliverables use their natural form and clarify ambiguity with semantic labels. Update affected references and run scoped checks without treating the checks as the acceptance verdict.

## Independent Comparative Review

Freeze an identifiable candidate revision or content manifest and delegate review to a subagent that did not perform the reconstruction. Supply the user's requirements, both baseline and candidate, the comparison aid, and known limits. The reviewer must read both sides, not merely the author's summary or the diff, and must not modify them.

Require the reviewer to check information coverage and explain omissions; verify responsibility boundaries, current statements, proposal/decision distinctions, version applicability, links, local maintenance headers, and the absence of needless fragmentation. Ask it to recover goals, current state, unresolved questions, and a representative next action from the candidate's reading path alone.

The report must identify the compared revisions, evidence locations, uncovered scope, and an explicit PASS or FAIL. Missing review capability or insufficient coverage is UNVERIFIED, not PASS. Findings are critiques to check against the source, not authorization to change design decisions.

If the review fails, repair the worktree and submit the changed candidate for independent review again. Do not claim success or merge with unresolved blocking findings; discuss scope changes with the user rather than redefining failure as acceptance.

## Integrate Only After Approval

After a PASS, record the review's scope and candidate identity. Check the original branch and working tree for concurrent changes before integration. If conflict resolution, new edits, or baseline changes affect reviewed content or its consistency, obtain a new independent review of the resulting candidate.

Merge only the reviewed worktree result into the original branch, following the repository's commit/merge authorization rules and preserving unrelated changes. For a temporary snapshot repository, first merge the reviewed result there, verify that the live source still matches the captured baseline, then apply only the reviewed changes back to it.

Verify that the integrated content matches the accepted candidate and that the reading path is intact. Report the baseline, candidate, independent verdict, actual integration outcome, and remaining limits. Remove the worktree only when its changes and review evidence are safely retained; a proposed or unmerged candidate is not a completed reconstruction.