# Cursor AI Agent Setup Guide

This guide explains how to set up and use Cursor AI Agent as an additional reviewer in the Multi-Model PR Review System.

## What is Cursor AI Agent?

Cursor AI Agent is powered by Claude Sonnet 4.5 (Anthropic) and provides expert-level code reviews with:
- Deep code understanding
- Security vulnerability detection
- Best practices recommendations
- Clear, actionable feedback

## Installation

### Option 1: Using npm (Recommended)

```bash
npm install -g cursor-agent
```

### Option 2: Using pipx (Python)

```bash
pipx install cursor-agent
```

### Verify Installation

```bash
# Check if cursor-agent is available
which cursor-agent

# Test it with a simple query
cursor-agent -p "What is the capital of India?"
```

Expected output:
```
India's capital is **New Delhi**.
```

## Configuration

### 1. Enable Cursor Agent in `review_config.yaml`

The Cursor Agent configuration is already added to your config file:

```yaml
# Cursor AI Agent Configuration
cursor_agent:
  enabled: true  # Set to true to include Cursor AI Agent reviews
  timeout: 180   # Timeout in seconds for cursor-agent command
```

### 2. Optional: Use Cursor Agent as Summarizer

You can also use Cursor Agent to summarize all reviews:

```yaml
# Review Summarizer Configuration
summarizer:
  model: "cursor-agent"  # Options: "phi4", "gpt-4.1", "cursor-agent"
  include_individual_reviews: false
```

## Usage

Once configured, the system will automatically include Cursor AI Agent in PR reviews:

```bash
# Run multi-model review (includes Cursor Agent)
./run_multi_model_review.sh

# Or directly with Python
source config.sh
python3 orchestrator.py
```

## Review Output

The system will now generate reviews from:
1. **PHI-4** (Local via Ollama) - Fast, local model
2. **Cursor AI Agent** (Claude Sonnet 4.5) - Expert-level analysis
3. **GPT-4.1** (via CircuIT) - Deep analysis with 1M context

All reviews are synthesized into one unified review with consensus findings.

## Testing Cursor Agent

You can test the Cursor Agent integration:

```bash
# Check if cursor-agent is available
cursor-agent --help

# Test with a code review prompt
cursor-agent -p "Review this Python code: def add(a, b): return a + b"
```

## Troubleshooting

### Cursor Agent Not Found

If you see: `⚠️ Cursor AI Agent: Not available`

**Solution:**
```bash
# Install cursor-agent
npm install -g cursor-agent

# Or using pipx
pipx install cursor-agent

# Verify installation
which cursor-agent
```

### Timeout Issues

If reviews are timing out, increase the timeout in `review_config.yaml`:

```yaml
cursor_agent:
  enabled: true
  timeout: 300  # Increase to 5 minutes
```

### Cursor Agent Returns Empty Response

This could happen if:
1. The prompt is too long (try reducing diff size)
2. Network issues (cursor-agent needs internet connectivity)
3. Rate limiting (wait and retry)

## Advanced Usage

### Disable Cursor Agent Temporarily

Set `enabled: false` in `review_config.yaml`:

```yaml
cursor_agent:
  enabled: false  # Temporarily disable
  timeout: 180
```

### Run Only Cursor Agent Reviews

To run only Cursor Agent (disable others), update `review_config.yaml`:

```yaml
local:
  enabled: false  # Disable PHI-4

circuit:
  models:
    - name: "gpt-4.1"
      enabled: false  # Disable CircuIT models

cursor_agent:
  enabled: true  # Only Cursor Agent
```

## Performance Considerations

- **Speed**: Cursor Agent takes ~30-60 seconds per review (similar to CircuIT)
- **Quality**: Expert-level reviews comparable to GPT-4
- **Cost**: Requires internet but no API keys needed
- **Rate Limits**: May be subject to Cursor's rate limiting

## Integration Architecture

```
┌─────────────────────────────────────────────┐
│         Multi-Model PR Review System        │
└─────────────────────────────────────────────┘
                    │
        ┌───────────┼───────────┐
        │           │           │
   ┌────▼───┐  ┌───▼────┐  ┌──▼─────┐
   │ PHI-4  │  │ Cursor │  │CircuIT │
   │(Local) │  │ Agent  │  │(GPT-4) │
   └────┬───┘  └───┬────┘  └──┬─────┘
        │          │          │
        └──────────┼──────────┘
                   │
          ┌────────▼─────────┐
          │  ReviewSummarizer │
          │  (Synthesizes)    │
          └──────────────────┘
```

## Next Steps

1. Run your first multi-model review: `./run_multi_model_review.sh`
2. Check the output in `pr_reviews/` directory
3. Review the synthesized feedback
4. Fine-tune configuration based on your needs

## Resources

- Main README: [README.md](./README.md)
- Multi-Model Guide: [MULTI_MODEL_README.md](./MULTI_MODEL_README.md)
- Configuration Guide: [CONFIGURATION_GUIDE.md](./CONFIGURATION_GUIDE.md)
- CircuIT Setup: [CIRCUIT_QUICKSTART.md](./CIRCUIT_QUICKSTART.md)

