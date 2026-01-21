#!/usr/bin/env python3
"""
OpenManus Scaffolding Generator

Generate boilerplate code for new agents and tools.
"""

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


class Colors:
    """ANSI color codes for terminal output."""

    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BLUE = "\033[94m"
    RESET = "\033[0m"
    BOLD = "\033[1m"


def get_project_root() -> Path:
    """Get the project root directory."""
    return Path(__file__).parent.parent


def to_snake_case(name: str) -> str:
    """Convert CamelCase to snake_case."""
    name = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub("([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def to_pascal_case(name: str) -> str:
    """Convert snake_case to PascalCase."""
    return "".join(word.capitalize() for word in name.split("_"))


def create_agent(name: str, description: Optional[str] = None) -> None:
    """Create a new agent with boilerplate code."""
    project_root = get_project_root()
    agent_dir = project_root / "app" / "agent"

    # Convert name to proper formats
    class_name = to_pascal_case(name) if "_" in name else name
    file_name = to_snake_case(name)
    agent_file = agent_dir / f"{file_name}.py"

    if agent_file.exists():
        print(f"{Colors.RED}✗{Colors.RESET} Agent file already exists: {agent_file}")
        sys.exit(1)

    desc = description or f"A custom agent for {class_name}"

    # Generate agent code
    agent_code = f'''"""
{class_name} - {desc}

Created: {datetime.now().strftime('%Y-%m-%d')}
"""

from typing import List, Optional

from app.agent.toolcall import ToolCallAgent
from app.schema import Memory, Message
from app.tool.base import BaseTool


class {class_name}(ToolCallAgent):
    """
    {class_name} implementation.

    {desc}
    """

    def __init__(
        self,
        tools: List[BaseTool],
        system_prompt: str,
        model: str = "gpt-4o",
        temperature: float = 0.7,
    ):
        """
        Initialize {class_name}.

        Args:
            tools: List of tools available to the agent
            system_prompt: System prompt defining agent behavior
            model: LLM model to use
            temperature: Sampling temperature
        """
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
        """
        Execute the agent task.

        Args:
            task: The task to execute
            memory: Optional conversation memory
            max_iterations: Maximum number of iterations

        Returns:
            Updated memory after execution
        """
        if memory is None:
            memory = Memory()

        # Add task as user message
        memory.add_message(Message(role="user", content=task))

        # Main execution loop
        for iteration in range(max_iterations):
            self.logger.info(f"Iteration {{iteration + 1}}/{{max_iterations}}")

            # Get next action from LLM
            response = await self.step(memory)

            # Add response to memory
            memory.add_message(response)

            # Check if task is complete
            if self._is_task_complete(response):
                self.logger.info("Task completed successfully")
                break

            # Process tool calls if any
            if response.tool_calls:
                await self._process_tool_calls(response, memory)

        return memory

    def _is_task_complete(self, message: Message) -> bool:
        """
        Check if the task is complete based on the message.

        Args:
            message: The message to check

        Returns:
            True if task is complete, False otherwise
        """
        # TODO: Implement completion logic
        # Example: check for specific tool calls or message content
        return False

    async def _process_tool_calls(self, message: Message, memory: Memory) -> None:
        """
        Process tool calls in the message.

        Args:
            message: Message containing tool calls
            memory: Current memory to update
        """
        # TODO: Implement tool call processing
        # Example: execute tools and add results to memory
        pass
'''

    # Write agent file
    agent_file.write_text(agent_code)
    print(f"{Colors.GREEN}✓{Colors.RESET} Created agent: {agent_file.relative_to(project_root)}")

    # Create corresponding prompt file
    prompt_dir = project_root / "app" / "prompt"
    prompt_file = prompt_dir / f"{file_name}.py"

    if not prompt_file.exists():
        prompt_code = f'''"""
Prompt templates for {class_name}

Created: {datetime.now().strftime('%Y-%m-%d')}
"""

SYSTEM_PROMPT = """
You are {class_name}, an AI agent designed to {desc.lower()}.

Your capabilities:
- Analyze tasks and break them down into steps
- Use available tools effectively
- Provide clear and concise responses

Guidelines:
- Always think through problems step by step
- Use tools when necessary to gather information or perform actions
- Be transparent about your reasoning process
- Ask for clarification when needed
"""

NEXT_STEP_PROMPT = """
Based on the conversation so far, what should be your next action?

Consider:
1. Have you gathered enough information?
2. What tools do you need to use?
3. Are you ready to provide a final answer?

Provide your next step.
"""
'''

        prompt_file.write_text(prompt_code)
        print(f"{Colors.GREEN}✓{Colors.RESET} Created prompt: {prompt_file.relative_to(project_root)}")

    # Create test file
    tests_dir = project_root / "tests" / "agent"
    tests_dir.mkdir(parents=True, exist_ok=True)
    (tests_dir / "__init__.py").touch(exist_ok=True)

    test_file = tests_dir / f"test_{file_name}.py"

    if not test_file.exists():
        test_code = f'''"""
Tests for {class_name}

Created: {datetime.now().strftime('%Y-%m-%d')}
"""

import pytest
from unittest.mock import Mock, AsyncMock

from app.agent.{file_name} import {class_name}
from app.schema import Memory, Message
from app.tool.base import BaseTool


@pytest.fixture
def mock_tool():
    """Create a mock tool for testing."""
    tool = Mock(spec=BaseTool)
    tool.name = "mock_tool"
    tool.description = "A mock tool for testing"
    tool.execute = AsyncMock(return_value="Mock result")
    return tool


@pytest.fixture
def agent(mock_tool):
    """Create an agent instance for testing."""
    return {class_name}(
        tools=[mock_tool],
        system_prompt="Test prompt",
        model="gpt-4o",
    )


@pytest.mark.asyncio
async def test_agent_initialization(agent):
    """Test agent initialization."""
    assert agent is not None
    assert len(agent.tools) == 1
    assert agent.model == "gpt-4o"


@pytest.mark.asyncio
async def test_agent_execute(agent):
    """Test agent execution."""
    # TODO: Implement test with proper mocking
    memory = Memory()
    result = await agent.execute("Test task", memory=memory, max_iterations=1)
    assert isinstance(result, Memory)


# Add more tests as needed
'''

        test_file.write_text(test_code)
        print(f"{Colors.GREEN}✓{Colors.RESET} Created test: {test_file.relative_to(project_root)}")

    print(f"\n{Colors.BOLD}Next steps:{Colors.RESET}")
    print(f"1. Implement the agent logic in {Colors.BLUE}{agent_file.name}{Colors.RESET}")
    print(f"2. Update prompts in {Colors.BLUE}app/prompt/{file_name}.py{Colors.RESET}")
    print(f"3. Write tests in {Colors.BLUE}tests/agent/test_{file_name}.py{Colors.RESET}")
    print(f"4. Register agent in your application code")


def create_tool(name: str, description: Optional[str] = None) -> None:
    """Create a new tool with boilerplate code."""
    project_root = get_project_root()
    tool_dir = project_root / "app" / "tool"

    # Convert name to proper formats
    class_name = to_pascal_case(name)
    file_name = to_snake_case(name)
    tool_file = tool_dir / f"{file_name}.py"

    if tool_file.exists():
        print(f"{Colors.RED}✗{Colors.RESET} Tool file already exists: {tool_file}")
        sys.exit(1)

    desc = description or f"A custom tool for {name}"

    # Generate tool code
    tool_code = f'''"""
{class_name} - {desc}

Created: {datetime.now().strftime('%Y-%m-%d')}
"""

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

from app.tool.base import BaseTool, CLIResult, ToolFailure


class {class_name}Input(BaseModel):
    """Input schema for {class_name}."""

    # Define your input parameters here
    param1: str = Field(..., description="Description of parameter 1")
    param2: Optional[int] = Field(None, description="Description of parameter 2")


class {class_name}(BaseTool):
    """
    {class_name} implementation.

    {desc}
    """

    name: str = "{file_name}"
    description: str = "{desc}"
    parameters: Dict[str, Any] = {class_name}Input.model_json_schema()

    async def execute(self, **kwargs) -> CLIResult:
        """
        Execute the tool.

        Args:
            **kwargs: Tool parameters matching {class_name}Input schema

        Returns:
            CLIResult with execution output or ToolFailure on error
        """
        try:
            # Validate input
            inputs = {class_name}Input(**kwargs)

            self.logger.info(f"Executing {{self.name}} with params: {{inputs}}")

            # TODO: Implement tool logic here
            result = await self._perform_action(inputs)

            return CLIResult(output=result)

        except Exception as e:
            self.logger.error(f"Error executing {{self.name}}: {{e}}")
            return ToolFailure(
                error=str(e),
                message=f"Failed to execute {{self.name}}: {{str(e)}}",
            )

    async def _perform_action(self, inputs: {class_name}Input) -> str:
        """
        Perform the main tool action.

        Args:
            inputs: Validated input parameters

        Returns:
            String result of the action
        """
        # TODO: Implement your tool logic here
        return f"Executed with param1={{inputs.param1}}, param2={{inputs.param2}}"
'''

    # Write tool file
    tool_file.write_text(tool_code)
    print(f"{Colors.GREEN}✓{Colors.RESET} Created tool: {tool_file.relative_to(project_root)}")

    # Create test file
    tests_dir = project_root / "tests" / "tool"
    tests_dir.mkdir(parents=True, exist_ok=True)
    (tests_dir / "__init__.py").touch(exist_ok=True)

    test_file = tests_dir / f"test_{file_name}.py"

    if not test_file.exists():
        test_code = f'''"""
Tests for {class_name}

Created: {datetime.now().strftime('%Y-%m-%d')}
"""

import pytest

from app.tool.{file_name} import {class_name}, {class_name}Input
from app.tool.base import CLIResult, ToolFailure


@pytest.fixture
def tool():
    """Create a tool instance for testing."""
    return {class_name}()


@pytest.mark.asyncio
async def test_tool_initialization(tool):
    """Test tool initialization."""
    assert tool.name == "{file_name}"
    assert tool.description is not None
    assert tool.parameters is not None


@pytest.mark.asyncio
async def test_tool_execute_success(tool):
    """Test successful tool execution."""
    result = await tool.execute(param1="test_value")
    assert isinstance(result, CLIResult)
    assert result.output is not None


@pytest.mark.asyncio
async def test_tool_execute_with_all_params(tool):
    """Test tool execution with all parameters."""
    result = await tool.execute(param1="test_value", param2=42)
    assert isinstance(result, CLIResult)


@pytest.mark.asyncio
async def test_tool_input_validation():
    """Test input validation."""
    # Valid input
    inputs = {class_name}Input(param1="test")
    assert inputs.param1 == "test"

    # Invalid input should raise validation error
    with pytest.raises(Exception):
        {class_name}Input()  # Missing required param1


# Add more tests as needed
'''

        test_file.write_text(test_code)
        print(f"{Colors.GREEN}✓{Colors.RESET} Created test: {test_file.relative_to(project_root)}")

    print(f"\n{Colors.BOLD}Next steps:{Colors.RESET}")
    print(f"1. Implement the tool logic in {Colors.BLUE}{tool_file.name}{Colors.RESET}")
    print(f"2. Update parameters in {Colors.BLUE}{class_name}Input{Colors.RESET}")
    print(f"3. Write tests in {Colors.BLUE}tests/tool/test_{file_name}.py{Colors.RESET}")
    print(f"4. Register tool in ToolCollection if needed")


def main():
    """Main entry point for scaffolding generator."""
    parser = argparse.ArgumentParser(
        description="OpenManus Scaffolding Generator - Generate agent and tool boilerplate",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create a new agent
  python workflow/scaffold.py agent DataAnalysisAgent
  python workflow/scaffold.py agent data_analysis --description "Agent for data analysis tasks"

  # Create a new tool
  python workflow/scaffold.py tool web_scraper
  python workflow/scaffold.py tool WebScraperTool --description "Tool for web scraping"
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="What to scaffold")

    # Agent command
    agent_parser = subparsers.add_parser("agent", help="Create a new agent")
    agent_parser.add_argument("name", help="Agent name (PascalCase or snake_case)")
    agent_parser.add_argument("-d", "--description", help="Agent description")
    agent_parser.set_defaults(func=lambda args: create_agent(args.name, args.description))

    # Tool command
    tool_parser = subparsers.add_parser("tool", help="Create a new tool")
    tool_parser.add_argument("name", help="Tool name (PascalCase or snake_case)")
    tool_parser.add_argument("-d", "--description", help="Tool description")
    tool_parser.set_defaults(func=lambda args: create_tool(args.name, args.description))

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Execute the command
    args.func(args)


if __name__ == "__main__":
    main()
