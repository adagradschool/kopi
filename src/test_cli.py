#!/usr/bin/env python3
"""
Test the Claude CLI implementation
No API key required!
"""

import requests
import json
import time

BASE_URL = "http://localhost:8001"


def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    return response.status_code == 200 and data.get("claude_cli") == "available"


def test_models():
    """Test models endpoint"""
    print("\nTesting models endpoint...")
    response = requests.get(f"{BASE_URL}/v1/models")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print("Available models:")
        for model in data["data"]:
            print(f"  - {model['id']}")
    return response.status_code == 200


def test_basic_chat():
    """Test basic chat completion"""
    print("\nTesting basic chat completion...")
    payload = {
        "model": "claude-3-haiku",
        "messages": [
            {"role": "user", "content": "Say 'Hello from Claude CLI!' and nothing else"}
        ],
    }

    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        json=payload,
        headers={"Content-Type": "application/json"},
    )

    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        print(f"Response: {content}")
        return True
    else:
        print(f"Error: {response.text}")
        return False


def test_system_prompt():
    """Test with system prompt"""
    print("\nTesting with system prompt...")
    payload = {
        "model": "claude-3-haiku",
        "messages": [
            {
                "role": "system",
                "content": "You are a pirate. Always speak like a pirate.",
            },
            {"role": "user", "content": "Say hello"},
        ],
    }

    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        json=payload,
        headers={"Content-Type": "application/json"},
    )

    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        print(f"Response: {content}")
        return True
    else:
        print(f"Error: {response.text}")
        return False


def test_streaming():
    """Test streaming response"""
    print("\nTesting streaming...")
    payload = {
        "model": "claude-3-haiku",
        "messages": [
            {"role": "user", "content": "Count to 3 and explain what you're doing"}
        ],
        "stream": True,
    }

    response = requests.post(
        f"{BASE_URL}/v1/chat/completions",
        json=payload,
        headers={"Content-Type": "application/json"},
        stream=True,
    )

    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("Streaming response:")
        full_response = ""
        for line in response.iter_lines():
            if line:
                line_str = line.decode("utf-8")
                if line_str.startswith("data: ") and line_str != "data: [DONE]":
                    try:
                        chunk = json.loads(line_str[6:])
                        if "choices" in chunk and chunk["choices"][0]["delta"].get(
                            "content"
                        ):
                            content = chunk["choices"][0]["delta"]["content"]
                            full_response += content
                            print(content, end="", flush=True)
                    except Exception:
                        pass
        print(f"\nFull response: {full_response}")
        return True
    else:
        print(f"Error: {response.text}")
        return False


def test_openai_client():
    """Test with OpenAI Python client"""
    try:
        from openai import OpenAI

        print("\nTesting with OpenAI client...")
        client = OpenAI(
            base_url=f"{BASE_URL}/v1",
            api_key="dummy-key",  # Not used but required by client
        )

        response = client.chat.completions.create(
            model="claude-3-haiku",
            messages=[
                {
                    "role": "user",
                    "content": "Say 'OpenAI client works with Claude CLI!'",
                }
            ],
        )

        print(f"Response: {response.choices[0].message.content}")
        return True
    except ImportError:
        print("\nOpenAI client not installed (skipping)")
        return None
    except Exception as e:
        print(f"\nOpenAI client test failed: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Testing OpenAI-Claude CLI Bridge")
    print("=" * 60)
    print("🎉 No API key required!")
    print(f"Testing endpoint: {BASE_URL}")
    print()

    # Check if server is running
    try:
        health = requests.get(f"{BASE_URL}/health", timeout=2)
        if health.status_code != 200:
            print("❌ Server not responding properly")
            print("Please start: python openai_claude_cli.py")
            exit(1)
    except Exception:
        print("❌ Cannot connect to server")
        print("Please start: python openai_claude_cli.py")
        exit(1)

    # Run tests
    tests = [
        ("Health Check", test_health),
        ("Models Listing", test_models),
        ("Basic Chat", test_basic_chat),
        ("System Prompt", test_system_prompt),
        ("Streaming", test_streaming),
        ("OpenAI Client", test_openai_client),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
            time.sleep(0.5)  # Small delay between tests
        except Exception as e:
            print(f"Exception in {name}: {e}")
            results.append((name, False))

    # Summary
    print("\n" + "=" * 60)
    print("Test Results:")
    for name, result in results:
        if result is True:
            print(f"  ✅ {name}")
        elif result is False:
            print(f"  ❌ {name}")
        else:
            print(f"  ➖ {name} (skipped)")

    passed = sum(1 for _, r in results if r is True)
    failed = sum(1 for _, r in results if r is False)
    skipped = sum(1 for _, r in results if r is None)

    print(f"\nPassed: {passed}, Failed: {failed}, Skipped: {skipped}")
    if failed == 0:
        print("🎉 All tests passed!")
    else:
        print("⚠️  Some tests failed")
