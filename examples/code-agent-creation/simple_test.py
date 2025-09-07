#!/usr/bin/env python3

"""
简单的 C++ 代码测试功能验证
"""

import subprocess
import tempfile
import os
import shutil

def test_cpp_code(code_name, code_content, test_input, expected_output):
    """测试 C++ 代码"""
    temp_dir = tempfile.mkdtemp()
    cpp_file = os.path.join(temp_dir, f"{code_name}.cpp")
    exe_file = os.path.join(temp_dir, code_name)
    
    try:
        # 写入代码文件
        with open(cpp_file, 'w', encoding='utf-8') as f:
            f.write(code_content)
        
        # 编译代码
        compile_cmd = ["g++", "-std=c++17", "-o", exe_file, cpp_file]
        compile_result = subprocess.run(
            compile_cmd, 
            capture_output=True, 
            text=True, 
            timeout=30
        )
        
        if compile_result.returncode != 0:
            return {
                'success': False,
                'error': f"编译错误: {compile_result.stderr}",
                'type': 'compile_error'
            }
        
        # 运行程序
        run_result = subprocess.run(
            [exe_file],
            input=test_input,
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if run_result.returncode != 0:
            return {
                'success': False,
                'error': f"运行错误: {run_result.stderr}",
                'type': 'runtime_error'
            }
        
        actual_output = run_result.stdout.strip()
        expected = expected_output.strip()
        
        if actual_output == expected:
            return {
                'success': True,
                'message': '测试通过',
                'actual_output': actual_output
            }
        else:
            return {
                'success': False,
                'error': f'输出不匹配',
                'type': 'output_mismatch',
                'expected': expected,
                'actual': actual_output
            }
            
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'error': '程序执行超时',
            'type': 'timeout'
        }
    except Exception as e:
        return {
            'success': False,
            'error': f'执行异常: {str(e)}',
            'type': 'exception'
        }
    finally:
        # 清理临时文件
        try:
            shutil.rmtree(temp_dir)
        except:
            pass

def main():
    print("=== C++ 代码测试验证 ===")
    
    # 读取现有的代码（已知有问题）
    code_name = "test-towers"
    
    with open("minimum-towers-cubes/minimum-towers-cubes.cpp", "r") as f:
        code_content = f.read()
    
    # 测试输入和预期输出
    test_input = "5\n2 3 4 5 1"
    expected_output = "2"
    
    print(f"代码名称: {code_name}")
    print(f"测试输入: {repr(test_input)}")
    print(f"预期输出: {repr(expected_output)}")
    
    # 运行测试
    result = test_cpp_code(code_name, code_content, test_input, expected_output)
    
    print(f"\n测试结果:")
    print(f"成功: {result['success']}")
    
    if result['success']:
        print(f"✅ 测试通过！")
        print(f"实际输出: {repr(result['actual_output'])}")
    else:
        print(f"❌ 测试失败")
        print(f"错误类型: {result.get('type', 'unknown')}")
        print(f"错误信息: {result['error']}")
        
        if result.get('type') == 'output_mismatch':
            print(f"预期输出: {repr(result['expected'])}")
            print(f"实际输出: {repr(result['actual'])}")
            
            # 生成反馈信息
            feedback = f"""代码测试未通过，测试结果分析：

测试样例:
  输入: {repr(test_input)}
  预期输出: {repr(result['expected'])}
  实际输出: {repr(result['actual'])}
  错误: output_mismatch

请根据以上测试结果修正代码逻辑。当前代码输出 {repr(result['actual'])}，但应该输出 {repr(result['expected'])}。
请检查算法逻辑，确保正确处理立方体塔的建造问题。"""
            
            print(f"\n生成的反馈信息:")
            print("=" * 40)
            print(feedback)
            print("=" * 40)
    
    print(f"\n我的 agent-code-run 节点会:")
    if result['success']:
        print("✅ 检测到测试通过，结束流程")
    else:
        print("❌ 检测到测试失败")
        print("🔄 生成反馈信息")
        print("🔄 调用代码生成器重新生成代码")
        print("🔄 最多重试3次直到测试通过")

if __name__ == "__main__":
    main()