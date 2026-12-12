# Command reference

## `importsleuth scan PROJECT`

Scans a project and emits a Markdown summary by default.

Options:

- `--source-root PATH`: choose a source tree relative to the project, or an absolute path.
- `--ignore-dir NAME`: skip another directory name. Repeat the option to add more names.
- `--format markdown|json|mermaid`: choose output format.
- `--output FILE`: write UTF-8 report output to a file.

## `importsleuth top PROJECT`

Ranks modules by transitive blast radius, then by direct dependents. `--limit N` controls how many rows to print. The same `--source-root` and `--ignore-dir` options are available. `--format json` emits the ranked module metrics as a JSON list.

## `importsleuth explain PROJECT MODULE`

Shows direct and transitive local dependents of a dotted module name and a shortest discovered path for each dependent. The same source and ignore options are available. Markdown is the default; `--format json` emits the impact records.

## `importsleuth diff BEFORE AFTER`

Scans both directories and compares module names, local edges, and cycle sets. `--source-root PATH` applies the same source-root choice to both snapshots. Output can be Markdown or JSON, optionally written using `--output FILE`.

Exit status is zero when the requested scan and report complete, and nonzero for invalid project paths or an unknown module in `explain`. Findings such as cycles and syntax errors are report data; they do not change the command's exit status.
