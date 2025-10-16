# Linting Guidelines for Hello World App

## Overview

This project uses **Ruff** as the primary linting and formatting tool for Python code. All code must pass Ruff checks with zero errors or warnings before being committed.

## Configuration

Ruff configuration is located in `backend/pyproject.toml` with the following key settings:

- **Line length**: 88 characters
- **Indent width**: 4 spaces
- **Target version**: Python 3.11+
- **Quote style**: Double quotes
- **Import sorting**: Enabled with `app` as known first-party

## Key Linting Rules

### 1. List Concatenation (RUF005)
❌ **Don't do this:**
```python
processors = processors + [renderer]
```

✅ **Do this instead:**
```python
processors = [*processors, renderer]
```

### 2. Unused Function Arguments (ARG001)
❌ **Don't do this:**
```python
def _add_service_metadata(logger: Any, method_name: str, event_dict: dict[str, Any]):
    # logger and method_name are unused
```

✅ **Do this instead:**
```python
def _add_service_metadata(_logger: Any, _method_name: str, event_dict: dict[str, Any]):
    # Prefix unused arguments with underscore
```

### 3. Nested If Statements (SIM102)
❌ **Don't do this:**
```python
if call_args:
    if settings.effective_log_format == "json":
        # do something
```

✅ **Do this instead:**
```python
if call_args and settings.effective_log_format == "json":
    # do something
```

### 4. String Quotes (Q)
❌ **Don't do this:**
```python
message = 'Hello World'
```

✅ **Do this instead:**
```python
message = "Hello World"
```

### 5. Import Ordering (I)
Imports should be ordered as follows:
1. Standard library imports
2. Third-party imports
3. Local application imports

```python
import json
import logging
from typing import Any

import structlog
from fastapi import FastAPI

from app.logging import configure_logging
from app.settings import Settings
```

## Commands

### Check for Issues
```bash
cd backend
source .venv/bin/activate
ruff check .
```

### Auto-fix Issues
```bash
ruff check --fix .
```

### Format Code
```bash
ruff format .
```

### Check Import Order
```bash
ruff check --select I .
```

### Fix Import Order
```bash
ruff check --select I --fix .
```

### Run All Checks
```bash
ruff check . && ruff format .
```

## Pre-commit Hooks

The project uses pre-commit hooks that automatically run on every commit:

1. **Ruff linting** - Checks for code quality issues
2. **Ruff formatting** - Formats code according to style rules
3. **Trailing whitespace** - Removes trailing whitespace
4. **End of files** - Ensures files end with newline
5. **YAML/JSON/TOML validation** - Validates configuration files
6. **Merge conflict detection** - Prevents commits with merge conflicts
7. **Large file detection** - Prevents committing large files
8. **Python AST validation** - Validates Python syntax
9. **Docstring validation** - Ensures proper docstring placement
10. **Debug statement detection** - Prevents committing debug statements
11. **Test naming conventions** - Ensures proper test naming
12. **Security checks** - Detects private keys and AWS credentials
13. **Case conflict detection** - Prevents case-sensitive file conflicts

## IDE Integration

### VS Code
Install the Ruff extension for real-time linting and formatting:
```bash
code --install-extension charliermarsh.ruff
```

### PyCharm
Configure Ruff as an external tool:
1. Go to Settings → Tools → External Tools
2. Add new tool with:
   - Name: Ruff
   - Program: `ruff`
   - Arguments: `check $FilePath$`
   - Working directory: `$ProjectFileDir$`

## Common Issues and Solutions

### Issue: "Consider `[*list, item]` instead of concatenation"
**Solution**: Use unpacking syntax instead of list concatenation.

### Issue: "Unused function argument"
**Solution**: Prefix unused arguments with underscore (`_arg_name`).

### Issue: "Use a single `if` statement instead of nested `if` statements"
**Solution**: Combine conditions using `and` operator.

### Issue: "Use double quotes for strings"
**Solution**: Use double quotes instead of single quotes.

### Issue: "Import order is incorrect"
**Solution**: Run `ruff check --select I --fix .` to auto-fix import order.

## Enforcement

- **Pre-commit hooks** prevent commits with linting errors
- **CI/CD pipeline** (when implemented) will fail on linting errors
- **Code reviews** should check for linting compliance
- **Never bypass** linting checks - fix the issues instead

## Best Practices

1. **Run linting frequently** during development
2. **Fix issues immediately** rather than accumulating them
3. **Use auto-fix** when possible (`ruff check --fix .`)
4. **Configure your IDE** for real-time feedback
5. **Review pre-commit hook output** before committing
6. **Keep configuration updated** as project evolves

## Troubleshooting

### Pre-commit Hook Fails
1. Check the error message in the terminal
2. Run `ruff check .` manually to see all issues
3. Fix issues using `ruff check --fix .`
4. Try committing again

### IDE Not Showing Linting
1. Ensure Ruff extension is installed
2. Check that virtual environment is activated
3. Verify Ruff is installed in the virtual environment
4. Restart IDE if necessary

### Import Order Issues
1. Run `ruff check --select I .` to see import issues
2. Use `ruff check --select I --fix .` to auto-fix
3. Manually reorder if auto-fix doesn't work

Remember: **Clean code is maintainable code. Linting helps ensure consistency and quality across the entire project.**
