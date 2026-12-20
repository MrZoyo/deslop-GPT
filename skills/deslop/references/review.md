# Code review

What must this change accomplish? What could go wrong for a caller even if every test passes? Review the change against the project's own rules. Use the [Skill's authorization and verification rules](../SKILL.md#modes-and-authorization) throughout. Keep feedback local unless the user separately asks to post it.

## Establish the comparison

- Read the task, applicable project instructions, contribution guide, formatter and lint configuration. Check nearby code for naming, error handling and test conventions. Cite the applicable rule for a style finding. Skip personal preferences and broad reformatting.
- Use the exact snapshot selected by a gate when present. For standalone review, honor the requested commit, patch or module. For an MR/PR or current branch, use the same [Git comparisons](gate.md#select-the-snapshot) without issuing a gate verdict. Separate prerequisite changes in a stack. State missing history or an unknown base. Do not attribute a defect to a change you cannot identify.
- Follow a representative input from a real entry point through the changed code to an observable result. Compare with the previous path under the same conditions when available. Use existing checks in read-only mode where possible. Distinguish static reasoning from reproduction.
- Before `review apply`, verify the checkout and files to edit match the reviewed version. If they differ, report the mismatch and findings without switching branches or editing.

## Challenge the design

For each new layer or option, ask which supported use would break without it. Check the relevant questions below, then look for a caller that would disprove your proposed simplification.

| Question | What to check |
| --- | --- |
| Is the change doing useful work? | Trace new symbols to callers, including callbacks, configuration and public entry points. Look for dead code, duplicate implementations, repeated checks and unused results. Verify upstream guarantees and side effects before suggesting removal. See [Code smells](code-smells.md) for counterexamples. |
| Who owns the rule? | Try changing one option. Which declarations, defaults and dispatch sites must stay in sync? Look for an existing configuration or function that can express the change. Keep independent public names, plugin hooks and resource lifetimes when callers rely on them. |
| What does the consumer receive? | Check units, identity, freshness, encoding, and the difference between absent, empty and failed results. Trace conversions back to the source. Keep a conversion that enforces a real boundary. |
| Where did the failure start? | Before accepting a new retry, fallback or wider tolerance, trace the first failing step. Check that the failure is recoverable and the operation safe to repeat. Keep required error translation and resource cleanup. |
| When is the decision valid? | Separate choices fixed for one operation from state that can change before execution. Identify who can confirm completion. Check cancellation, retries and repeated events for premature or duplicate side effects. Preserve transaction and cleanup guarantees. |
| Could a test pass after a real failure? | Try a skipped action, stale result or downstream failure. Identify the assertion that would catch it. Check forbidden intermediate effects as well as final state. A fake that replaces the very decision being tested can hide a regression. |
| Does the patch fit the task? | Check compatibility promises, direct callers, error propagation, tests and docs. Flag unrelated changes that can be reviewed independently. Keep necessary migrations together. Require comparable measurements for performance claims. |

## Worked examples

These scenarios are fictional.

**A word limit.** A puzzle accepts up to five letters from a fixed alphabet including `é` and `è`. A patch replaces the letter count with the UTF-8 byte length. All the tests use plain ASCII. The five-letter word `élève` takes seven bytes, so it now fails. Use the existing alphabet parser's letter count and check both the limit and one letter over. Keep a separate byte cap on the network message if the protocol requires it.

**A spoiler in a notification.** A quiz must hide the answer until a round closes. A new hint handler broadcasts the answer, then clears it from the visible page. A snapshot of the page still passes. Observe the messages received by a player before and after the close event. Keep the early notification if it carries only the permitted hint. A hint and an answer may use the same delivery function.

**Two color lists.** A drawing app duplicates its palette in a keyboard shortcut menu. If every selectable color must have a shortcut and the menu already supports generated entries, suggest deriving both from the palette. If shortcuts are user-defined and survive palette changes, preserve their independent bindings. Count the facts that must change together before proposing a shared abstraction.

## Report findings

Lead with findings in a standalone review. For a gate, put the verdict first. Order findings by impact. Point to the changed file and line when available. Give the triggering input, consequence, supporting rule or call path, smallest remedy and a check that distinguishes the fix.

> **Blocking** — `puzzle.py:18` rejects a valid five-letter guess. The new byte check counts `élève` as seven. Count parsed letters here and verify that `élève` passes while `élèves` fails.

Reserve **blocking** for a violated requirement, broken contract or concrete failure path. Label maintainability improvements **suggestions**. Keep open questions and pre-existing issues separate. Review severity never sets cleanup confidence. With `review apply`, report what changed, what remains out of scope and how the edits were verified.

On re-review, check the latest available base and head. Mark prior findings resolved, still present or unverified, then inspect the new diff for regressions. Finish with readiness for the requested scope, checks run, failures and gaps. If nothing actionable surfaced, say so plainly.
