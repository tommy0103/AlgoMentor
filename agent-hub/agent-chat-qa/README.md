# Agent Chat QA

An algorithm-focused chat QA agent that provides expert answers on algorithms and data structures. Uses a hybrid approach combining FAQ matching and LLM intelligence for accurate and efficient responses.

## Overview

This agent specializes in answering algorithm and data structure questions with:
- **Fast FAQ Matching**: Instant responses for common algorithm questions
- **LLM Intelligence**: Detailed answers for complex or novel questions
- **Expert Knowledge**: Specialized in algorithms, complexity analysis, and implementation details
- **Multiple Question Types**: Supports concept explanations, implementations, comparisons, and complexity analysis

## Features

### 🔍 **Hybrid QA System**
1. **FAQ Quick Match**: Fast responses for common questions using keyword matching
2. **LLM Fallback**: Intelligent analysis using specialized algorithm prompts
3. **Question Classification**: Automatically categorizes questions by type

### 📚 **Algorithm Expertise**
- **Concepts**: Dynamic programming, greedy algorithms, divide and conquer, etc.
- **Data Structures**: Hash tables, trees, graphs, heaps, etc. 
- **Complexity Analysis**: Time and space complexity explanations
- **Implementations**: Code examples with clear explanations
- **Comparisons**: Algorithm trade-offs and use cases

### 🎯 **Question Types Supported**
- **Concept Questions**: "What is dynamic programming?"
- **Implementation**: "How to implement quicksort?"
- **Complexity Analysis**: "What's the time complexity of merge sort?"
- **Comparisons**: "Difference between quicksort and mergesort?"

## Architecture

```
User Query → FAQ Match → LLM Analysis → Expert Response
                ↓            ↓
          High Confidence  Detailed Analysis
```

## Configuration Files

### `algorithm_faq.yaml`
Contains pre-built answers for common algorithm questions:

```yaml
concepts:
  "什么是动态规划":
    keywords: ["动态规划", "dp", "dynamic programming"]
    answer: |
      **Dynamic Programming Explanation**
      - Core concept and principles
      - Examples and use cases
      - Time complexity analysis
```

### `configs/agent.yml` 
LLM configuration for expert-level responses:

```yaml
agent:
  prompt: |
    You are an algorithm and data structure expert...
    
llm:
  model: "gpt-4o-mini"
  temperature: 0.1  # Low temperature for accuracy
```

## Installation

```bash
cd agent-chat-qa
poetry install
```

## Usage

### As a Dora Node

```yaml
# In your dora dataflow configuration
nodes:
  - id: qa_agent
    path: agent-chat-qa
    inputs:
      query: classifier/intent_qa_output
      intent_node: classifier/intent_qa_output
    outputs:
      qa_result: output_handler/input
```

### Input Parameters

The agent receives two parameters through MofaAgent:
- **`query`**: The user's algorithm question
- **`intent_node`**: Classification info from upstream classifier

### Standalone Usage

```python
from agent_chat_qa.main import AlgorithmQA

qa_system = AlgorithmQA("./agent_chat_qa")
response = qa_system.answer_question("What is dynamic programming?")
print(f"Answer: {response.answer}")
print(f"Source: {response.source}")
print(f"Confidence: {response.confidence}")
```

## Input/Output Format

### Input
```json
{
  "query": "What is the time complexity of quicksort?",
  "intent_node": {
    "category": "qa",
    "should_process": true,
    "confidence": 0.9
  }
}
```

### Output
```json
{
  "answer": "**Quick Sort Time Complexity**\n\n**Average Case**: O(n log n)...",
  "confidence": 0.95,
  "source": "faq",
  "question_type": "complexity",
  "original_query": "What is the time complexity of quicksort?",
  "processed": true,
  "timestamp": "2024-01-01 12:00:00"
}
```

## Response Sources

| Source | Description | Confidence | Speed |
|--------|-------------|------------|-------|
| **faq** | Matched from algorithm FAQ database | 0.8-0.95 | ~1ms |
| **llm** | Generated using specialized LLM prompts | 0.8 | ~1-3s |
| **error** | Error handling or invalid input | 0.0-0.1 | ~1ms |

## Example Interactions

### Concept Question
**Input**: "什么是动态规划？"
**Output**: 
```
**动态规划 (Dynamic Programming)**

**核心概念**: 动态规划是一种算法设计技术，通过将复杂问题分解为更简单的子问题...

**基本原理**:
1. **最优子结构**: 问题的最优解包含子问题的最优解
2. **重叠子问题**: 子问题会被多次求解
3. **状态转移方程**: 描述问题状态之间的关系

**经典例子**: 斐波那契数列、背包问题、最长公共子序列
```

### Implementation Question  
**Input**: "How to implement binary search?"
**Output**: Detailed code implementation with explanation and complexity analysis

### Complexity Analysis
**Input**: "归并排序的时间复杂度"
**Output**: O(n log n) analysis with detailed explanation

## Performance

- **FAQ Matching**: ~1ms response time for cached answers
- **LLM Generation**: 1-3 seconds for complex questions  
- **Accuracy**: 95%+ for FAQ matches, 85%+ for LLM responses
- **Coverage**: 100+ pre-built algorithm Q&As, unlimited LLM coverage

## Advanced Features

### Question Type Classification
Automatically detects question types:
- `concept`: Conceptual explanations
- `complexity`: Time/space complexity analysis
- `implementation`: Code examples and implementations
- `comparison`: Algorithm comparisons and trade-offs

### Intent Processing
Handles classification results from upstream nodes:
- Processes only `qa` category questions
- Skips processing when `should_process: false`
- Returns appropriate responses for all cases

### Error Handling
- Graceful degradation when FAQ matching fails
- Timeout handling for LLM calls
- Clear error messages for invalid inputs

## Configuration

### Environment Setup
Create `.env.secret` in the agent directory:
```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
```

### FAQ Customization
Add new questions to `algorithm_faq.yaml`:
```yaml
concepts:
  "What is a heap?":
    keywords: ["heap", "priority queue"]
    answer: |
      **Heap Data Structure**
      A heap is a specialized tree-based data structure...
```

### Confidence Thresholds
Adjust matching thresholds in FAQ configuration:
```yaml
matching:
  threshold: 0.6  # Minimum confidence for FAQ matching
  max_suggestions: 3
```

## Testing

```bash
cd agent-chat-qa
pytest tests/
```

Example test cases:
- FAQ matching accuracy
- LLM response quality  
- Intent processing logic
- Error handling scenarios

## Contributing

1. Fork the repository
2. Add new algorithm Q&As to the FAQ database
3. Improve LLM prompts for better accuracy
4. Add test cases for new functionality

## License

MIT License

## Troubleshooting

### Common Issues

1. **No OpenAI API Key**: FAQ matching will still work, but LLM fallback disabled
2. **Low FAQ Match Rate**: Add more keywords to existing Q&As or create new entries
3. **Poor LLM Responses**: Adjust temperature or improve system prompts

### Debug Mode

Enable detailed logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### FAQ Database Management

Monitor FAQ hit rates and add frequently asked questions to improve performance.