# Butterbot Python SDK

Official Python SDK for ButterflowAPI and other Butterbot AI products.

[![PyPI version](https://badge.fury.io/py/butterbot.svg)](https://pypi.org/project/butterbot/)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Installation

```bash
pip install butterbot
```

## Quick Start

```python
from butterbot import ButterflowAPI

# Initialize client
client = ButterflowAPI(api_key="your-api-key")

# Generate completion
response = client.complete(
    prompt="Explain quantum computing:",
    max_tokens=150
)

print(response.completion)
```

## Features

- ✅ Full ButterflowAPI support
- ✅ Async/await support
- ✅ Streaming responses
- ✅ Automatic retries with exponential backoff
- ✅ Type hints throughout
- ✅ Comprehensive error handling

## Usage Examples

### Basic Completion

```python
response = client.complete(
    prompt="Write a haiku about AI:",
    max_tokens=50,
    temperature=0.8
)
```

### Streaming

```python
for chunk in client.stream(
    prompt="Tell me a story:",
    max_tokens=500
):
    print(chunk.text, end="", flush=True)
```

### Async Support

```python
import asyncio
from butterbot import AsyncButterflowAPI

async def main():
    client = AsyncButterflowAPI(api_key="your-key")
    response = await client.complete(prompt="Hello!")
    print(response.completion)

asyncio.run(main())
```

### Batch Processing

```python
prompts = [
    "Translate to French: Hello",
    "Translate to Spanish: Hello",
    "Translate to German: Hello"
]

responses = client.batch(prompts)
for response in responses:
    print(response.completion)
```

### Adaptive Context

Enable ATLAS optimization for long contexts:

```python
response = client.complete(
    prompt=long_document + "\n\nSummarize:",
    adaptive_context=True,  # Enable ATLAS
    latency_priority="balanced"
)
```

## Configuration

### Environment Variables

```bash
export BUTTERBOT_API_KEY="your-api-key"
export BUTTERBOT_API_BASE="https://api.butterbot.ai"  # Optional
```

### Client Options

```python
client = ButterflowAPI(
    api_key="your-key",
    timeout=30,           # Request timeout in seconds
    max_retries=3,        # Automatic retry attempts
    base_url="...",       # Custom API endpoint
)
```

## Error Handling

```python
from butterbot.exceptions import (
    RateLimitError,
    AuthenticationError,
    APIError
)

try:
    response = client.complete(prompt="Hello")
except RateLimitError as e:
    print(f"Rate limited: {e.retry_after}s")
except AuthenticationError:
    print("Invalid API key")
except APIError as e:
    print(f"API error: {e}")
```

## Advanced Features

### Custom Headers

```python
client = ButterflowAPI(
    api_key="your-key",
    headers={"X-Custom-Header": "value"}
)
```

### Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# SDK will log requests/responses
```

### Proxies

```python
client = ButterflowAPI(
    api_key="your-key",
    proxies={
        "http": "http://proxy:8080",
        "https": "http://proxy:8080"
    }
)
```

## API Reference

### ButterflowAPI

**Methods:**
- `complete(prompt, **kwargs)` - Generate completion
- `stream(prompt, **kwargs)` - Stream completion
- `batch(prompts, **kwargs)` - Batch processing
- `embed(text)` - Generate embeddings (if available)

**Parameters:**
- `prompt` (str): Input prompt
- `max_tokens` (int): Maximum tokens to generate
- `temperature` (float): Sampling temperature (0.0-2.0)
- `top_p` (float): Nucleus sampling parameter
- `frequency_penalty` (float): Frequency penalty (-2.0 to 2.0)
- `presence_penalty` (float): Presence penalty (-2.0 to 2.0)
- `stop` (list): Stop sequences
- `adaptive_context` (bool): Enable ATLAS optimization
- `latency_priority` (str): "speed" | "balanced" | "quality"

## Examples

See the [examples/](examples/) directory for more comprehensive examples:

- `basic_usage.py` - Simple completions
- `streaming.py` - Streaming responses
- `async_example.py` - Async/await usage
- `rag_system.py` - Building a RAG system with ButterflowAPI
- `chatbot.py` - Multi-turn conversation

## Development

### Setup

```bash
git clone https://github.com/butterbotai/python-sdk
cd python-sdk
pip install -e ".[dev]"
```

### Running Tests

```bash
pytest tests/
```

### Type Checking

```bash
mypy butterbot/
```

## Contributing

Contributions welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## License

MIT License - see [LICENSE](LICENSE) file.

## Support

- Documentation: https://docs.butterbot.ai
- Issues: https://github.com/butterbotai/python-sdk/issues
- Email: support@butterbot.ai
- Discord: https://discord.gg/butterbot

## Changelog

### v0.3.0 (2023-09-01)
- Added adaptive_context parameter
- Improved error messages
- Added batch processing

### v0.2.0 (2023-07-15)
- Added streaming support
- Added async client
- Better retry logic

### v0.1.0 (2023-06-20)
- Initial release

---

Built with ❤️ by Butterbot AI Research