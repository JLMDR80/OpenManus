"""
OpenManus Test Helpers

Utilities for testing agents and tools.
"""

from typing import Any, Callable, Dict, List, Optional
from unittest.mock import AsyncMock, Mock

from app.schema import Memory, Message, ToolCall
from app.tool.base import BaseTool, CLIResult, ToolFailure, ToolResult


class MockLLMClient:
    """Mock LLM client for testing."""

    def __init__(self, responses: Optional[List[Dict[str, Any]]] = None):
        """
        Initialize mock LLM client.

        Args:
            responses: List of mock responses to return in sequence
        """
        self.responses = responses or []
        self.call_count = 0
        self.calls: List[Dict[str, Any]] = []

    async def chat_completion(self, messages: List[Dict], **kwargs) -> Dict[str, Any]:
        """Mock chat completion call."""
        self.calls.append({"messages": messages, "kwargs": kwargs})

        if self.call_count < len(self.responses):
            response = self.responses[self.call_count]
            self.call_count += 1
            return response

        # Default response
        return {
            "id": "mock-id",
            "object": "chat.completion",
            "created": 1234567890,
            "model": "gpt-4o",
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": "Mock response",
                    },
                    "finish_reason": "stop",
                }
            ],
        }

    def add_response(self, content: str, tool_calls: Optional[List[Dict]] = None):
        """
        Add a mock response.

        Args:
            content: Response content
            tool_calls: Optional tool calls in the response
        """
        message: Dict[str, Any] = {
            "role": "assistant",
            "content": content,
        }

        if tool_calls:
            message["tool_calls"] = tool_calls

        response = {
            "id": f"mock-id-{len(self.responses)}",
            "object": "chat.completion",
            "created": 1234567890,
            "model": "gpt-4o",
            "choices": [
                {
                    "index": 0,
                    "message": message,
                    "finish_reason": "stop",
                }
            ],
        }

        self.responses.append(response)

    def reset(self):
        """Reset the mock client."""
        self.call_count = 0
        self.calls = []


class MockTool(BaseTool):
    """Mock tool for testing."""

    def __init__(
        self,
        name: str = "mock_tool",
        description: str = "A mock tool",
        result: Any = "Mock result",
        should_fail: bool = False,
    ):
        """
        Initialize mock tool.

        Args:
            name: Tool name
            description: Tool description
            result: Result to return
            should_fail: Whether to fail execution
        """
        self.name = name
        self.description = description
        self.parameters = {
            "type": "object",
            "properties": {
                "input": {"type": "string", "description": "Input parameter"}
            },
        }
        self._result = result
        self._should_fail = should_fail
        self.calls: List[Dict[str, Any]] = []

    async def execute(self, **kwargs) -> ToolResult:
        """Execute the mock tool."""
        self.calls.append(kwargs)

        if self._should_fail:
            return ToolFailure(
                error="Mock error",
                message="Mock tool failed",
            )

        if isinstance(self._result, Exception):
            raise self._result

        return CLIResult(output=str(self._result))

    def reset(self):
        """Reset the mock tool."""
        self.calls = []


class MemoryBuilder:
    """Builder for creating test Memory objects."""

    def __init__(self):
        """Initialize memory builder."""
        self._messages: List[Message] = []

    def add_user_message(self, content: str) -> "MemoryBuilder":
        """
        Add a user message.

        Args:
            content: Message content

        Returns:
            Self for chaining
        """
        self._messages.append(Message(role="user", content=content))
        return self

    def add_assistant_message(
        self,
        content: str,
        tool_calls: Optional[List[ToolCall]] = None,
    ) -> "MemoryBuilder":
        """
        Add an assistant message.

        Args:
            content: Message content
            tool_calls: Optional tool calls

        Returns:
            Self for chaining
        """
        self._messages.append(
            Message(
                role="assistant",
                content=content,
                tool_calls=tool_calls,
            )
        )
        return self

    def add_system_message(self, content: str) -> "MemoryBuilder":
        """
        Add a system message.

        Args:
            content: Message content

        Returns:
            Self for chaining
        """
        self._messages.append(Message(role="system", content=content))
        return self

    def add_tool_message(self, content: str, tool_call_id: str) -> "MemoryBuilder":
        """
        Add a tool message.

        Args:
            content: Message content
            tool_call_id: ID of the tool call

        Returns:
            Self for chaining
        """
        message = Message(role="tool", content=content)
        message.tool_call_id = tool_call_id
        self._messages.append(message)
        return self

    def build(self) -> Memory:
        """
        Build the memory object.

        Returns:
            Memory with added messages
        """
        memory = Memory()
        for message in self._messages:
            memory.add_message(message)
        return memory


