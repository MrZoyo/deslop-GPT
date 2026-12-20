# Submission gate

Select one Git snapshot, run the shared [code review](review.md) on it, then decide whether the evidence supports proceeding. Stay read-only under the [mode rules](../SKILL.md#modes-and-authorization).

## Select the snapshot

Identify the repository and inspect `git status --short --branch --untracked-files=all`. Resolve the relevant revisions to commit IDs. Use the requested scope even when a different checkout or a newer working copy is available.

| Scope | Comparison |
| --- | --- |
| `gate commit` | For a normal pending commit, compare the index with HEAD using `git diff --cached` (empty base for an initial commit). Read staged files with `git show :path`. An unstaged fix or untracked dependency cannot rescue the index. For `--amend`, use HEAD's first parent as the base, or the empty tree for a root commit. Model a path list or `-a` only if specified. |
| `gate mr` (also PR) | Identify the actual target and source. Inspect `git diff <target>...<source>` from their merge base through the entire source tip, even on a clean checkout. Use files from the source revision. Exclude local edits. For an explicitly requested future draft, identify and include the intended pending changes and label the result as prospective. |
| `gate current branch` or bare `gate` | Identify the intended integration target. Review the branch from its merge base through HEAD, then inspect the index, working edits and intended untracked files. Use the combined result for the verdict. Distinguish it from what is staged or already committed. |

Never guess a target from the branch name or assume a tracking branch is the integration target. If the requested comparison cannot be established, identify what is missing. Do not stage files or change branches to construct it.

## Check coverage

Match the full path list against the diff. Inspect additions, deletions, renames and mode changes. Split long output by file and account for every hunk. Apply the review guide to this snapshot, including its callers and project rules. Cite lines from the reviewed version or the old side of a deletion.

Count verification only when it covers the selected content. Distinguish required checks from optional ones using the project's rules for this step. Report unavailable, skipped and failed checks separately.

Before deciding, confirm that the relevant revisions, index entries and in-scope file contents still match what you inspected. A clean status or unchanged list of filenames alone cannot establish this. If the snapshot changes, discard the old verdict and repeat the full comparison. If it cannot be pinned down, report the gap.

## Decide

Start with one verdict, the scope and the reviewed revisions or pending changes. Use the first applicable row. In addition to review blockers, flag newly introduced dead code, duplication or redundant logic as blocking only when the [HIGH evidence standard](../SKILL.md#confidence-and-apply-behavior) establishes that it serves no independent purpose. Similarity or a missing local caller alone is insufficient.

| Verdict | Condition |
| --- | --- |
| **BLOCKED** | The reviewed snapshot has a confirmed blocker or a required check failed on it. Also list any gaps. |
| **INCOMPLETE** | No confirmed blocker, but the diff is empty, the scope is uncertain, part of the change could not be reviewed, or required verification is missing. |
| **PASS** | The nonempty change was fully reviewed, all applicable mandatory checks are satisfied and no blockers remain. Suggestions alone do not block. |

Follow with the [review findings](review.md#report-findings) and verification limits. On BLOCKED or INCOMPLETE, stop before drafting a submission description or treating the change as cleared. A PASS applies only to this snapshot and scope. Reassess after any relevant change, including restaging, a rebase or a target update.

## Example

In the [fictional word puzzle](review.md#worked-examples), suppose the byte limit is staged and the letter-count fix exists only in the working file. `gate commit` returns **BLOCKED** even if local tests pass. If restaging the repair leaves no staged diff against HEAD, the next verdict is **INCOMPLETE** because there is no proposed change to review.
