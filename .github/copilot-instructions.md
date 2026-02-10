# Copilot Instructions for `autocast`

This document provides guidance for AI coding agents working on the `autocast` codebase. Follow these instructions to ensure consistency and productivity.

## Project Overview

`autocast` is a Python library for automatic type conversion. It uses a graph-based approach to find conversion paths between types, leveraging registered transformation functions. The library supports popular frameworks like NumPy, PyTorch, Open3D, and OmegaConf, and is designed to be extensible for custom types.

### Key Features
- **Graph-Based Casting**: Uses BFS to find conversion paths.
- **Lazy Imports**: Backend modules are imported only when needed.
- **Extensibility**: Developers can register custom types and conversion functions.

### Major Components
- **Core Logic**: Implemented in `autocast/core.py`, which contains the main casting logic and graph traversal.
- **Framework-Specific Casts**: Located in `autocast/casts_*.py` files, each handling conversions for a specific library (e.g., PyTorch, Open3D).
- **Tests**: Found in `tests/`, ensuring the correctness of core logic and framework-specific casts.

## Developer Workflows

### Running Tests
Use `pytest` to run the test suite:
```bash
python -m pytest
```

### Adding a New Cast
1. Define the conversion function.
2. Register it using the `@acaster` decorator or `add_acast` function.
3. Write tests in `tests/` to validate the new cast.

### Publishing a Release
1. Update the version in `pyproject.toml`.
2. Tag the release and push tags:
   ```bash
   git tag vX.Y.Z
   git push origin --tags
   ```
3. Build and upload the package:
   ```bash
   python -m build
   twine upload dist/*
   ```

## Project-Specific Conventions

### Code Organization
- **Core Logic**: Keep the main casting logic in `core.py`.
- **Framework-Specific Casts**: Use separate files for each framework (e.g., `casts_torch_numpy.py`).
- **Tests**: Place all tests in the `tests/` directory.

### Type Conversion
- Use the `@acaster` decorator for simple conversions.
- Use `add_acast` for dynamic or runtime registrations.
- Ensure conversions handle nested collections (e.g., lists, dictionaries).

### Error Handling
- Raise `TypeError` for unsupported conversions.
- Use clear error messages to help users debug issues.

## Examples

### Registering a New Cast
```python
from autocast import acaster

class Foo:
    pass

class Bar:
    pass

@acaster(Foo, Bar)
def foo_to_bar(foo_instance):
    return Bar()
```

### Using `acast`
```python
from autocast import acast

result = acast(obj, TargetType)
```

## External Dependencies
- **NumPy**: For array manipulations.
- **PyTorch**: For tensor operations.
- **Open3D**: For 3D geometry.
- **OmegaConf**: For configuration handling.

Ensure these dependencies are installed when working on related features.

## Testing Guidelines
- Write tests for all new casts.
- Use `pytest` fixtures for reusable test data.
- Test edge cases, such as empty collections or unsupported types.

## Helpful References
- [README.md](../README.md): Overview and usage examples.
- [LICENSE](../LICENSE): Licensing information.

For questions or issues, refer to the contributing section in the README or open a GitHub issue.