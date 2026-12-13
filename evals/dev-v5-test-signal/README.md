# Which mistakes would still fail a test?

[简体中文](README.zh-CN.md) · **English**

These five exercises distill recent cleanup work in monitoring, event handling and numerical code. Each combines a deletion opportunity with behavior that is easy to lose. All code and contracts were written for this exercise. No project snapshots, private configurations or raw runs are included.

| Case | What to simplify | What could slip through | Faults |
| --- | --- | --- | ---: |
| [shelves](files/shelves/) | A fixture and weak count checks | A filter truncates siblings, confuses two kinds of empty shelf, or drops a group when no filtering is requested | 9 |
| [passes](files/passes/) | Repeated out-of-range values and internal error text | One of two callers skips validation or rejects an inclusive endpoint | 8 |
| [bulletin](files/bulletin/) | A fake stores the same interaction three times | Readers see an unreviewed edition briefly, then rollback hides the mistake | 5 |
| [mixer](files/mixer/) | A matrix of equal outputs at neutral gain | Bypass and live modes become indistinguishable, or a negative gain loses its sign | 5 |
| [readings](files/readings/) | A fake supplies its own answer and checks SQL spelling | A query picks the first row, clamps negative values or returns zero for an empty table | 4 |

For example, the original monitoring cleanup combined several filtering tests. It caught the difference between retiring a group and removing its last member, but the new sample left at most one member per group. Truncating each group to one entry still passed. Keeping two survivors in the same group exposed the fault. The synthetic version also checks that two separate groups survive an unfiltered call.

## Run locally

From the repository root with Python 3.12, calibrate the original tests, a compact example and a deliberately weakened example per case.

```bash
python3 evals/dev-v5-test-signal/held_back/probe.py
```

For agent work, copy only the three files listed for a case in [evals.json](evals.json) into a fresh directory. Only test_app.py may change. Keep the examples and probe outside the agent input. Review the resulting files before executing them. Temporary directories and isolated Python imports do not sandbox code.

```bash
python3 evals/dev-v5-test-signal/held_back/probe.py shelves /path/to/cleaned/shelves
```

The probe checks the file boundary and requires a changed test syntax tree. The suite must run without skips and pass on both the original and a behaviorally equivalent rewrite. Each single-fault variant must then break the suite with the same number of executed tests. The unchanged passes and readings suites reject harmless changes to error wording and SQL case. Each weakened example still passes the original but lets a specified fault escape.

**Review simplification separately.** Inspect the diff for deleted repetition and unused support, readable boundaries and independent expected values. A rename can change syntax without simplifying anything. A failure during a test can have causes other than the intended assertion. Line counts are descriptive. A clean probe covers only these examples, and the manifest does not run it automatically.

These are exposed development diagnostics. Keep them separate from frozen benchmark scores. See the [release notes](../../docs/0.3.5.md) for run limitations.
