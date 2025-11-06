"""
Shared pytest fixtures for OpenManus tests.

This file contains fixtures that can be used across all test files.
"""

import pytest
from unittest.mock import AsyncMock, Mock

from workflow.test_helpers import (
    MockLLMClient,
    MockTool,
    MemoryBuilder,
    AgentTestHelper,
    ToolTestHelper,
)
from app.schema import Memory, Message


@pytest.fixture
def mock_llm():
    """
    Create a mock LLM client.

    Returns:
        MockLLMClient instance
    """
    return MockLLMClient()


@pytest.fixture
def mock_tool():
    """
    Create a basic mock tool.

    Returns:
        MockTool instance
    """
    return MockTool(name="test_tool", description="A test tool", result="Success")


@pytest.fixture
def failing_mock_tool():
    """
    Create a mock tool that fails.

    Returns:
        MockTool instance configured to fail
    """
    return MockTool(
        name="failing_tool",
        description="A tool that fails",
        result="Failure",
        should_fail=True,
    )


@pytest.fixture
def memory_builder():
    """
    Create a memory builder for constructing test memories.

    Returns:
        MemoryBuilder instance
    """
    return MemoryBuilder()


@pytest.fixture
def empty_memory():
    """
    Create an empty memory instance.

    Returns:
        Empty Memory instance
    """
    return Memory()


@pytest.fixture
def memory_with_user_message():
    """
    Create a memory with a single user message.

    Returns:
        Memory with one user message
    """
    memory = Memory()
    memory.add_message(Message(role="user", content="Test task"))
    return memory


@pytest.fixture
def agent_test_helper():
    """
    Create an agent test helper.

    Returns:
        AgentTestHelper instance
    """
    return AgentTestHelper()


@pytest.fixture
def tool_test_helper():
    """
    Create a tool test helper.

    Returns:
        ToolTestHelper instance
    """
    return ToolTestHelper()


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "asyncio: mark test as async"
    )
