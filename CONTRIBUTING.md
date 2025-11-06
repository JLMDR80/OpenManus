# Contributing to OpenManus

Thank you for your interest in contributing to OpenManus! This document provides guidelines and workflows for contributing.

## Quick Start

1. **Fork and clone the repository:**
   ```bash
   git fork https://github.com/yourusername/OpenManus.git
   cd OpenManus
   ```

2. **Setup your development environment:**
   ```bash
   # Automated setup
   python workflow/setup_env.py

   # Or use make
   make setup
   ```

3. **Create a feature branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

4. **Make your changes and test:**
   ```bash
   # Format code
   make format

   # Run tests
   make test

   # Or all checks
   make dev
   ```

5. **Submit a pull request:**
   - Push your changes
   - Open a PR with a clear description
   - Wait for review

## Development Workflow

### Using Workflow Tools

We provide several tools to ease development:

#### Task Runner (`workflow/tasks.py`)

Common development tasks:

```bash
# Setup
python workflow/tasks.py setup

# Testing
python workflow/tasks.py test
python workflow/tasks.py test --coverage

# Code quality
python workflow/tasks.py format
python workflow/tasks.py lint

# Cleanup
python workflow/tasks.py clean

# Health check
python workflow/tasks.py check
```

#### Scaffolding Generator (`workflow/scaffold.py`)

Generate boilerplate code:

```bash
# Create new agent
python workflow/scaffold.py agent MyAgent
python workflow/scaffold.py agent DataAnalysisAgent --description "Agent for data analysis"

# Create new tool
python workflow/scaffold.py tool my_tool
python workflow/scaffold.py tool WebScraper --description "Tool for scraping websites"
```

#### Using Make (Optional)

If you prefer `make`:

```bash
make help          # Show all available commands
make setup         # Setup environment
make test          # Run tests
make format        # Format code
make lint          # Run linters
make dev           # Format + lint + test
make pre-pr        # All checks before PR
```

### Code Quality Standards

We maintain high code quality standards:

1. **Formatting:**
   - Black for code formatting
   - isort for import sorting
   - autoflake for removing unused imports

2. **Testing:**
   - pytest for testing
   - Aim for >80% coverage
   - Write tests for all new features

3. **Documentation:**
   - Docstrings for all public methods
   - Update README when needed
   - Add examples for new features

## Contribution Guidelines

### Before You Start

1. **Check existing issues:**
   - Search for existing issues or PRs
   - Comment on the issue you want to work on
   - Ask questions if anything is unclear

2. **Discuss major changes:**
   - Open an issue first for major features
   - Get feedback before implementing
   - Ensure alignment with project goals

### Making Changes

1. **Write good commit messages:**
   ```
   feat: add new agent for data analysis
   fix: resolve tool execution error
   docs: update README with new examples
   test: add tests for browser tool
   refactor: simplify agent initialization
   ```

2. **Keep PRs focused:**
   - One feature/fix per PR
   - Keep changes small and reviewable
   - Split large changes into multiple PRs

3. **Add tests:**
   - Write tests for new features
   - Ensure existing tests pass
   - Aim for good coverage

4. **Update documentation:**
   - Update README if needed
   - Add docstrings to new code
   - Include examples for new features

### Creating Agents

When creating a new agent:

1. **Use the scaffolding tool:**
   ```bash
   python workflow/scaffold.py agent MyAgent
   ```

2. **Implement the agent:**
   - Inherit from appropriate base class
   - Define clear system prompts
   - Implement execution logic
   - Handle errors gracefully

3. **Write tests:**
   - Test initialization
   - Test execution with mocks
   - Test error handling
   - Test edge cases

4. **Add documentation:**
   - Describe what the agent does
   - Provide usage examples
   - Document configuration options

### Creating Tools

When creating a new tool:

1. **Use the scaffolding tool:**
   ```bash
   python workflow/scaffold.py tool my_tool
   ```

2. **Implement the tool:**
   - Define input schema with Pydantic
   - Implement execute method
   - Return appropriate results
   - Handle errors properly

3. **Write tests:**
   - Test valid inputs
   - Test invalid inputs
   - Test error conditions
   - Test edge cases

4. **Document parameters:**
   - Clear parameter descriptions
   - Include examples
   - Document return values

### Testing

We use pytest for testing:

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Run specific test file
pytest tests/agent/test_my_agent.py

# Run with markers
pytest -m unit
pytest -m integration
```

**Test Structure:**
```
tests/
├── conftest.py           # Shared fixtures
├── agent/
│   └── test_my_agent.py
├── tool/
│   └── test_my_tool.py
└── integration/
    └── test_end_to_end.py
```

**Using Test Helpers:**
```python
from workflow.test_helpers import MockTool, MemoryBuilder

def test_my_feature():
    tool = MockTool(result="Success")
    memory = MemoryBuilder().add_user_message("Task").build()
    # Test your code
```

### Code Review Process

1. **Submit your PR:**
   - Clear title and description
   - Link related issues
   - Add screenshots if applicable

2. **Respond to feedback:**
   - Address reviewer comments
   - Make requested changes
   - Ask questions if unclear

3. **Keep PR updated:**
   - Rebase on main if needed
   - Resolve conflicts
   - Keep CI passing

## Style Guide

### Python Code Style

We follow PEP 8 with Black formatting:

```python
# Good
async def process_data(
    data: List[str],
    options: Optional[Dict[str, Any]] = None,
) -> Dict[str, int]:
    """
    Process a list of data items.

    Args:
        data: List of data items to process
        options: Optional processing options

    Returns:
        Dictionary mapping items to counts
    """
    if not data:
        raise ValueError("Data cannot be empty")

    return {}
```

### Docstring Format

Use Google-style docstrings:

```python
def function(arg1: str, arg2: int) -> bool:
    """
    Short description.

    Longer description if needed.

    Args:
        arg1: Description of arg1
        arg2: Description of arg2

    Returns:
        Description of return value

    Raises:
        ValueError: When arg1 is empty
    """
    pass
```

### Type Hints

Use type hints for all functions:

```python
from typing import List, Optional, Dict, Any

def process(
    items: List[str],
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, int]:
    """Process items with optional config."""
    pass
```

## Common Tasks

### Adding Dependencies

1. Add to `requirements.txt`:
   ```
   new-package>=1.0.0
   ```

2. Install and test:
   ```bash
   pip install -r requirements.txt
   make test
   ```

3. Update documentation if needed

### Running Pre-commit Hooks

```bash
# Install hooks
pre-commit install

# Run on all files
pre-commit run --all-files

# Or use task runner
python workflow/tasks.py lint
```

### Building Documentation

```bash
# Check existing docs
cat README.md
cat workflow/DEVELOPER_GUIDE.md

# Update as needed
```

## Getting Help

- **Documentation:** See `workflow/DEVELOPER_GUIDE.md`
- **Issues:** Open an issue on GitHub
- **Questions:** Comment on existing issues
- **Chat:** (Add your community chat link if available)

## Code of Conduct

Please read and follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.

## Recognition

Contributors are recognized in:
- GitHub contributors list
- Release notes
- Project documentation

Thank you for contributing to OpenManus! 🎉
