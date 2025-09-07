#!/usr/bin/env python3

"""
测试 agent-code-run 节点的功能
"""

import json
import sys
import os

# 添加 agent_code_run 模块路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'agent-hub', 'agent-code-run'))

from agent_code_run.main import CodeRunner, TestResult

def test_code_runner():
    """测试 CodeRunner 功能"""
    print("=== 测试 CodeRunner ===")
    
    # 使用现有的错误代码来测试
    code_name = "test-towers"
    with open("minimum-towers-cubes/minimum-towers-cubes.cpp", "r") as f:
        code_content = f.read()
    
    # 样例数据
    samples = [
        {
            "sample_name": "sample_1",
            "input": "5\n2 3 4 5 1",
            "output": "2"  # 预期输出是 2
        }
    ]
    
    print(f"代码名称: {code_name}")
    print(f"测试样例数: {len(samples)}")
    print(f"预期输出: {samples[0]['output']}")
    
    # 运行测试
    runner = CodeRunner(code_name, code_content, samples)
    try:
        result = runner.run_tests()
        print(f"\n测试结果:")
        print(f"- 总测试数: {result.total_tests}")
        print(f"- 通过测试数: {result.passed_tests}")
        print(f"- 测试通过: {result.test_passed}")
        
        if result.compile_error:
            print(f"- 编译错误: {result.compile_error}")
        
        if result.failed_tests:
            print(f"- 失败测试:")
            for failed in result.failed_tests:
                print(f"  * {failed['sample_name']}: {failed['error']}")
                if failed.get('actual_output'):
                    print(f"    预期: {repr(failed['expected_output'])}")
                    print(f"    实际: {repr(failed['actual_output'])}")
        
        if result.run_feedback:
            print(f"\n反馈信息:")
            print(result.run_feedback)
            
    finally:
        runner.cleanup()
    
    return result

def create_mock_agent_data():
    """创建模拟的 agent 数据"""
    return {
        "code_name": "test-problem",
        "creation_time": "2023-09-04T20:30:00Z",
        "llm_generated_code": """/*
思考过程:
1. 样例分析: 输入 [2,3,4,5,1]，需要建造最小数量的塔
2. 问题分析: 贪心算法问题
3. 算法选择: 错误的算法实现（故意的）
4. 复杂度: 时间 O(n)，空间 O(n)
5. 关键实现: 简单计数
*/

#include <iostream>
#include <vector>
using namespace std;

void fast_io() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
}

int solve() {
    int n;
    cin >> n;
    vector<int> cubes(n);
    for (int i = 0; i < n; i++) {
        cin >> cubes[i];
    }
    
    // 错误的实现：简单返回数组长度
    return n;
}

int main() {
    fast_io();
    
    int t = 1;
    while (t--) {
        int result = solve();
        cout << result << "\\n";
    }
    
    return 0;
}""",
        "description": "测试代码生成",
        "agent_sample": {
            "code_name": "test-problem",
            "sample_num": 1,
            "samples": [
                {
                    "sample_name": "sample_1",
                    "input": "5\\n2 3 4 5 1",
                    "output": "2"
                }
            ]
        }
    }

def test_error_detection():
    """测试错误检测功能"""
    print("\n=== 测试错误检测功能 ===")
    
    mock_data = create_mock_agent_data()
    
    code_name = mock_data["code_name"]
    code_content = mock_data["llm_generated_code"]
    samples = mock_data["agent_sample"]["samples"]
    
    print(f"使用错误的代码测试: {code_name}")
    
    # 运行测试
    runner = CodeRunner(code_name, code_content, samples)
    try:
        result = runner.run_tests()
        print(f"\n检测结果:")
        print(f"- 测试通过: {result.test_passed}")
        print(f"- 通过/总数: {result.passed_tests}/{result.total_tests}")
        
        if not result.test_passed:
            print("✓ 成功检测到代码错误")
            if result.run_feedback:
                print(f"✓ 生成了反馈信息 ({len(result.run_feedback)} 字符)")
                print(f"反馈内容预览: {result.run_feedback[:200]}...")
        else:
            print("✗ 未能检测到代码错误")
    finally:
        runner.cleanup()

if __name__ == "__main__":
    print("Agent Code Run 功能测试")
    print("=" * 40)
    
    # 测试1: 使用现有错误代码
    test_code_runner()
    
    # 测试2: 使用模拟错误数据
    test_error_detection()
    
    print("\n测试完成!")