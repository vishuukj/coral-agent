# Contributing to Coral Agents

Thank you for your interest in contributing to Coral Agents! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Focus on the code, not the person
- Help others learn and grow

## Getting Started

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/coral-agents/coral-agents.git
cd coral_agents

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test
pytest tests/test_core.py::test_engine_creation
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint code
ruff check src/ tests/

# Type checking
mypy src/
```

## Development Workflow

### 1. Create a Branch

```bash
git checkout -b feature/your-feature-name
```

Branch naming conventions:
- `feature/`: New features
- `fix/`: Bug fixes
- `docs/`: Documentation updates
- `refactor/`: Code refactoring
- `test/`: Test additions

### 2. Make Changes

- Write clean, well-documented code
- Add tests for new functionality
- Update documentation as needed
- Follow PEP 8 style guidelines

### 3. Commit Your Changes

```bash
git add .
git commit -m "Brief description of changes"
```

Commit message guidelines:
- Use imperative mood ("Add feature" not "Added feature")
- Keep first line under 50 characters
- Add detailed explanation if needed
- Reference issues: "Fixes #123"

### 4. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a PR on GitHub with:
- Clear title and description
- References to related issues
- Screenshots for UI changes (if applicable)

## Adding New Features

### New Connector

1. Create file in `src/connectors/`
2. Implement `Connector` interface
3. Add configuration class
4. Add to `__init__.py`
5. Write tests in `tests/`
6. Update documentation

Example:
```python
# src/connectors/my_connector.py
from src.connectors.base import Connector, ConnectorConfig

class MyConnectorConfig(ConnectorConfig):
    custom_setting: str

class MyConnector(Connector):
    async def get_schema(self) -> Dict[str, List[str]]:
        # Implementation
        pass
    
    async def execute_query(self, query: str) -> List[Dict[str, Any]]:
        # Implementation
        pass
```

### New Agent

1. Create file in `src/agents/`
2. Implement agent factory and task factory
3. Add to `__init__.py`
4. Integrate into `DataCrew` if global
5. Add example usage

### Bug Fixes

1. Create a test that reproduces the bug
2. Verify test fails
3. Fix the bug
4. Verify test passes
5. Check no regressions

## Documentation

### Writing Documentation

- Use Markdown format
- Include code examples
- Explain the "why" not just the "how"
- Keep documentation up-to-date

### Docstrings

Follow Google-style docstrings:

```python
def function(arg1: str, arg2: int) -> dict:
    """Brief description.
    
    Longer description if needed.
    
    Args:
        arg1: Description of arg1
        arg2: Description of arg2
    
    Returns:
        Description of return value
    
    Raises:
        ValueError: When something is wrong
    
    Example:
        >>> function("test", 42)
        {'result': 'value'}
    """
```

## Testing

### Test Structure

```python
import pytest
from module_under_test import function

@pytest.fixture
def setup():
    """Setup for tests."""
    return {"data": [1, 2, 3]}

def test_function_success(setup):
    """Test successful case."""
    result = function(setup["data"])
    assert result == expected

def test_function_error():
    """Test error case."""
    with pytest.raises(ValueError):
        function(invalid_data)
```

### Test Coverage

- Aim for >80% coverage
- Focus on critical paths
- Test error conditions
- Test edge cases

## Performance

When adding new features:
- Profile code to identify bottlenecks
- Use appropriate data structures
- Consider memory usage
- Cache when appropriate

## Accessibility

- Make interfaces intuitive
- Provide clear error messages
- Document non-obvious behavior
- Consider different user skill levels

## Security

- Never commit credentials
- Use environment variables for secrets
- Validate user input
- Report security issues privately

## Release Process

1. Update version in `pyproject.toml`
2. Update `CHANGELOG.md`
3. Create release notes
4. Tag release: `git tag v0.1.0`
5. Build and publish to PyPI

## Getting Help

- Check existing issues and PRs
- Ask questions in discussions
- Reach out to maintainers
- Review documentation

## Recognition

Contributors will be:
- Listed in `CONTRIBUTORS.md`
- Recognized in release notes
- Credited in documentation

Thank you for contributing to making Coral Agents better!
