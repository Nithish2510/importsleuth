# ImportSleuth

**Find the Python modules a change can reach before you make the change.** ImportSleuth reads Python files with the standard library AST parser, builds a local import graph, spots cycles, and explains direct and transitive dependents. It never imports or executes the source it scans.

ImportSleuth is an offline command line tool with no runtime dependencies. It is designed for developers reviewing unfamiliar repositories, planning refactors, and checking how an import graph changes between two snapshots.

## What it reports

- Resolved local import edges for `import` and `from ... import ...` statements.
- Import cycles, found as strongly connected components.
- Direct dependents and transitive change impact for a module.
- A ranked view of modules by blast radius, direct dependents, imports, and line count.
- Newly added and removed modules and edges between two project snapshots.
- Syntax errors, invalid relative imports, duplicate module names, and unresolved imports that appear to be local.
- Markdown, JSON, and Mermaid graph output.

## Install

Python 3.11 or newer is required. Install from a checkout:

```console
python -m pip install .
```

For local development, use an editable install:

```console
python -m pip install -e .
```

After installing in editable mode, the module entry point is also available:

```console
python -m importsleuth --help
```

## Quick start

Scan the included example project after installing ImportSleuth:

```console
importsleuth scan examples/tiny_app
```

Rank modules by how many other local modules can be reached through reverse imports:

```console
importsleuth top examples/tiny_app --limit 5
```

Explain which modules depend on one module and show the shortest discovered chain:

```console
importsleuth explain examples/tiny_app parcelkit.models
```

Write a machine-readable graph or a Mermaid diagram:

```console
importsleuth scan examples/tiny_app --format json --output graph.json
importsleuth scan examples/tiny_app --format mermaid --output graph.mmd
```

Compare two source snapshots. The `--source-root` option is applied to both directories:

```console
importsleuth diff ./before ./after --source-root src
importsleuth diff ./before ./after --source-root src --format json --output changes.json
```

If a project has a `src/` directory, it is selected automatically. Otherwise, the project directory itself is scanned. Override that choice with `--source-root`:

```console
importsleuth scan . --source-root app
```

Skip extra generated or vendored folders by name:

```console
importsleuth scan . --ignore-dir generated --ignore-dir vendor
```

## Reading blast radius

For each module, **imports** counts distinct local modules it imports directly. **Imported by** counts distinct direct importers. **Blast radius** counts other modules that transitively depend on it, following reverse import edges. These are graph counts, not a prediction of runtime behavior or a score of code quality.

`explain` lists dependent modules with the shortest chain ImportSleuth found. A path like `parcelkit.summary → parcelkit.service → parcelkit.models` means a change in the last module may affect the first through the middle one.

## How it works

The scanner maps `.py` files under the chosen source root to dotted module names. It parses each readable file with `ast.parse`, inspects import nodes, and resolves names against the modules found in that tree. Graph analysis uses an iterative two pass strongly connected component algorithm for cycles and breadth first traversal for impact paths. See [the architecture guide](docs/architecture.md) for details.

## Scope and limits

ImportSleuth is intentionally static. It does not evaluate imports or run project code. Dynamic imports, plugin registries, conditional runtime behavior, installed dependencies outside the scanned tree, and import path changes caused by packaging configuration cannot be resolved reliably. Namespace packages are represented by their discovered Python files. See [known limits](docs/limits.md) before treating a report as complete.

The project name and this feature combination are newly assembled for this repository, but no one can guarantee that no similar tool or project exists anywhere. The goal is a useful, understandable implementation that can be extended and discussed in an interview.

## Project layout

```text
src/importsleuth/       scanner, graph algorithms, reports, and CLI
docs/                   architecture, limits, and command reference
examples/tiny_app/      small Python package to scan
examples/cycle_case/    small intentional import cycle to inspect
```

## License

MIT. See [LICENSE](LICENSE).
