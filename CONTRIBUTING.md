# Contributing

Thanks for helping improve ImportSleuth. Keep the scanner offline and avoid importing code from the project being inspected.

## Before changing code

- Read [the architecture guide](docs/architecture.md) and [known limits](docs/limits.md).
- Keep graph data immutable and make CLI output deterministic.
- Add or update examples and documentation when behavior changes.
- Add focused tests for scanner resolution and graph algorithms when contributing implementation changes.

## Development setup

```console
python -m pip install -e .
```

The package targets Python 3.11+ and uses only the standard library at runtime. Please include the command and Python version used when reporting manual verification.

## Pull requests

Describe the problem, the behavior you changed, and any static-analysis limits that remain. Keep each change focused so import resolution and impact metrics can be reviewed independently.
