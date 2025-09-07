#!/usr/bin/env python3

import json
import os
import logging
from datetime import datetime
from typing import Dict, Any, Optional

from mofa.agent_build.base.base_agent import MofaAgent, run_agent

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResponseFormatter:
    """
    响应格式化器 - 将各种结构化数据转换为用户友好的文本格式
    """
    
    def format_response(self, data: Dict[str, Any], source_type: str = 'unknown') -> str:
        """
        格式化响应数据
        
        Args:
            data: 输入的结构化数据
            source_type: 数据来源类型 ('qa', 'code_run', 'unknown')
            
        Returns:
            格式化后的文本字符串
        """
        if not isinstance(data, dict):
            return str(data)
        
        # 检查是否为未使用的分支
        if data.get('used') is False:
            return "## ⚠️ 分支未处理\n\n该分支未被处理，请检查问题分类或重新提问。"
        
        # 根据数据结构判断类型并格式化
        if self._is_qa_response(data):
            return self._format_qa_response(data)
        elif self._is_code_run_response(data):
            return self._format_code_run_response(data)
        else:
            return self._format_generic_response(data)
    
    def _is_qa_response(self, data: Dict[str, Any]) -> bool:
        """判断是否为QA响应"""
        return 'answer' in data and 'source' in data and 'confidence' in data
    
    def _is_code_run_response(self, data: Dict[str, Any]) -> bool:
        """判断是否为代码运行响应"""
        return 'status' in data and ('final_code' in data or 'test_result' in data)
    
    def _format_qa_response(self, data: Dict[str, Any]) -> str:
        """格式化QA响应为Markdown格式"""
        answer = data.get('answer', '无回答')
        source = data.get('source', 'unknown')
        confidence = data.get('confidence', 0.0)
        question_type = data.get('question_type', 'other')
        
        # 根据来源添加标识
        if source == 'faq':
            header = "## 📚 知识库回答"
        elif source == 'llm':
            header = "## 🤖 AI智能回答"
        elif source == 'error':
            header = "## ⚠️ 处理错误"
        else:
            header = "## 💬 回答"
        
        # 构建主要回答
        result = f"{header}\n\n{answer}"
        
        # 添加置信度和类型信息
        if confidence < 0.5:
            result += "\n\n> ⚠️ **注意**: 该回答置信度较低，建议查阅更多资料或重新提问。"
        elif confidence > 0.9 and source == 'faq':
            result += "\n\n> ✅ **提示**: 该回答来自专业知识库，准确度较高。"
        
        # 添加问题类型提示
        if question_type == 'implementation' and source == 'llm':
            result += "\n\n> 💡 **提示**: 代码示例仅供参考，请根据具体需求进行调整。"
        elif question_type == 'complexity':
            result += "\n\n> 📊 **建议**: 如需更详细的复杂度分析，请提供具体的数据规模或使用场景。"
        
        return result
    
    def _format_code_run_response(self, data: Dict[str, Any]) -> str:
        """格式化代码运行响应为Markdown格式"""
        status = data.get('status', 'unknown')
        message = data.get('message', '')
        
        if status == 'success':
            # 成功情况
            final_code = data.get('final_code', '')
            attempt_count = data.get('attempt_count', 1)
            test_result = data.get('test_result', {})
            thought = data.get('thought', '')
            
            result = "## ✅ 代码执行成功！\n\n"
            result += f"**执行信息**: {message}\n\n"
            result += f"{thought}\n\n"
            
            if attempt_count > 1:
                result += f"**尝试次数**: {attempt_count} 次\n\n"
            
            if final_code:
                result += "### 💻 最终代码\n\n"
                result += f"```C++\n{final_code}\n```\n\n"
            
            # 如果有测试结果的详细信息
            if isinstance(test_result, dict) and test_result:
                result += "### 📊 测试结果\n\n"
                if test_result.get('passed_tests'):
                    result += f"- **通过测试用例**: {test_result.get('passed_tests', 0)} 个\n"
                result += "\n"
            
            result += "> 🎉 **恭喜！你的代码已成功通过所有测试！**"
            
        elif status == 'error':
            # 错误情况
            result = "## ❌ 代码执行失败\n\n"
            result += f"**错误信息**: {message}\n\n"
            
            test_result = data.get('test_result', {})
            if isinstance(test_result, dict) and test_result:
                result += "### 🔍 详细信息\n\n"
                if test_result.get('run_feedback'):
                    result += f"**错误详情**: {test_result.get('run_feedback')}\n\n"
                if test_result.get('failed_tests'):
                    # result += f"**失败测试用例**: {test_result.get('failed_test_case')}\n\n"
                    failed_tests = json.loads(test_result.get('failed_tests'))
                    for test in failed_tests:
                        result += f"- 测试用例: ```{test.get('input', '未知')}```，错误信息: {test.get('error', '无')}\n\n"
                        result += f"  期望输出: ```{test.get('expected_output', '未知')}```，实际输出：```{test.get('actual_output', '未知')}```\n\n"
                    
            
            result += "> 💡 **建议**: 请检查代码逻辑、语法错误或测试用例是否正确。"
            
        else:
            # 未知状态
            result = "## ❓ 代码执行状态未知\n\n"
            if message:
                result += f"**信息**: {message}\n\n"
            result += "> ⚠️ **提示**: 请检查代码执行环境或重试。"
        
        return result
    
    def _format_generic_response(self, data: Dict[str, Any]) -> str:
        """格式化通用响应为Markdown格式"""
        # 尝试找到主要的文本内容
        text_fields = ['message', 'content', 'text', 'result', 'output']
        main_text = None
        
        for field in text_fields:
            if field in data and data[field]:
                main_text = str(data[field])
                break
        
        if main_text:
            return f"## 📝 响应内容\n\n{main_text}"
        else:
            # 如果没有找到明显的文本字段，格式化整个JSON
            try:
                formatted_json = json.dumps(data, ensure_ascii=False, indent=2)
                return f"## 📋 结构化响应\n\n```json\n{formatted_json}\n```"
            except (TypeError, ValueError):
                return f"## 📄 响应数据\n\n{str(data)}"


