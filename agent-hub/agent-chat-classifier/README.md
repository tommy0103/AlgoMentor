# Agent Chat Classifier

A hybrid chat classifier agent that intelligently routes user conversations to appropriate processing branches using a combination of keyword matching and LLM-based analysis.

## Overview

This agent analyzes incoming user queries and classifies them into one of three categories:
- **debug**: For debugging, troubleshooting, error resolution, and problem-solving queries
- **code-generator**: For code generation, development, creation, and implementation requests  
- **qa**: For questions, explanations, learning, and general knowledge queries

## Features

- **Hybrid Classification**: Uses a multi-layer approach for accurate categorization
  1. **Keyword Matching**: Fast classification using predefined keywords
  2. **Pattern Matching**: Regular expression-based pattern recognition
  3. **LLM Analysis**: Intelligent analysis using large language models as fallback
  
- **Multiple Output Ports**: Routes messages to specific output ports based on classification
  - `debug_output`: For debugging-related queries
  - `code_generator_output`: For code generation requests
  - `qa_output`: For general questions and explanations

- **Configurable**: Easy to customize keywords, patterns, and confidence thresholds

## Architecture

```
User Query → Keyword Match → Pattern Match → LLM Analysis → Output Routing
                ↓               ↓              ↓
            High Confidence  High Confidence  Moderate Confidence
```

## Configuration Files

### `keywords.yaml`
Defines keywords and patterns for each category:

```yaml
debug:
  keywords: ["debug", "error", "fix", "问题", "错误", "修复"]
  patterns: [".*为什么.*不.*", ".*怎么.*修复.*"]

code-generator:
  keywords: ["generate", "create", "write", "生成", "创建", "编写"]
  patterns: [".*帮我.*写.*", ".*生成.*代码.*"]

qa:
  keywords: ["what is", "explain", "什么是", "解释"]
  patterns: [".*什么是.*", ".*解释.*一下.*"]
```

### `agent_config.yaml`
LLM configuration for intelligent classification:

```yaml
agent:
  prompt: |
    You are a chat classifier that categorizes messages into:
    debug, code-generator, or qa
    
llm:
  model: "gpt-4o-mini"
  temperature: 0.1
  max_tokens: 10
```

## Installation

```bash
cd agent-chat-classifier
poetry install
```

## Usage

### As a Dora Node

```yaml
# In your dora dataflow configuration
nodes:
  - id: chat_classifier
    path: agent-chat-classifier
    inputs:
      query: previous_node/output
    outputs:
      debug_output: debug_processor/input
      code_generator_output: code_gen_processor/input
      qa_output: qa_processor/input
```

### Standalone

```python
from agent_chat_classifier.main import ChatClassifier

classifier = ChatClassifier("./agent_chat_classifier")
category, confidence, method = classifier.classify_message("How do I fix this bug?")
print(f"Category: {category}, Confidence: {confidence}, Method: {method}")
```

## Input Format

The agent expects input through the MofaAgent framework:
- Parameter: `query` - The user's message to be classified

## Output Format

Each output contains:

```json
{
  "original_message": "User's original query",
  "category": "debug|code-generator|qa",
  "confidence": 0.85,
  "method": "keyword_match|pattern_match|llm_analysis|default",
  "timestamp": "2024-01-01 12:00:00"
}
```

## Examples

| User Query | Category | Confidence | Method |
|------------|----------|------------|--------|
| "Debug this error" | debug | 0.9 | keyword_match |
| "Generate a Python function" | code-generator | 0.8 | keyword_match |
| "What is machine learning?" | qa | 0.7 | keyword_match |
| "帮我写一个排序算法" | code-generator | 0.9 | pattern_match |
| "Why isn't my code working?" | debug | 0.8 | llm_analysis |

## Configuration

### Environment Variables

Create a `.env.secret` file in the agent directory:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
```

### Confidence Thresholds

Adjust classification thresholds in `keywords.yaml`:

```yaml
confidence_threshold:
  keyword_match: 0.8    # Minimum confidence for keyword matching
  pattern_match: 0.9    # Minimum confidence for pattern matching  
  llm_fallback: 0.6     # Minimum confidence for LLM classification
```

## Performance

- **Keyword Matching**: ~1ms per classification
- **Pattern Matching**: ~2ms per classification
- **LLM Analysis**: ~100-500ms per classification (only when needed)

The hybrid approach ensures that 80%+ of common queries are classified quickly using keywords/patterns, while complex cases fall back to LLM analysis.

## Logging

The agent provides detailed logging:

```
[2024-01-01 12:00:00] Classified: 'How do I debug this error?' -> debug (confidence: 0.85, method: keyword_match)
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## License

MIT License

## Troubleshooting

### Common Issues

1. **No OpenAI API Key**: LLM fallback will be disabled, classification will rely on keywords/patterns only
2. **Low Classification Accuracy**: Adjust confidence thresholds or add more keywords/patterns
3. **Missing Dependencies**: Run `poetry install` to install all required packages

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```