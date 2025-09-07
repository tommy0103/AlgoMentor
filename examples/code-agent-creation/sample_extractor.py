#!/usr/bin/env python3
"""
样例提取工具 - 使用模式匹配和精确提取
"""

import re
from typing import List, Dict, Tuple, Optional

class SampleExtractor:
    def __init__(self):
        # 常见的输入输出标记模式
        self.input_patterns = [
            r"输入[：:\s]*(.+?)(?=输出|$)",
            r"Input[：:\s]*(.+?)(?=Output|$)", 
            r"示例输入[：:\s]*(.+?)(?=示例输出|输出|$)",
            r"例[：:\s]*(.+?)(?=输出|结果|$)",
        ]
        
        self.output_patterns = [
            r"输出[：:\s]*(.+?)(?=\n\n|输入|示例|$)",
            r"Output[：:\s]*(.+?)(?=\n\n|Input|Example|$)",
            r"示例输出[：:\s]*(.+?)(?=\n\n|示例输入|输入|$)", 
            r"结果[：:\s]*(.+?)(?=\n\n|示例|输入|$)",
        ]

    def find_exact_samples(self, problem_text: str) -> List[Dict[str, str]]:
        """
        从题目文本中提取精确的样例，保持原始格式
        """
        samples = []
        
        # 方法1：查找成对的输入输出
        paired_samples = self._find_paired_io(problem_text)
        samples.extend(paired_samples)
        
        # 方法2：查找代码块中的样例
        code_block_samples = self._find_code_block_samples(problem_text)
        samples.extend(code_block_samples)
        
        # 方法3：查找表格形式的样例
        table_samples = self._find_table_samples(problem_text)
        samples.extend(table_samples)
        
        return self._deduplicate_samples(samples)

    def _find_paired_io(self, text: str) -> List[Dict[str, str]]:
        """查找成对的输入输出"""
        samples = []
        
        # 查找输入输出成对出现的模式
        paired_pattern = r'(?:输入|Input)[：:\s]*(.+?)(?:\n|$).*?(?:输出|Output)[：:\s]*(.+?)(?:\n|$)'
        
        matches = re.finditer(paired_pattern, text, re.DOTALL | re.IGNORECASE)
        
        for i, match in enumerate(matches):
            input_text = match.group(1).strip()
            output_text = match.group(2).strip()
            
            # 提取原始文本位置，保持格式
            input_start = match.start(1)
            input_end = match.end(1) 
            output_start = match.start(2)
            output_end = match.end(2)
            
            # 从原文中提取，保持所有格式
            original_input = text[input_start:input_end]
            original_output = text[output_start:output_end]
            
            samples.append({
                'sample_code_name': f'sample_{i+1}',
                'input': original_input,
                'output': original_output
            })
            
        return samples

    def _find_code_block_samples(self, text: str) -> List[Dict[str, str]]:
        """查找代码块中的样例"""
        samples = []
        
        # 查找代码块
        code_blocks = re.finditer(r'```(?:\w+)?\n(.*?)\n```', text, re.DOTALL)
        
        for i, block in enumerate(code_blocks):
            content = block.group(1)
            
            # 在代码块中查找输入输出
            lines = content.split('\n')
            input_lines = []
            output_lines = []
            mode = None
            
            for line in lines:
                if any(keyword in line.lower() for keyword in ['input', '输入']):
                    mode = 'input'
                    continue
                elif any(keyword in line.lower() for keyword in ['output', '输出']):
                    mode = 'output'  
                    continue
                    
                if mode == 'input' and line.strip():
                    input_lines.append(line)
                elif mode == 'output' and line.strip():
                    output_lines.append(line)
            
            if input_lines and output_lines:
                samples.append({
                    'sample_code_name': f'code_block_{i+1}',
                    'input': '\n'.join(input_lines),
                    'output': '\n'.join(output_lines)
                })
                
        return samples

    def _find_table_samples(self, text: str) -> List[Dict[str, str]]:
        """查找表格形式的样例"""
        samples = []
        
        # 查找表格（简单的 | 分隔格式）
        table_pattern = r'\|.*输入.*\|.*输出.*\|.*\n(?:\|.*\|.*\|.*\n)+'
        
        tables = re.finditer(table_pattern, text, re.MULTILINE | re.IGNORECASE)
        
        for table in tables:
            table_text = table.group(0)
            lines = table_text.strip().split('\n')
            
            for i, line in enumerate(lines[1:]):  # 跳过表头
                if '|' in line:
                    parts = [part.strip() for part in line.split('|')]
                    if len(parts) >= 3:  # 至少有输入输出列
                        input_text = parts[1] 
                        output_text = parts[2]
                        
                        samples.append({
                            'sample_code_name': f'table_sample_{i+1}',
                            'input': input_text,
                            'output': output_text
                        })
                        
        return samples

    def _deduplicate_samples(self, samples: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """去重样例"""
        seen = set()
        unique_samples = []
        
        for sample in samples:
            key = (sample['input'], sample['output'])
            if key not in seen:
                seen.add(key)
                unique_samples.append(sample)
                
        return unique_samples

# 使用示例
if __name__ == "__main__":
    extractor = SampleExtractor()
    
    # 测试文本
    test_text = """
    这是一个字符串解码问题。
    
    示例 1:
    输入: 3[a]2[bc]
    输出: aaabcbc
    
    示例 2: 
    输入: 3[a2[bc]]
    输出: abcbcabcbcabcbc
    
    解释: 需要处理嵌套的方括号编码格式
    """
    
    samples = extractor.find_exact_samples(test_text)
    
    for sample in samples:
        print(f"样例: {sample['sample_code_name']}")
        print(f"输入: {repr(sample['input'])}")  # repr 显示精确格式
        print(f"输出: {repr(sample['output'])}")
        print()