@run_agent
def run(agent: MofaAgent):
    """
    主运行函数 - 接收各种响应数据并格式化为用户友好的文本
    """
    logger.info("Chat Dispatcher Agent started")
    
    # 接收输入参数 - 接收所有可能的分支输出
    receive_data = agent.receive_parameters(['qa_result', 'run_result'])
    
    formatter = ResponseFormatter()
    
    # 检查QA结果
    qa_result = receive_data.get('qa_result')
    code_run_result = receive_data.get('run_result')
    
    formatted_response = ""
    
    # 处理QA结果
    if qa_result:
        try:
            if isinstance(qa_result, str):
                qa_data = json.loads(qa_result)
            else:
                qa_data = qa_result
                
            if qa_data.get('used') is not False:  # 如果被使用了
                formatted_response = formatter.format_response(qa_data, 'qa')
                logger.info("Formatted QA response")
            else:
                logger.info("QA branch was not used")
        except (json.JSONDecodeError, TypeError) as e:
            logger.error(f"Error parsing QA result: {e}")
            formatted_response = f"解析QA结果时出错: {str(e)}"
    
    # 处理代码运行结果（如果QA没有处理）
    if not formatted_response and code_run_result:
        try:
            if isinstance(code_run_result, str):
                code_data = json.loads(code_run_result)
            else:
                code_data = code_run_result
                
            if code_data.get('used') is not False:  # 如果被使用了
                formatted_response = formatter.format_response(code_data, 'code_run')
                logger.info("Formatted code run response")
            else:
                logger.info("Code run branch was not used")
        except (json.JSONDecodeError, TypeError) as e:
            logger.error(f"Error parsing code run result: {e}")
            formatted_response = f"解析代码运行结果时出错: {str(e)}"
    
    # 如果两个分支都没有有效输出
    if not formatted_response:
        formatted_response = "## 🤔 未找到有效响应\n\n没有找到有效的响应数据，请检查问题分类或重新提问。"
        logger.warning("No valid response found from any branch")
    
    # 添加时间戳（Markdown格式）
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    final_response = f"{formatted_response}\n\n---\n*响应时间: {timestamp}*"
    
    # 输出纯字符串格式（不再包装为JSON）
    agent.send_output(agent_output_name='dispatcher_result', agent_result=final_response)
    
    # 调试输出
    print(f"Formatted response length: {len(final_response)}")
    print(f"Response preview: {final_response[:100]}...")


def main():
    """入口函数"""
    agent = MofaAgent(agent_name='agent_chat_dispatcher')
    run(agent=agent)


if __name__ == "__main__":
    main()
