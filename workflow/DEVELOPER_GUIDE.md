# OpenManus Developer Guide

Welcome to the OpenManus developer guide! This document will help you get started with developing for OpenManus using our workflow tools.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Development Workflow](#development-workflow)
3. [Creating New Agents](#creating-new-agents)
4. [Creating New Tools](#creating-new-tools)
5. [Testing](#testing)
6. [Code Quality](#code-quality)
7. [Common Tasks](#common-tasks)
8. [Troubleshooting](#troubleshooting)

## Getting Started

### Initial Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/OpenManus.git
   cd OpenManus
   ```

2. **Run the environment setup:**
   ```bash
   python workflow/setup_env.py
   ```

   This script will:
   - Check Python version (requires 3.12+)
   - Install all dependencies
   - Setup pre-commit hooks
   - Create necessary directories
   - Configure the project

3. **Configure your API keys:**
   ```bash
   # Edit the config file
   nano config/config.toml
   ```

   Add your OpenAI API key:
   ```toml
   [llm]
   api_key = "your-api-key-here"
   model = "gpt-4o"
   ```

4. **Verify installation:**
   ```bash
   python workflow/tasks.py check
   ```

### Quick Start

Run the application in different modes:

```bash
# CLI mode (interactive terminal)
python main.py

# Web mode (browser interface)
python app.py

# Flow mode (planning-based execution)
python run_flow.py
```

## Development Workflow

### Typical Development Cycle

1. **Create a feature branch:**
   ```bash
   git checkout -b feature/my-new-feature
   ```

2. **Make changes:**
   - Use scaffold.py to generate boilerplate
   - Implement your changes
   - Write tests

3. **Format and lint:**
   ```bash
   python workflow/tasks.py format
   python workflow/tasks.py lint
   ```

4. **Run tests:**
   ```bash
   python workflow/tasks.py test --coverage
   ```

5. **Commit and push:**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   git push origin feature/my-new-feature
   ```

### Using the Task Runner

The task runner (`workflow/tasks.py`) provides common development commands:

```bash
# Setup development environment
python workflow/tasks.py setup

# Run tests
python workflow/tasks.py test
python workflow/tasks.py test --coverage
python workflow/tasks.py test -v
python workflow/tasks.py test -m "unit"

# Format code
python workflow/tasks.py format

# Lint code
python workflow/tasks.py lint

# Clean build artifacts
python workflow/tasks.py clean

# Run the application
python workflow/tasks.py run cli
python workflow/tasks.py run web
python workflow/tasks.py run flow

# Health check
python workflow/tasks.py check

# Help
python workflow/tasks.py --help
```

## Creating New Agents

### Using the Scaffolding Generator

The easiest way to create a new agent:

```bash
# Create a new agent
python workflow/scaffold.py agent MyNewAgent

# Or with a description
python workflow/scaffold.py agent DataAnalysisAgent --description "Agent for analyzing data"
```

This creates:
- `app/agent/my_new_agent.py` - Agent implementation
- `app/prompt/my_new_agent.py` - Agent prompts
- `tests/agent/test_my_new_agent.py` - Agent tests

### Manual Agent Creation

If you prefer to create agents manually, follow this structure:

```python
# app/agent/my_agent.py
from typing import List, Optional
from app.agent.toolcall import ToolCallAgent
from app.schema import Memory, Message
from app.tool.base import BaseTool


class MyAgent(ToolCallAgent):
    """My custom agent."""

    def __init__(
        self,
        tools: List[BaseTool],
        system_prompt: str,
        model: str = "gpt-4o",
        temperature: float = 0.7,
    ):
        super().__init__(
            tools=tools,
            system_prompt=system_prompt,
            model=model,
            temperature=temperature,
        )

    async def execute(
        self,
        task: str,
        memory: Optional[Memory] = None,
        max_iterations: int = 10,
    ) -> Memory:
        """Execute the agent task."""
        if memory is None:
            memory = Memory()

        memory.add_message(Message(role="user", content=task))

        for iteration in range(max_iterations):
            response = await self.step(memory)
            memory.add_message(response)

            if self._is_complete(response):
                break

        return memory

    def _is_complete(self, message: Message) -> bool:
        """Check if task is complete."""
        # Implement your completion logic
        return False
```

### Agent Best Practices

1. **Inherit from appropriate base class:**
   - `ToolCallAgent` for agents that use tools
   - `ReActAgent` for reasoning + acting pattern
   - `BaseAgent` for fully custom agents

2. **Define clear prompts:**
   - System prompt: Define agent's role and capabilities
   - Next step prompt: Guide iterative decision-making

3. **Implement proper termination:**
   - Check for completion conditions
   - Respect max_iterations limit
   - Handle errors gracefully

4. **Write comprehensive tests:**
   - Test initialization
   - Test execution with mocks
   - Test edge cases and errors

## Creating New Tools

### Using the Scaffolding Generator

```bash
# Create a new tool
python workflow/scaffold.py tool my_tool

# Or with a description
python workflow/scaffold.py tool WebScraper --description "Tool for web scraping"
```

This creates:
- `app/tool/my_tool.py` - Tool implementation
- `tests/tool/test_my_tool.py` - Tool tests

### Manual Tool Creation

```python
# app/tool/my_tool.py
from typing import Any, Dict
from pydantic import BaseModel, Field
from app.tool.base import BaseTool, CLIResult, ToolFailure


class MyToolInput(BaseModel):
    """Input schema for MyTool."""
    param1: str = Field(..., description="First parameter")
    param2: int = Field(default=0, description="Second parameter")


class MyTool(BaseTool):
    """My custom tool."""

    name: str = "my_tool"
    description: str = "Description of what my tool does"
    parameters: Dict[str, Any] = MyToolInput.model_json_schema()

    async def execute(self, **kwargs) -> CLIResult:
        """Execute the tool."""
        try:
            # Validate input
            inputs = MyToolInput(**kwargs)

            # Perform action
            result = self._do_something(inputs)

            return CLIResult(output=result)

        except Exception as e:
            self.logger.error(f"Error in {self.name}: {e}")
            return ToolFailure(
                error=str(e),
                message=f"Failed to execute {self.name}",
            )

    def _do_something(self, inputs: MyToolInput) -> str:
        """Implement your tool logic."""
        return f"Processed {inputs.param1} with {inputs.param2}"
```

### Tool Best Practices

1. **Use Pydantic for input validation:**
   - Define input schema with BaseModel
   - Use Field for parameter descriptions
   - Validate inputs in execute method

2. **Return appropriate result types:**
   - `CLIResult` for successful execution
   - `ToolFailure` for handled errors
   - Let exceptions propagate for unexpected errors

3. **Add comprehensive logging:**
   - Log execution start/end
   - Log important intermediate steps
   - Log errors with context

4. **Write thorough tests:**
   - Test valid inputs
   - Test invalid inputs (validation)
   - Test error conditions
   - Test edge cases

## Testing

### Running Tests

```bash
# Run all tests
python workflow/tasks.py test

# Run with coverage
python workflow/tasks.py test --coverage

# Run specific test file
pytest tests/agent/test_my_agent.py

# Run with markers
pytest -m "unit"
pytest -m "integration"

# Verbose output
pytest -v
```

### Writing Tests

Use the test helpers for easier testing:

```python
# tests/agent/test_my_agent.py
import pytest
from workflow.test_helpers import (
    MockTool,
    MemoryBuilder,
    AgentTestHelper,
)
from app.agent.my_agent import MyAgent


@pytest.fixture
def agent():
    """Create agent for testing."""
    mock_tool = MockTool(name="test_tool", result="Success")
    return MyAgent(tools=[mock_tool], system_prompt="Test")


@pytest.mark.asyncio
async def test_agent_execute(agent):
    """Test agent execution."""
    memory = MemoryBuilder().add_user_message("Test task").build()

    result = await agent.execute("Test task", memory=memory)

    assert isinstance(result, Memory)
    assert len(result.messages) > 0


@pytest.mark.asyncio
async def test_agent_uses_tool(agent):
    """Test agent uses tools."""
    tool = agent.tools[0]

    memory = await agent.execute("Use the tool")

    AgentTestHelper.assert_tool_called(tool, times=1)
```

### Test Organization

```
tests/
├── __init__.py
├── conftest.py              # Shared fixtures
├── agent/
│   ├── __init__.py
│   ├── test_manus.py
│   └── test_my_agent.py
├── tool/
│   ├── __init__.py
│   ├── test_bash.py
│   └── test_my_tool.py
└── integration/
    ├── __init__.py
    └── test_end_to_end.py
```

## Code Quality

### Pre-commit Hooks

Pre-commit hooks run automatically before each commit:

- **Black:** Code formatting
- **isort:** Import sorting
- **autoflake:** Remove unused imports
- **Trailing whitespace:** Remove trailing whitespace
- **YAML validation:** Validate YAML files

```bash
# Run manually on all files
pre-commit run --all-files

# Or use the task runner
python workflow/tasks.py lint
```

### Code Formatting

```bash
# Format all code
python workflow/tasks.py format

# Or manually
black .
isort .
autoflake --remove-all-unused-imports --recursive --in-place .
```

### Code Style Guidelines

1. **Follow PEP 8:**
   - Use 4 spaces for indentation
   - Max line length: 88 characters (Black default)
   - Use descriptive variable names

2. **Type hints:**
   - Add type hints to all functions
   - Use Optional for nullable values
   - Import from typing module

3. **Docstrings:**
   - Use Google-style docstrings
   - Document all public methods
   - Include Args, Returns, Raises sections

Example:
```python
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
        Dictionary mapping items to their counts

    Raises:
        ValueError: If data is empty
    """
    if not data:
        raise ValueError("Data cannot be empty")

    # Implementation
    return {}
```

## Common Tasks

### Adding a New Dependency

1. Add to `requirements.txt`:
   ```
   new-package>=1.0.0
   ```

2. Install:
   ```bash
   pip install -r requirements.txt
   ```

3. Update setup.py if it's a core dependency

### Running in Different Modes

```bash
# CLI mode - Interactive terminal
python main.py

# Web mode - Browser interface (http://localhost:5172)
python app.py

# Flow mode - Planning-based execution
python run_flow.py
```

### Debugging

1. **Enable debug logging:**
   ```python
   # In your code
   from app.logger import setup_logger
   logger = setup_logger("my_module", level="DEBUG")
   ```

2. **Check log files:**
   ```bash
   tail -f logs/app_*.log
   ```

3. **Use breakpoints:**
   ```python
   import pdb; pdb.set_trace()
   ```

### Building for Distribution

```bash
# Clean previous builds
python workflow/tasks.py clean

# Build package
python setup.py sdist bdist_wheel

# Check the build
twine check dist/*
```

## Troubleshooting

### Common Issues

**Issue: Import errors**
```bash
# Solution: Reinstall dependencies
pip install -r requirements.txt
```

**Issue: Pre-commit hooks fail**
```bash
# Solution: Format code and retry
python workflow/tasks.py format
```

**Issue: Tests fail with async errors**
```bash
# Solution: Ensure pytest-asyncio is installed
pip install pytest-asyncio
```

**Issue: Playwright browsers not installed**
```bash
# Solution: Install browsers
playwright install chromium
```

**Issue: Config file not found**
```bash
# Solution: Copy example config
cp config/config.example.toml config/config.toml
# Then edit with your API keys
```

### Getting Help

1. **Check documentation:**
   - README.md - Project overview
   - This guide - Development workflow
   - Code docstrings - API reference

2. **Run health check:**
   ```bash
   python workflow/tasks.py check
   ```

3. **Check logs:**
   ```bash
   ls -la logs/
   tail -f logs/app_*.log
   ```

4. **Ask for help:**
   - Open an issue on GitHub
   - Check existing issues for similar problems

## Contributing

When contributing to OpenManus:

1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Ensure all tests pass
5. Format your code
6. Submit a pull request

See CODE_OF_CONDUCT.md for community guidelines.

## Resources

- **GitHub Repository:** https://github.com/yourusername/OpenManus
- **Documentation:** README.md
- **Issue Tracker:** GitHub Issues
- **Pre-commit:** https://pre-commit.com/

---

Happy coding! 🚀
