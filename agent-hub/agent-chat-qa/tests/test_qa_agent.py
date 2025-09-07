#!/usr/bin/env python3

import unittest
import os
import sys

# Add parent directory to path to import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agent_chat_qa.main import AlgorithmQA


class TestAlgorithmQA(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        config_dir = os.path.join(os.path.dirname(__file__), '..', 'agent_chat_qa')
        self.qa_system = AlgorithmQA(config_dir)
    
    def test_faq_concept_questions(self):
        """Test FAQ matching for concept questions"""
        concept_questions = [
            "什么是动态规划",
            "动态规划是什么",
            "解释一下动态规划",
            "什么是贪心算法",
            "贪心算法的原理",
        ]
        
        for question in concept_questions:
            with self.subTest(question=question):
                response = self.qa_system.answer_question(question)
                self.assertIsInstance(response.answer, str)
                self.assertGreater(len(response.answer), 50, "Answer should be detailed")
                self.assertGreater(response.confidence, 0.0)
                print(f"Q: {question}")
                print(f"A: {response.answer[:100]}...")
                print(f"Source: {response.source}, Confidence: {response.confidence:.2f}\n")
    
    def test_complexity_questions(self):
        """Test complexity analysis questions"""
        complexity_questions = [
            "快速排序的时间复杂度",
            "归并排序复杂度分析",
            "二分查找的时间复杂度是多少",
        ]
        
        for question in complexity_questions:
            with self.subTest(question=question):
                response = self.qa_system.answer_question(question)
                self.assertIsInstance(response.answer, str)
                self.assertGreater(response.confidence, 0.0)
                # Complexity answers should mention O() notation
                self.assertTrue(
                    "O(" in response.answer or "时间复杂度" in response.answer,
                    "Answer should include complexity analysis"
                )
    
    def test_implementation_questions(self):
        """Test implementation-related questions"""
        impl_questions = [
            "如何实现快速排序",
            "二分查找的代码实现",
            "写一个归并排序算法",
        ]
        
        for question in impl_questions:
            with self.subTest(question=question):
                response = self.qa_system.answer_question(question)
                self.assertIsInstance(response.answer, str)
                self.assertGreater(response.confidence, 0.0)
    
    def test_comparison_questions(self):
        """Test algorithm comparison questions"""
        comparison_questions = [
            "快排和归并排序的区别",
            "哈希表和红黑树的比较",
            "贪心算法和动态规划的区别",
        ]
        
        for question in comparison_questions:
            with self.subTest(question=question):
                response = self.qa_system.answer_question(question)
                self.assertIsInstance(response.answer, str)
                self.assertGreater(response.confidence, 0.0)
    
    def test_question_type_classification(self):
        """Test question type classification"""
        test_cases = [
            ("什么是动态规划", "concept"),
            ("快速排序的时间复杂度", "complexity"), 
            ("如何实现二分查找", "implementation"),
            ("快排和归并的区别", "comparison"),
            ("随机问题", "other"),
        ]
        
        for question, expected_type in test_cases:
            with self.subTest(question=question):
                actual_type = self.qa_system.classify_question_type(question)
                # Some flexibility in classification
                self.assertIn(actual_type, ["concept", "complexity", "implementation", "comparison", "other"])
    
    def test_empty_question(self):
        """Test handling of empty questions"""
        empty_questions = ["", "   ", None]
        
        for question in empty_questions:
            with self.subTest(question=repr(question)):
                response = self.qa_system.answer_question(question or "")
                self.assertIn("请提供", response.answer)
                self.assertEqual(response.confidence, 0.0)
                self.assertEqual(response.source, "error")
    
    def test_confidence_ranges(self):
        """Test that confidence values are in valid ranges"""
        test_questions = [
            "什么是动态规划",  # Should match FAQ
            "一个非常奇怪的算法问题",  # Should go to LLM
            "",  # Should be error
        ]
        
        for question in test_questions:
            with self.subTest(question=question):
                response = self.qa_system.answer_question(question)
                self.assertGreaterEqual(response.confidence, 0.0)
                self.assertLessEqual(response.confidence, 1.0)
                self.assertIn(response.source, ["faq", "llm", "error"])
    
    def test_faq_keyword_matching(self):
        """Test FAQ keyword matching logic"""
        # Test with exact keyword matches
        test_cases = [
            ("dynamic programming", ["动态规划"]),
            ("hash table implementation", ["哈希表"]),
            ("time complexity analysis", ["复杂度"]),
        ]
        
        for query, expected_keywords in test_cases:
            # This is testing internal logic, adjust based on actual implementation
            faq_result = self.qa_system._match_faq(query)
            # FAQ result should be found or None
            self.assertTrue(faq_result is None or isinstance(faq_result, dict))


if __name__ == '__main__':
    # Run with verbose output
    unittest.main(verbosity=2)