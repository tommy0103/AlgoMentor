#!/usr/bin/env python3

import unittest
import os
import sys

# Add parent directory to path to import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agent_chat_classifier.main import ChatClassifier


class TestChatClassifier(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        config_dir = os.path.join(os.path.dirname(__file__), '..', 'agent_chat_classifier')
        self.classifier = ChatClassifier(config_dir)
    
    def test_debug_classification(self):
        """Test debug-related queries"""
        debug_queries = [
            "Debug this error",
            "Fix this bug",
            "Why is my code not working?",
            "调试这个问题",
            "修复这个错误",
        ]
        
        for query in debug_queries:
            with self.subTest(query=query):
                category, confidence, method = self.classifier.classify_message(query)
                self.assertEqual(category, "debug", f"Query '{query}' should be classified as debug")
                self.assertGreater(confidence, 0.0)
    
    def test_code_generator_classification(self):
        """Test code generation related queries"""
        code_gen_queries = [
            "Generate a Python function",
            "Write code for sorting",
            "Create an application",
            "生成代码",
            "编写一个函数",
        ]
        
        for query in code_gen_queries:
            with self.subTest(query=query):
                category, confidence, method = self.classifier.classify_message(query)
                self.assertEqual(category, "code-generator", f"Query '{query}' should be classified as code-generator")
                self.assertGreater(confidence, 0.0)
    
    def test_qa_classification(self):
        """Test Q&A related queries"""
        qa_queries = [
            "What is Python?",
            "Explain machine learning",
            "How does this work?",
            "什么是人工智能?",
            "解释一下这个概念",
        ]
        
        for query in qa_queries:
            with self.subTest(query=query):
                category, confidence, method = self.classifier.classify_message(query)
                self.assertEqual(category, "qa", f"Query '{query}' should be classified as qa")
                self.assertGreater(confidence, 0.0)
    
    def test_empty_message(self):
        """Test empty message handling"""
        category, confidence, method = self.classifier.classify_message("")
        self.assertIn(category, ["debug", "code-generator", "qa"])
        self.assertGreaterEqual(confidence, 0.0)
    
    def test_ambiguous_message(self):
        """Test ambiguous message handling"""
        ambiguous_queries = [
            "Hello",
            "Thanks",
            "OK",
        ]
        
        for query in ambiguous_queries:
            with self.subTest(query=query):
                category, confidence, method = self.classifier.classify_message(query)
                # Should default to qa or have low confidence
                self.assertIn(category, ["debug", "code-generator", "qa"])
                # For ambiguous queries, confidence might be low
                self.assertGreaterEqual(confidence, 0.0)
    
    def test_confidence_values(self):
        """Test that confidence values are within valid range"""
        test_queries = [
            "Debug this error",
            "Generate code",  
            "What is this?",
            "Random text here",
        ]
        
        for query in test_queries:
            with self.subTest(query=query):
                category, confidence, method = self.classifier.classify_message(query)
                self.assertGreaterEqual(confidence, 0.0, "Confidence should be >= 0")
                self.assertLessEqual(confidence, 1.0, "Confidence should be <= 1")
    
    def test_method_types(self):
        """Test that classification methods are valid"""
        valid_methods = ["keyword_match", "pattern_match", "llm_analysis", "default"]
        
        test_queries = [
            "Debug this error",  # Should match keyword
            "Generate code",     # Should match keyword
            "What is this?",     # Should match keyword or default
        ]
        
        for query in test_queries:
            with self.subTest(query=query):
                category, confidence, method = self.classifier.classify_message(query)
                self.assertIn(method, valid_methods, f"Method '{method}' should be one of {valid_methods}")


if __name__ == '__main__':
    unittest.main()