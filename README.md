# Kopi - OpenAI-Compatible Claude CLI Bridge

An OpenAI-compatible API server that uses **Claude CLI** (from Claude Code) as the backend LLM provider, with JSON schema validation support.

## 🎉 No API Key Required!

**Perfect for Claude Max users** - Uses your existing Claude Max authentication through Claude CLI. No additional API keys needed!

## Quick Start

### 1. Verify Claude CLI is Available

```bash
claude --version
```

You should see something like `1.0.83 (Claude Code)`. If not, install Claude Code first.

### 2. Install Dependencies

```bash
just install
```

This uses `uv` to install all dependencies including development tools.

### 3. Start the Development Server

```bash
just dev
```

Server starts on http://localhost:8001 with auto-reload.

### 4. Test the API

Test with curl:
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "claude-3-haiku",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

Test with OpenAI Python client:
```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8001/v1",
    api_key="dummy-key"  # Not used but required by client
)

response = client.chat.completions.create(
    model="claude-3-haiku",
    messages=[{"role": "user", "content": "Hello!"}]
)

print(response.choices[0].message.content)
```

## 🚀 JSON Schema Validation

One of the key features is built-in JSON schema validation using the [sourcemeta/jsonschema](https://github.com/sourcemeta/jsonschema) CLI tool:

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "claude-3-haiku",
    "messages": [{"role": "user", "content": "Create a person with name and age"}],
    "response_format": {
      "type": "json_schema",
      "json_schema": {
        "schema": {
          "type": "object",
          "properties": {
            "name": {"type": "string"},
            "age": {"type": "number"}
          },
          "required": ["name", "age"]
        }
      }
    }
  }'
```

The system instructs Claude to validate its JSON response using the sourcemeta CLI tool before returning it.

## Features

✅ **OpenAI-compatible endpoints**
- `/v1/chat/completions` - Chat completions
- `/health` - Health check with Claude CLI status

✅ **Advanced capabilities**
- JSON schema validation with sourcemeta/jsonschema CLI
- System prompts
- Conversation history
- OpenAI Python client compatibility

✅ **No Authentication Required**
- Uses your Claude Max session automatically
- No API keys or tokens needed

✅ **Simplified Architecture**
- No streaming support (simplified)
- No model mapping (direct Claude CLI calls)
- Minimal dependencies

## Development

### Project Structure

```
kopi/
├── src/
│   ├── server.py          # Main FastAPI server
│   └── test_cli.py        # Integration tests
├── tests/
│   ├── test_vanilla.py    # Basic functionality tests
│   └── test_schema_validation.py  # JSON schema tests
├── justfile               # Task automation
├── pyproject.toml         # Project configuration
└── README.md
```

### Available Commands

```bash
just install    # Install dependencies with uv
just dev        # Start development server with auto-reload
just test       # Run pytest tests
just lint       # Run ruff and ty linting
just format     # Format code with ruff
```

### Running Tests

The test suite includes:

1. **Vanilla tests** (`test_vanilla.py`)
   - Tests basic Claude CLI integration
   - Shows input/output logging
   - Tests system prompts

2. **Schema validation tests** (`test_schema_validation.py`)
   - Tests with complex nested Pydantic models
   - Validates JSON schema compliance
   - Demonstrates real-world usage

```bash
# Run all tests
just test

# Run specific tests with verbose output
uv run pytest tests/test_vanilla.py -v -s
```

### Dependencies

**Core dependencies:**
- `fastapi` - Web framework
- `uvicorn` - ASGI server  
- `pydantic` - Data validation

**Development dependencies:**
- `pytest` + `pytest-asyncio` - Testing
- `ruff` - Linting and formatting
- `ty` - Type checking
- `requests` - HTTP testing

## How It Works

The system works by:

1. **Receiving OpenAI-format requests** via FastAPI
2. **Adding JSON schema validation instructions** to the prompt when schemas are provided
3. **Calling Claude CLI directly** (no model mapping)
4. **Claude validates its own JSON** using the sourcemeta CLI tool
5. **Returning validated responses** in OpenAI format

```
OpenAI Request → FastAPI → Claude CLI (with schema validation) → Claude API → Validated JSON Response
```

## Prerequisites

- **Claude Code** installed and authenticated
- **sourcemeta/jsonschema CLI** for schema validation:
  ```bash
  brew install sourcemeta/apps/jsonschema
  ```
- **uv** for dependency management

## Error Handling

Returns OpenAI-compatible error responses:

```json
{
  "error": {
    "message": "Response validation failed: ...",
    "type": "internal_error",
    "code": "claude_cli_error"
  }
}
```

## Advanced Usage

### Complex Schema Validation

The system supports complex nested schemas with enums, arrays, and references:

```python
# Example from tests/test_schema_validation.py
class Person(BaseModel):
    name: str
    age: int
    contact: Contact  # Nested model
    projects: List[Project]  # Array of complex objects
    bio: Optional[str] = None
```

### System Prompts

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "claude-3-sonnet",
    "messages": [
      {"role": "system", "content": "You are a helpful coding assistant"},
      {"role": "user", "content": "Write a Python hello world"}
    ]
  }'
```

## Limitations

- **No streaming support** (simplified architecture)
- **No model mapping** (uses Claude CLI directly)
- Requires Claude Code authentication
- Schema validation only works with non-streaming responses
- Token usage reporting is approximate

## Contributing

1. Fork the repository
2. Install dependencies: `just install`
3. Run tests: `just test`
4. Run linting: `just lint`
5. Format code: `just format`
6. Submit pull request

## License

MIT License - see LICENSE file for details.