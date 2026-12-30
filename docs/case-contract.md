# Case Contract

This document defines how test cases are organized in `yini-test-suite`.

Its purpose is to make YINI test cases:
- Easy to discover.
- Easy to validate.
- Consistent across parser implementations.
- Predictable for both humans and tooling.

## Purpose

A test case in `yini-test-suite` is a small input/output contract.

Each case tells `yini-test-suite`:
- What YINI input to run.
- In which parser mode it should be run.
- Whether parsing is expected to succeed, warn, or fail.
- What output is expected on success or warning.

---

## Directory structure

Test cases are stored under the top-level `cases/` directory.

Example structure:
```text id="wawh7b"
cases/
  golden/
    lenient/
      valid/
      warning/
      invalid/
    strict/
      valid/
      warning/
      invalid/
  smoke/
    lenient/
      valid/
      warning/
      invalid/
    strict/
      valid/
      warning/
      invalid/
```

---

## Optional UTF-8 BOM profile

The `cases/profiles/utf8-bom` directory is a separate case root with the usual
`golden` and mode directories. Use `golden --all-modes --cases-root <profile-path>`
to check BOM acceptance for implementations that support it. The default case
root selects the core smoke and golden suites.

---

## Case Corpus Manifest

The packaged case corpus SHOULD include `cases/manifest.json`.

The manifest declares metadata that applies to the full packaged case corpus, including the YINI specification revision targeted by the cases.

Example:
```json
{
    "yini_spec_revision": "1.0.0-RC.7x",
    "description": "YINI spec revision targeted by this packaged test corpus."
}
```

The runner prints the manifest's `yini_spec_revision` value in its terminal summary.

---

## Case categories

### Smoke
Smoke cases are small, practical tests used as a quick confidence check. They should run fast and cover common real-world usage.

### Golden
Golden cases are tests with fixed expected output. They verify that a parser produces the correct result for known input.

### Edge (reserved)
Edge cases focus on unusual, subtle, or boundary behavior, such as empty values, duplicate keys, repeated sections, string escapes, numeric corner cases, and nesting limits.

The current runner supports only `smoke`, `golden`, and their combined `all` selection. `edge` is reserved for a future suite and must not be added to the corpus until runner support is introduced.

---

## Parser mode

The directory path defines the parser mode:

- `lenient/` means the case must be run in lenient mode.
- `strict/` means the case must be run in strict mode.

The runner MUST NOT guess the mode from file contents.

---

## Case result categories

The directory path also defines whether parsing is expected to succeed, warn, or fail:

- `valid/` means parsing is expected to succeed.
- `warning/` means parsing is expected to succeed and emit expected warning diagnostics.
- `invalid/` means parsing is expected to fail.

---

## Valid case format

A valid case must contain:
- One `.yini` input file.
- One matching `.json` expected-output file.

Example:

```text
cases/smoke/lenient/valid/basic-config.yini
cases/smoke/lenient/valid/basic-config.json
```

```text
cases/smoke/strict/valid/basic-config.strict.yini
cases/smoke/strict/valid/basic-config.strict.json
```

Both files must have the same base name.

For a successful valid case:
- The adapter must succeed.
- The adapter must return exit code `0`.
- The adapter must print valid JSON to `stdout`.
- The actual JSON output must match the expected `.json` file.

---

## Warning case format

A warning case must contain:
- One `.yini` input file.
- One matching `.json` expected-output file.
- One matching `.warning.json` expected-warning file.

Example:

```text
cases/golden/lenient/warning/duplicate-key-first-wins.yini
cases/golden/lenient/warning/duplicate-key-first-wins.json
cases/golden/lenient/warning/duplicate-key-first-wins.warning.json
```

All files must have the same base name, except that the warning file uses the `.warning.json` suffix.

For a successful warning case:
- The adapter must succeed.
- The adapter must return exit code `0`.
- The adapter must print valid JSON to `stdout`.
- The actual JSON output must match the expected `.json` file.
- The adapter must emit the expected warning diagnostics to `stderr`.

