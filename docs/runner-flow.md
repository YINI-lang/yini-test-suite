# The Runner Flow

**The flow in a runner is:**
```txt
yini-test-suite runner
  -> finds .yini case
  -> decides mode: lenient or strict
  -> calls yini_parser_adapter.py
  -> adapter calls yini-parser-python
  -> adapter prints JSON or error
  -> yini-test-suite checks success/failure/output
```

When `--all-modes` is used, the runner executes the selected suite in lenient and strict mode and prints one combined summary. For `all --all-modes`, the order is smoke lenient, smoke strict, golden lenient, then golden strict.

At the end of a run, the runner prints the `yini-test-suite` version, adapter name, detected parser package version, declared YINI spec revision, selected suite, and UTC start time. These details appear above the results table, which shows the passed, failed, and total counts and the duration for each suite/mode group. The runner also prints the one-line summary in this form:
```txt
Summary: 169 passed, 4 failed, 173 total, duration 29.93 s
```

The runner resolves relative adapter paths from the working directory. When Go is available, the runner checks the adapter executable with `go version -m`. If the build info identifies the official Go parser, the final summary uses that module name and version, even if the executable is outside the checkout. Development builds may report a version that identifies the commit.

Otherwise, the runner looks for a `yini-parser-*` checkout around the adapter and uses its name and the version from its `package.json` or `pyproject.toml`. If it cannot find a version, including Go builds that report `(devel)`, it prints `Parser version: not detected`.

Before case processing begins, the CLI prints the `yini-test-suite` name and version. The next line shows the selected suite, supplied command options, and the adapter name. The adapter's own arguments are omitted from this line.

Per-case `PASS` and `FAIL` lines are always printed. Use `--show-progress` to also print a `RUN` line before each case executes.

A selected suite/mode group must contain at least one case. An empty group is reported as a failure so a malformed or empty custom case root cannot produce a false passing run.

If any group fails, the summary includes a `Failed groups:` section with one line per failing suite/mode group.
