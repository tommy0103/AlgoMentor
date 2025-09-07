"""
Agent Chat QA

An algorithm-focused chat QA agent that provides answers to algorithm and data structure questions.
Uses a hybrid approach combining FAQ matching and LLM intelligence for accurate responses.

Features:
- Algorithm concept explanations
- Code implementation examples  
- Complexity analysis
- Algorithm comparisons
- Fast FAQ matching for common questions
"""

__version__ = "0.1.0"

import os

# Get the directory path of this package
agent_config_dir_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), )