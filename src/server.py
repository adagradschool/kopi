#!/usr/bin/env python3
"""
OpenAI-compatible API using Claude CLI as the LLM provider
No API key required - uses your Claude Max authentication
"""

import asyncio
import asyncio.subprocess
import json
import time
import uuid
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn


# Models
class Message(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[Message]
    temperature: Optional[float] = 1.0
    max_tokens: Optional[int] = None
    response_format: Optional[Dict[str, Any]] = None


# FastAPI app
app = FastAPI(title="OpenAI-Claude CLI Bridge")


def build_prompt(messages: List[Message]) -> tuple[str, Optional[str]]:
    """Convert OpenAI messages to prompt and system prompt for Claude CLI"""
    system_prompt = None
    user_messages = []

    for msg in messages:
        if msg.role == "system":
            system_prompt = msg.content
        elif msg.role == "user":
            user_messages.append(f"User: {msg.content}")
        elif msg.role == "assistant":
            user_messages.append(f"Assistant: {msg.content}")

    # For single user message, just use the content directly
    if len(user_messages) == 1 and user_messages[0].startswith("User: "):
        prompt = user_messages[0][6:]  # Remove "User: " prefix
    else:
        # For conversation history, format as dialogue
        prompt = "\n\n".join(user_messages)

    return prompt, system_prompt


async def call_claude_cli(
    prompt: str,
    system_prompt: Optional[str] = None,
) -> Dict[str, Any]:
    """Call Claude CLI and return the response"""

    claude_path = "/Users/ada/.claude/local/claude"
    cmd = [claude_path, "-p", "--output-format", "json"]

    # Add system prompt if provided
    if system_prompt:
        cmd.extend(["--append-system-prompt", system_prompt])

    # Add the prompt
    cmd.append(prompt)

    try:
        process = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )

        stdout, stderr = await process.communicate()

        if process.returncode != 0:
            error_msg = stderr.decode() if stderr else "Unknown error"
            raise Exception(f"Claude CLI failed: {error_msg}")

        response_data = json.loads(stdout.decode())
        return response_data

    except json.JSONDecodeError as e:
        raise Exception(f"Failed to parse Claude CLI JSON response: {e}")
    except Exception as e:
        raise Exception(f"Error calling Claude CLI: {e}")


async def get_claude_response(
    messages: List[Message], response_schema: Optional[Dict[str, Any]] = None
) -> str:
    """Get response from Claude CLI with optional JSON schema validation"""

    prompt, system_prompt = build_prompt(messages)

    # Add schema validation task to prompt if provided
    if response_schema:
        # Add $schema to the response_schema if not present
        if "$schema" not in response_schema:
            response_schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"

        validation_instruction = f"""

IMPORTANT JSON SCHEMA VALIDATION TASK:
You MUST respond with ONLY valid JSON that conforms to this schema:
{json.dumps(response_schema, indent=2)}

CRITICAL INSTRUCTIONS:
1. Generate your JSON response that matches the schema exactly
2. Validate it using: /opt/homebrew/bin/jsonschema validate <schema_file> <response_file>
3. Your response must be ONLY the JSON object - no explanations, no markdown, no code blocks
4. Do NOT include ```json``` or any other formatting
5. Start your response directly with {{ and end with }}

RESPOND WITH ONLY RAW JSON - NO OTHER TEXT WHATSOEVER!"""
        prompt = prompt + validation_instruction

    response = await call_claude_cli(prompt, system_prompt)

    if response.get("is_error", True):
        raise Exception(f"Claude CLI returned error: {response}")

    return response.get("result", "")


@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    """OpenAI-compatible chat completions endpoint"""

    try:
        # Extract schema from response_format if provided
        response_schema = None
        if (
            request.response_format
            and request.response_format.get("type") == "json_schema"
        ):
            response_schema = request.response_format.get("json_schema", {}).get(
                "schema"
            )

        response_text = await get_claude_response(request.messages, response_schema)

        return {
            "id": f"chatcmpl-{uuid.uuid4().hex[:8]}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": request.model,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": response_text},
                    "finish_reason": "stop",
                }
            ],
            "usage": {
                "prompt_tokens": sum(len(m.content.split()) for m in request.messages),
                "completion_tokens": len(response_text.split()),
                "total_tokens": sum(len(m.content.split()) for m in request.messages)
                + len(response_text.split()),
            },
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": {
                    "message": str(e),
                    "type": "internal_error",
                    "code": "claude_cli_error",
                }
            },
        )


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        claude_path = "/Users/ada/.claude/local/claude"
        result = await asyncio.create_subprocess_exec(
            claude_path,
            "--version",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        await result.communicate()

        if result.returncode == 0:
            return {"status": "healthy", "claude_cli": "available"}
        else:
            return {"status": "unhealthy", "claude_cli": "unavailable"}
    except Exception:
        return {"status": "unhealthy", "claude_cli": "error"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
