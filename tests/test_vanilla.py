import pytest
import sys
import os
import json

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from server import call_claude_cli, build_prompt, Message


@pytest.mark.asyncio
async def test_vanilla_call():
    """Test vanilla Claude CLI call with input/output logging"""

    # Create test messages
    messages = [Message(role="user", content="What is 2+2? Give a brief answer.")]

    # Build prompt
    prompt, system_prompt = build_prompt(messages)

    print("\n" + "=" * 50)
    print("CLAUDE CLI INPUT:")
    print("=" * 50)
    print(f"Prompt: {prompt}")
    if system_prompt:
        print(f"System Prompt: {system_prompt}")
    else:
        print("System Prompt: None")
    print("=" * 50)

    # Call Claude CLI
    response = await call_claude_cli(prompt, system_prompt)

    print("\nCLAUDE CLI OUTPUT:")
    print("=" * 50)
    print(f"Full Response: {json.dumps(response, indent=2)}")

    result = response.get("result", "")
    print(f"Result Text: {result}")
    print("=" * 50)

    # Basic assertions
    assert not response.get("is_error", True), f"Claude CLI returned error: {response}"
    assert result, "No result returned from Claude CLI"
    assert len(result.strip()) > 0, "Empty result from Claude CLI"

    # Check that it's a reasonable response to 2+2
    result_lower = result.lower()
    assert any(
        word in result_lower for word in ["4", "four"]
    ), f"Expected answer containing '4' or 'four', got: {result}"


@pytest.mark.asyncio
async def test_vanilla_call_with_system_prompt():
    """Test vanilla Claude CLI call with system prompt"""

    # Create test messages with system prompt
    messages = [
        Message(
            role="system",
            content="You are a helpful math tutor. Always show your work.",
        ),
        Message(role="user", content="What is 15 * 7?"),
    ]

    # Build prompt
    prompt, system_prompt = build_prompt(messages)

    print("\n" + "=" * 50)
    print("CLAUDE CLI INPUT (WITH SYSTEM PROMPT):")
    print("=" * 50)
    print(f"Prompt: {prompt}")
    print(f"System Prompt: {system_prompt}")
    print("=" * 50)

    # Call Claude CLI
    response = await call_claude_cli(prompt, system_prompt)

    print("\nCLAUDE CLI OUTPUT:")
    print("=" * 50)
    print(f"Full Response: {json.dumps(response, indent=2)}")

    result = response.get("result", "")
    print(f"Result Text: {result}")
    print("=" * 50)

    # Basic assertions
    assert not response.get("is_error", True), f"Claude CLI returned error: {response}"
    assert result, "No result returned from Claude CLI"
    assert len(result.strip()) > 0, "Empty result from Claude CLI"

    # Check that it includes the answer
    assert "105" in result, f"Expected answer '105', got: {result}"
