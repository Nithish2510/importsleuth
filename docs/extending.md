# Extending ImportSleuth

ImportSleuth keeps its core dependency-free and uses public dataclasses so additional reports can be built without changing the scanner.

## Use from Python

```python
from importsleuth.analysis import explain_impact, find_cycles, module_metrics
from importsleuth.scanner import scan_project

graph = scan_project("examples/tiny_app")
print(find_cycles(graph))
print(module_metrics(graph))
print(explain_impact(graph, "parcelkit.models"))
```

Pass `source_root="app"` to `scan_project` to select a relative source directory. `ignore_dirs` accepts a set of directory names in addition to the built-in defaults.

## Suggested additions

- Add alternate resolution roots for monorepos with more than one source tree.
- Add an HTML or Graphviz exporter in a separate report module.
- Add a Git adapter that extracts temporary source snapshots, while keeping version-control concerns outside the parser.
- Add configurable entry points to focus impact reports on selected applications.
- Add tests with temporary package trees for each import form and cycle shape.

When adding a metric, document what its graph count means and what it does not mean. Keep source reading and AST handling in `scanner.py`, and avoid importing the code under analysis.
