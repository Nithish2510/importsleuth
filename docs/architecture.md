# Architecture

ImportSleuth is split into four small layers so parsing, graph analysis, output formatting, and command handling stay understandable.

## Scan pipeline

1. `scanner.scan_project` resolves the project directory and source root.
2. It discovers Python files, skipping common virtual environment, cache, build, and vendor directories.
3. Paths map to dotted module names. `__init__.py` represents its containing package.
4. Each file is decoded as UTF-8 and parsed with `ast.parse`. No scanned module is imported or evaluated.
5. `ast.Import` and `ast.ImportFrom` nodes are resolved only when their target exists among discovered modules. Likely local imports that do not resolve are recorded as issues.
6. The immutable `ProjectGraph` becomes input to analysis and report functions.

## Graph model

An edge `A → B` means module A contains an import that resolves to local module B. The scanner deduplicates repeated edges for graph calculations while retaining source path, line, and statement in the dependency record. This preserves useful evidence without inflating degree counts.

`analysis._adjacency` creates forward and reverse adjacency maps. An iterative two pass strongly connected component algorithm identifies cycles without relying on Python recursion depth. Any component with multiple modules, or a self edge, is a cycle. Reverse breadth first search computes affected dependents and shortest explanatory chains. A graph comparison uses set differences for module names, edges, and cycles.

## Reporting

`reports.py` renders scan, impact, and graph-difference results as Markdown or JSON. Mermaid output uses stable labels based on module names and emits one node per module. Reports are ordinary strings, so callers can use the analysis without invoking the CLI.

## CLI behavior

`cli.py` validates arguments, calls the scanner and analyzers, and writes UTF-8 output to standard output or a requested file. The console script is registered in `pyproject.toml`; `python -m importsleuth` uses the same entry point.

## Extending the project

The data records live in `models.py`. New graph algorithms belong in `analysis.py`; format-specific code belongs in `reports.py`; filesystem and AST concerns belong in `scanner.py`. See [extending ImportSleuth](extending.md) for practical additions.