An expected-warning file must contain a JSON array. Each entry must be an object with a string `contains` field.

Example:

```json
[
    {
        "contains": "duplicate key"
    }
]
```

Each `contains` value must appear somewhere in the adapter's `stderr`.

The current RC.7x corpus requires explicit assignment values in both modes.
Missing and comment-only values are errors and belong under `invalid/`, without
expected-output or warning sidecars. Case-insensitive `None` is a null alias;
`null` remains the canonical spelling.

Empty sections contain neither members nor subsections and are valid in both
modes. Their cases deliberately require the recommended warning, following
the SHOULD-level warning policy below. A parent containing subsections is not
empty.

Some warnings are only SHOULD-level in the YINI specification, such as empty
documents, misplaced shebang-like lines, mixed line endings in lenient mode,
and deprecated `%` binary prefixes in either mode.
This corpus deliberately requires those warnings too. Cases covering them also
belong under `warning/`.

The `%` form remains valid and has the same value as `0b`. Its warning fixtures
match `%`, `deprecated`, and `0b` in `stderr` to check the deprecation diagnostic
and the recommendation to use `0b` without requiring a complete message.

Section 5.3.1 recommends a space or tab before an unquoted section name that
starts with `_`. This corpus requires a readability warning in both modes when
that whitespace is missing, including when the entire name is `_` (`^_`).
Each readability-warning fixture has one triggering header and matches `space or tab`,
`unquoted section name`, and `_` in `stderr`. Suggested wording is: "Add a space
or tab before an unquoted section name starting with `_` for readability."
The warning must preserve the section name and depth. For example, `^_^_a`
and `^_^ _a` both name `_a` at depth 2.

The space, tab, and backticked-name valid fixtures check parsed output.
Valid cases do not assert the absence of warnings. Parser-level tests should
check that these forms do not produce this readability warning.

A document declaring `@yini lenient` and parsed in strict mode requires a
mode-mismatch warning and must still pass all strict-mode checks. A document
declaring `@yini strict` and parsed in lenient mode must fail. The successful
strict-mode mismatch fixture matches `lenient` and `strict` in `stderr` so that
the diagnostic identifies both modes without requiring a parser-specific code.

---

## Invalid case format

An invalid case must contain one `.yini` input file.

Example:

```
cases/smoke/strict/invalid/duplicate-top-section.yini
```

For an invalid case:
- The adapter must fail.
- The adapter must return a non-zero exit code.
- The adapter should print a readable error message to `stderr`.

At the first stage, `yini-test-suite` does not require an expected error file for invalid cases. It is enough that the adapter fails correctly.

---

## File naming

Case file names should be descriptive and should preferably use lowercase letters, digits, and hyphens. Related files should keep the same base name.

YINI input files that are expected to be parsed in strict mode MAY end with `.strict.yini`. However, the filename alone never decides in which mode the parser operates, parser mode is dispatched when running the parser.

---

## JSON expectations

Expected `.json` files must contain valid, machine-readable JSON and represent the canonical expected parsed output for the case. Non-standard values such as `NaN` and `Infinity` are not valid JSON and are rejected.

For valid cases, `yini-test-suite` compares the parsed JSON values, not raw text formatting. Differences in whitespace or indentation do not matter; the data structure itself must match. Boolean values and numbers are distinct, so `true` does not match `1`.

Expected `.json` SHOULD still be pretty-formatted (using 4-space indentation) so it's nicer for humans to read during debugging and development.

Source line endings in multiline string values become LF (`\n`) in both modes,
including Raw and Escaped Triple-Quoted Strings and Block Strings. Expected JSON
must reflect this normalization. Characters produced by escape sequences, such as
`E"\r\n"`, retain their values.

The mixed-line-ending fixtures deliberately contain different source line-ending
forms. Their `.gitattributes` entries disable Git text normalization. Preserve
their bytes when editing them; the corpus tests check that they remain mixed.

---

## One case, one purpose

Each case should ideally test one main behavior. This makes failures easier to understand, debug, and maintain.
