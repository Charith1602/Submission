# ButterflowAPI - Quick Start Guide

Welcome to ButterflowAPI, Butterbot AI Research's production inference API for enterprise LLM deployments.

## What is ButterflowAPI?

ButterflowAPI is a managed API service powered by our ATLAS (Adaptive Task Learning and Allocation System) technology. It provides:

- **40% lower costs** compared to traditional LLM APIs
- **3.2x higher throughput** through adaptive context management
- **< 500ms P95 latency** for contexts up to 32K tokens
- **Enterprise-grade reliability** with 99.8% uptime SLA

## Getting Started

### 1. Sign Up

Create an account at [https://butterbot.ai/signup](https://butterbot.ai/signup)

### 2. Get Your API Key

```bash
# After signing in, generate an API key
curl -X POST https://api.butterbot.ai/v1/keys \
  -H "Authorization: Bearer YOUR_AUTH_TOKEN"
```

### 3. Make Your First Request

```python
import requests

response = requests.post(
    "https://api.butterbot.ai/v1/completions",
    headers={
        "Authorization": "Bearer YOUR_API_KEY",
        "Content-Type": "application/json"
    },
    json={
        "prompt": "Explain quantum computing in simple terms:",
        "max_tokens": 150,
        "temperature": 0.7
    }
)

print(response.json()["completion"])
```

## Core Features

### Adaptive Context Management

ButterflowAPI automatically optimizes context windows for your requests:

```python
# Works efficiently even with long contexts
response = requests.post(
    "https://api.butterbot.ai/v1/completions",
    headers={"Authorization": "Bearer YOUR_API_KEY"},
    json={
        "prompt": long_document + "\n\nSummarize the key points:",
        "max_tokens": 200,
        "adaptive_context": True  # Enable ATLAS optimization
    }
)
```

### Streaming Responses

```python
import requests

response = requests.post(
    "https://api.butterbot.ai/v1/completions",
    headers={"Authorization": "Bearer YOUR_API_KEY"},
    json={
        "prompt": "Write a story about:",
        "max_tokens": 500,
        "stream": True
    },
    stream=True
)

for line in response.iter_lines():
    if line:
        print(line.decode('utf-8'))
```

### Batch Processing

```python
# Process multiple requests efficiently
response = requests.post(
    "https://api.butterbot.ai/v1/batch",
    headers={"Authorization": "Bearer YOUR_API_KEY"},
    json={
        "requests": [
            {"prompt": "Translate to French: Hello", "max_tokens": 50},
            {"prompt": "Translate to Spanish: Hello", "max_tokens": 50},
            {"prompt": "Translate to German: Hello", "max_tokens": 50}
        ]
    }
)
```

## Pricing

### Pay-As-You-Go
- **Input tokens**: $0.003 per 1K tokens
- **Output tokens**: $0.006 per 1K tokens

### Enterprise Plans
- **Starter**: $500/month (includes $600 in credits)
- **Professional**: $2,000/month (includes $2,500 in credits)
- **Enterprise**: Custom pricing with volume discounts

[View full pricing →](https://butterbot.ai/pricing)

## Configuration Options

```python
response = requests.post(
    "https://api.butterbot.ai/v1/completions",
    json={
        "prompt": "Your prompt here",

        # Generation parameters
        "max_tokens": 150,
        "temperature": 0.7,           # 0.0 to 2.0
        "top_p": 0.9,                # Nucleus sampling
        "frequency_penalty": 0.0,    # -2.0 to 2.0
        "presence_penalty": 0.0,     # -2.0 to 2.0

        # ATLAS-specific optimizations
        "adaptive_context": True,     # Enable context optimization
        "latency_priority": "balanced", # "speed" | "balanced" | "quality"

        # Advanced options
        "stop": ["\n\n", "###"],     # Stop sequences
        "logprobs": False,           # Return log probabilities
        "echo": False                # Echo the prompt in response
    }
)
```

## Rate Limits

| Tier | Requests/min | Tokens/min |
|------|-------------|------------|
| Free | 20 | 40,000 |
| Starter | 60 | 150,000 |
| Professional | 300 | 1,000,000 |
| Enterprise | Custom | Custom |

## Error Handling

```python
try:
    response = requests.post(
        "https://api.butterbot.ai/v1/completions",
        headers={"Authorization": "Bearer YOUR_API_KEY"},
        json={"prompt": "Hello!", "max_tokens": 50},
        timeout=30
    )
    response.raise_for_status()
    result = response.json()
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 429:
        print("Rate limit exceeded")
    elif e.response.status_code == 401:
        print("Invalid API key")
    else:
        print(f"Error: {e}")
```

## Monitoring & Analytics

View your usage dashboard at [https://butterbot.ai/dashboard](https://butterbot.ai/dashboard)

Metrics include:
- Request count and success rate
- Average latency (P50, P95, P99)
- Token usage and costs
- Error rates by type

## Best Practices

### 1. Use Adaptive Context for Long Documents

```python
# Good: Let ATLAS optimize context
response = api.complete(prompt=long_doc, adaptive_context=True)

# Less optimal: Full context may be slower/costlier
response = api.complete(prompt=long_doc, adaptive_context=False)
```

### 2. Implement Exponential Backoff

```python
import time

def api_call_with_retry(prompt, max_retries=3):
    for attempt in range(max_retries):
        try:
            return requests.post(url, json={"prompt": prompt})
        except requests.exceptions.RequestException:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
            else:
                raise
```

### 3. Cache Common Requests

ButterflowAPI automatically caches some responses, but you can implement application-level caching for frequently repeated prompts.

## SDKs & Libraries

### Official SDKs
- **Python**: `pip install butterbot`
- **JavaScript/TypeScript**: `npm install @butterbot/api`
- **Go**: `go get github.com/butterbot/go-sdk`

### Community Libraries
- Ruby, Java, Rust, and more on [GitHub](https://github.com/butterbot)

## Support

- **Documentation**: [https://docs.butterbot.ai](https://docs.butterbot.ai)
- **API Status**: [https://status.butterbot.ai](https://status.butterbot.ai)
- **Support Email**: support@butterbot.ai
- **Discord Community**: [https://discord.gg/butterbot](https://discord.gg/butterbot)

## Next Steps

- [Read the full API reference](https://docs.butterbot.ai/api-reference)
- [Explore example applications](https://github.com/butterbot/examples)
- [Learn about ATLAS technology](https://butterbot.ai/blog/atlas-explained)
- [View pricing details](https://butterbot.ai/pricing)

---

**Powered by ATLAS** | Built by Butterbot AI Research | [Terms](https://butterbot.ai/terms) | [Privacy](https://butterbot.ai/privacy)