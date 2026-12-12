# Known limits

ImportSleuth describes imports that can be inferred from syntax and files found below one source root. It cannot reproduce every Python import environment.

## Static analysis limits

- `importlib.import_module`, `__import__`, plugin loading, and names assembled at runtime are not resolved.
- Conditional imports are included as graph edges even if their branch may not run in a particular environment.
- Imports hidden behind platform checks, optional dependency checks, or `TYPE_CHECKING` are still recorded.
- Only `.py` source files are scanned; extension modules and generated runtime modules are not represented.
- Installed packages and modules outside the chosen source root are not graph nodes.

## Resolution limits

- The scanner uses file paths and dotted names, not the active interpreter's `sys.path`, packaging metadata, or editable-install configuration.
- A `from package import name` statement may refer to an attribute, a submodule, or both. The scanner links discovered local modules and may also link the package itself; it cannot determine runtime attribute binding without executing code.
- Namespace packages can be represented when their `.py` files are present, but the tool does not merge multiple roots or resolve external namespace portions.
- Likely-local unresolved imports are heuristically identified when the first name segment matches a discovered package root. Other missing imports may be external and are left unreported.
- Relative imports that climb above the discovered package are reported as invalid. A source root that begins inside a package can therefore affect name interpretation; point the source root at the importable package tree when possible.

## Metrics limits

Blast radius is a count of transitively dependent modules. It does not weigh edge strength, call frequency, file ownership, or runtime execution. A module with many importers is a place to review carefully, not necessarily the riskiest code.

Syntax errors and non-UTF-8 files are surfaced as scan issues; their import edges are not available. Compare reports use module and edge names, so moving a module appears as one removal plus one addition.
