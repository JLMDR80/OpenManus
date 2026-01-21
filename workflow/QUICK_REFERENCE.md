# OpenManus Quick Reference

A cheat sheet for common development tasks.

## Installation & Setup

```bash
# Quick setup
python workflow/setup_env.py

# Or step by step
pip install -r requirements.txt
pre-commit install
cp config/config.example.toml config/config.toml
```

## Running the Application

```bash
python main.py              # CLI mode
python app.py               # Web mode (http://localhost:5172)
python run_flow.py          # Flow mode

# Or with make
make run-cli
make run-web
make run-flow
```

## Development Commands

### Task Runner

```bash
python workflow/tasks.py <command>

Commands:
  setup       Setup development environment
  test        Run tests
  format      Format code
  lint        Run linters
  clean       Clean build artifacts
  run         Run the application
  check       Run health checks
```

### Make Shortcuts

```bash
make help       # Show all commands
make setup      # Setup environment
make test       # Run tests
make test-cov   # Run tests with coverage
make format     # Format code
make lint       # Run linters
make clean      # Clean artifacts
make dev        # Format + lint + test
make pre-pr     # All checks before PR
```

## Creating Code

### New Agent

```bash
# Using scaffold
python workflow/scaffold.py agent MyAgent

# With description
python workflow/scaffold.py agent MyAgent --description "My agent description"

# Using make
make agent NAME=MyAgent
```

Creates:
- `app/agent/my_agent.py`
- `app/prompt/my_agent.py`
- `tests/agent/test_my_agent.py`

### New Tool

```bash
# Using scaffold
python workflow/scaffold.py tool my_tool

# With description
python workflow/scaffold.py tool my_tool --description "My tool description"

# Using make
make tool NAME=my_tool
```

Creates:
- `app/tool/my_tool.py`
- `tests/tool/test_my_tool.py`

## Testing

```bash
# All tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# Specific file
pytest tests/agent/test_my_agent.py

# Specific test
pytest tests/agent/test_my_agent.py::test_function

# With markers
pytest -m unit          # Unit tests only
pytest -m integration   # Integration tests only
pytest -m "not slow"    # Skip slow tests

# Verbose
pytest -v

# Using task runner
python workflow/tasks.py test
python workflow/tasks.py test --coverage
python workflow/tasks.py test -v
```

## Code Quality

```bash
# Format code
black .
isort .
autoflake --remove-all-unused-imports --recursive --in-place .

# Or all at once
python workflow/tasks.py format
make format

# Run linters
pre-commit run --all-files
python workflow/tasks.py lint
make lint

# Before commit
make commit     # Format + lint
make dev        # Format + lint + test
make pre-pr     # All checks
```

## Git Workflow

```bash
# Create feature branch
git checkout -b feature/my-feature

# Make changes, then
make format
make test

# Commit
git add .
git commit -m "feat: add my feature"

# Push
git push origin feature/my-feature

# Create PR on GitHub
```

## Configuration

```bash
# Config file location
config/config.toml

# Example config
[llm]
api_key = "your-api-key"
model = "gpt-4o"
temperature = 0.7

[llm.vision]
model = "gpt-4o"
```

## Project Structure

```
OpenManus/
├── app/                    # Main application
│   ├── agent/             # Agent implementations
│   ├── tool/              # Tool implementations
│   ├── prompt/            # Prompt templates
│   ├── flow/              # Flow implementations
│   └── llm.py             # LLM client
├── workflow/              # Development tools
│   ├── tasks.py           # Task runner
│   ├── scaffold.py        # Code generator
│   ├── setup_env.py       # Environment setup
│   └── test_helpers.py    # Testing utilities
├── tests/                 # Test suite
│   ├── agent/
│   ├── tool/
│   └── conftest.py        # Shared fixtures
├── config/                # Configuration
│   └── config.toml
└── logs/                  # Log files
```

## Common Issues

```bash
# Pre-commit hooks fail
make format

# Import errors
pip install -r requirements.txt

# Config not found
cp config/config.example.toml config/config.toml

# Playwright browsers missing
playwright install chromium

# Tests fail
pytest -v  # Run with verbose to see details
```

## Test Helpers

```python
from workflow.test_helpers import (
    MockTool,
    MockLLMClient,
    MemoryBuilder,
    AgentTestHelper,
    ToolTestHelper,
)

# Mock tool
tool = MockTool(result="Success")

# Memory builder
memory = MemoryBuilder() \
    .add_user_message("Task") \
    .add_assistant_message("Response") \
    .build()

# Assert tool called
AgentTestHelper.assert_tool_called(tool, times=1)

# Test tool execution
result = await ToolTestHelper.execute_and_assert_success(
    tool,
    param="value"
)
```

## Useful Fixtures

```python
# In tests/conftest.py
def test_something(mock_tool, memory_builder, empty_memory):
    # Use fixtures
    pass

# Available fixtures:
# - mock_llm
# - mock_tool
# - failing_mock_tool
# - memory_builder
# - empty_memory
# - memory_with_user_message
# - agent_test_helper
# - tool_test_helper
```

## Environment Variables

```bash
# Set in shell or .env
export OPENAI_API_KEY="your-key"
export AZURE_OPENAI_KEY="your-key"
export AZURE_OPENAI_ENDPOINT="https://..."
```

## Debugging

```bash
# View logs
tail -f logs/app_*.log

# Python debugger
import pdb; pdb.set_trace()

# Verbose logging
# In code:
from app.logger import setup_logger
logger = setup_logger("my_module", level="DEBUG")
```

## Documentation

- `README.md` - Project overview
- `workflow/README.md` - Workflow tools
- `workflow/DEVELOPER_GUIDE.md` - Full developer guide
- `CONTRIBUTING.md` - Contribution guidelines
- `workflow/QUICK_REFERENCE.md` - This file

## Links

- GitHub: https://github.com/yourusername/OpenManus
- Issues: https://github.com/yourusername/OpenManus/issues
- Pre-commit: https://pre-commit.com/
- Pytest: https://pytest.org/
- Black: https://black.readthedocs.io/

---

**Pro Tips:**

1. Use `make help` to see all available commands
2. Run `make dev` before committing
3. Use scaffolding tools to save time
4. Check logs/ directory for debugging
5. Run `python workflow/tasks.py check` to verify setup