class AgentTestHelper:
    """Helper class for testing agents."""

    @staticmethod
    def create_mock_tool(
        name: str = "test_tool",
        result: Any = "Success",
    ) -> MockTool:
        """
        Create a mock tool.

        Args:
            name: Tool name
            result: Result to return

        Returns:
            Mock tool instance
        """
        return MockTool(name=name, result=result)

    @staticmethod
    def create_memory_with_messages(messages: List[Dict[str, str]]) -> Memory:
        """
        Create memory with messages.

        Args:
            messages: List of message dicts with 'role' and 'content'

        Returns:
            Memory object
        """
        memory = Memory()
        for msg in messages:
            memory.add_message(
                Message(
                    role=msg["role"],
                    content=msg["content"],
                )
            )
        return memory

    @staticmethod
    def assert_tool_called(
        tool: MockTool,
        times: int = 1,
        with_args: Optional[Dict[str, Any]] = None,
    ):
        """
        Assert that a tool was called.

        Args:
            tool: The mock tool
            times: Expected number of calls
            with_args: Expected arguments (partial match)
        """
        assert len(tool.calls) == times, f"Expected {times} calls, got {len(tool.calls)}"

        if with_args:
            for call in tool.calls:
                for key, value in with_args.items():
                    assert (
                        key in call
                    ), f"Expected argument '{key}' not found in call {call}"
                    assert (
                        call[key] == value
                    ), f"Expected {key}={value}, got {call[key]}"

    @staticmethod
    def assert_memory_contains(memory: Memory, role: str, content_substring: str):
        """
        Assert that memory contains a message with role and content substring.

        Args:
            memory: Memory to check
            role: Expected message role
            content_substring: Substring expected in message content
        """
        matching_messages = [
            msg
            for msg in memory.messages
            if msg.role == role and content_substring in msg.content
        ]
        assert (
            len(matching_messages) > 0
        ), f"No {role} message containing '{content_substring}' found"


class ToolTestHelper:
    """Helper class for testing tools."""

    @staticmethod
    async def execute_and_assert_success(
        tool: BaseTool,
        **kwargs,
    ) -> CLIResult:
        """
        Execute tool and assert it succeeds.

        Args:
            tool: Tool to execute
            **kwargs: Tool parameters

        Returns:
            Tool result
        """
        result = await tool.execute(**kwargs)
        assert isinstance(
            result, CLIResult
        ), f"Expected CLIResult, got {type(result).__name__}"
        assert result.output is not None, "Result output is None"
        return result

    @staticmethod
    async def execute_and_assert_failure(
        tool: BaseTool,
        **kwargs,
    ) -> ToolFailure:
        """
        Execute tool and assert it fails.

        Args:
            tool: Tool to execute
            **kwargs: Tool parameters

        Returns:
            Tool failure
        """
        result = await tool.execute(**kwargs)
        assert isinstance(
            result, ToolFailure
        ), f"Expected ToolFailure, got {type(result).__name__}"
        assert result.error is not None, "Failure error is None"
        return result

    @staticmethod
    def assert_tool_schema_valid(tool: BaseTool):
        """
        Assert that tool has valid schema.

        Args:
            tool: Tool to check
        """
        assert tool.name, "Tool name is empty"
        assert tool.description, "Tool description is empty"
        assert tool.parameters, "Tool parameters are empty"
        assert "type" in tool.parameters, "Tool parameters missing 'type'"
        assert "properties" in tool.parameters, "Tool parameters missing 'properties'"


# Pytest fixtures that can be imported
def pytest_fixtures():
    """
    Example pytest fixtures for testing.

    Add these to your conftest.py:

    import pytest
    from workflow.test_helpers import MockLLMClient, MockTool, MemoryBuilder

    @pytest.fixture
    def mock_llm():
        return MockLLMClient()

    @pytest.fixture
    def mock_tool():
        return MockTool()

    @pytest.fixture
    def memory_builder():
        return MemoryBuilder()
    """
    pass


# Example usage in tests
"""
Example test using these helpers:

import pytest
from workflow.test_helpers import (
    MockLLMClient,
    MockTool,
    MemoryBuilder,
    AgentTestHelper,
    ToolTestHelper,
)
from app.agent.manus import Manus


@pytest.mark.asyncio
async def test_agent_execution():
    # Create mock tool
    mock_tool = AgentTestHelper.create_mock_tool("test_tool", "Success")

    # Create agent with mock
    agent = Manus(tools=[mock_tool])

    # Create test memory
    memory = MemoryBuilder()
        .add_user_message("Test task")
        .build()

    # Execute
    result = await agent.execute("Test task", memory=memory)

    # Assert
    AgentTestHelper.assert_tool_called(mock_tool, times=1)
    AgentTestHelper.assert_memory_contains(result, "assistant", "Success")


@pytest.mark.asyncio
async def test_tool_execution():
    from app.tool.python_execute import PythonExecute

    tool = PythonExecute()

    # Test success
    result = await ToolTestHelper.execute_and_assert_success(
        tool,
        code="print('hello')"
    )
    assert "hello" in result.output

    # Test schema
    ToolTestHelper.assert_tool_schema_valid(tool)
"""
