"""
Agent Chat Classifier

A hybrid chat classifier agent that routes user conversations to different branches:
- debug: For debugging and troubleshooting queries
- code-generator: For code generation requests  
- qa: For general questions and explanations

Uses a combination of keyword matching and LLM intelligence for accurate classification.
"""

__version__ = "0.1.0"

import os

# Get the directory path of this package
agent_config_dir_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), )