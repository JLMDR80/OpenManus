# OpenManus Workflow Tools

This directory contains workflow automation tools and scripts to ease development.

## Tools Overview

### 1. Task Runner (`tasks.py`)
A comprehensive task runner for common development operations:
- Run tests with coverage
- Format and lint code
- Setup development environment
- Run the application in different modes
- Clean build artifacts

**Usage:**
```bash
python workflow/tasks.py --help
python workflow/tasks.py test
python workflow/tasks.py format
python workflow/tasks.py setup
```

### 2. Scaffolding Generator (`scaffold.py`)
Generate boilerplate code for new agents and tools:
- Create new agent with proper structure
- Create new tool with base implementation
- Generate tests automatically

**Usage:**
```bash
python workflow/scaffold.py agent MyNewAgent
python workflow/scaffold.py tool my_new_tool
```

### 3. Environment Setup (`setup_env.py`)
Quick environment setup and validation:
- Install dependencies
- Setup pre-commit hooks
- Validate configuration
- Check system requirements

**Usage:**
```bash
python workflow/setup_env.py
```

### 4. Test Helpers (`test_helpers.py`)
Utilities for testing agents and tools:
- Mock LLM responses
- Test fixtures for agents
- Tool testing utilities
- Integration test helpers

## Quick Start

1. **Setup your development environment:**
   ```bash
   python workflow/setup_env.py
   ```

2. **Create a new agent:**
   ```bash
   python workflow/scaffold.py agent MyAgent
   ```

3. **Run tests:**
   ```bash
   python workflow/tasks.py test
   ```

4. **Format code before committing:**
   ```bash
   python workflow/tasks.py format
   ```

## Directory Structure

```
workflow/
├── README.md           # This file
├── tasks.py            # Task runner
├── scaffold.py         # Code generator
├── setup_env.py        # Environment setup
├── test_helpers.py     # Testing utilities
└── templates/          # Code templates
    ├── agent.py.tmpl
    ├── tool.py.tmpl
    └── test.py.tmpl
```

## Contributing

When adding new workflow tools:
1. Keep scripts standalone and self-documenting
2. Add CLI help text for all commands
3. Update this README with new tools
4. Test scripts work in fresh environments
