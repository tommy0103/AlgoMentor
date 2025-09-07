#!/usr/bin/env python3

import os
import json
import yaml
import logging
import difflib
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from mofa.utils.ai.conn import structor_llm
from mofa.agent_build.base.base_agent import MofaAgent, run_agent
from mofa.utils.files.read import read_yaml
from mofa.kernel.base import MemoryAgent

from agent_chat_qa import agent_config_dir_path

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QAResponse(BaseModel):
    """QA响应的标准格式"""
    answer: str = Field(..., description="The detailed answer to the user's question")
    confidence: float = Field(..., description="Confidence score of the answer (0-1)")
    source: str = Field(..., description="Source of the answer: 'faq' or 'llm'")


class AlgorithmQA:
    """
    算法问答系统
    结合FAQ匹配和LLM智能分析，专门处理算法和数据结构相关问题
    """
    
    def __init__(self, config_dir: str):
        self.config_dir = config_dir
        self.faq_db = self._load_faq_database()
        self.agent_config = self._load_agent_config()
        
    def _load_faq_database(self) -> Dict:
        """加载算法FAQ数据库"""
        try:
            faq_path = os.path.join(self.config_dir, "algorithm_faq.yaml")
            with open(faq_path, 'r', encoding='utf-8') as file:
                return yaml.safe_load(file)
        except Exception as e:
            logger.error(f"Failed to load FAQ database: {e}")
            return self._get_default_faq()
    
    def _load_agent_config(self) -> Dict:
        """加载agent配置"""
        try:
            config_path = os.path.join(self.config_dir, "configs", "agent.yml")
            return read_yaml(config_path)
        except Exception as e:
            logger.error(f"Failed to load agent config: {e}")
            return self._get_default_config()
    
    def answer_question(self, query: str) -> QAResponse:
        """
        回答用户问题
        
        Args:
            query: 用户的问题
            
        Returns:
            QAResponse: 包含答案、置信度和来源的响应对象
        """
        if not query or not query.strip():
            return QAResponse(
                answer="请提供一个具体的算法问题。",
                confidence=0.0,
                source="error"
            )
        
        query = query.strip()
        
        # 第一层：FAQ快速匹配
        faq_result = self._match_faq(query)
        if faq_result:
            logger.info(f"FAQ match found for: {query[:50]}...")
            return QAResponse(
                answer=faq_result['answer'],
                confidence=faq_result['confidence'],
                source="faq"
            )
        
        # 第二层：LLM智能问答
        try:
            llm_answer = self._llm_answer(query)
            logger.info(f"LLM answer generated for: {query[:50]}...")
            return QAResponse(
                answer=llm_answer,
                confidence=0.8,  # LLM回答的标准置信度
                source="llm"
            )
        except Exception as e:
            logger.error(f"LLM answer failed: {e}")
            return QAResponse(
                answer=f"抱歉，我无法回答这个问题。请尝试重新表述或查阅相关算法资料。错误信息：{str(e)}",
                confidence=0.1,
                source="error"
            )
    
    def _match_faq(self, query: str) -> Optional[Dict]:
        """
        在FAQ数据库中匹配问题
        
        Args:
            query: 用户问题
            
        Returns:
            匹配结果字典，包含答案和置信度，如果没有匹配则返回None
        """
        query_lower = query.lower()
        best_match = None
        best_score = 0.0
        threshold = self.faq_db.get('matching', {}).get('threshold', 0.6)
        
        # 遍历所有FAQ类别
        for category_name, category_data in self.faq_db.items():
            if category_name in ['question_types', 'matching']:
                continue
                
            if isinstance(category_data, dict):
                for question, qa_data in category_data.items():
                    if isinstance(qa_data, dict) and 'keywords' in qa_data:
                        # 检查关键词匹配
                        keyword_score = self._calculate_keyword_match_score(
                            query_lower, qa_data['keywords']
                        )
                        
                        # 检查问题标题的相似度
                        title_score = self._calculate_similarity(query_lower, question.lower())
                        
                        # 综合得分
                        total_score = max(keyword_score, title_score * 0.8)
                        
                        if total_score > best_score and total_score >= threshold:
                            best_score = total_score
                            best_match = {
                                'answer': qa_data['answer'],
                                'confidence': min(total_score, 0.95),  # 最高95%置信度
                                'question': question
                            }
        
        return best_match
    
    def _calculate_keyword_match_score(self, query: str, keywords: List[str]) -> float:
        """计算关键词匹配分数"""
        if not keywords:
            return 0.0
            
        matches = 0
        for keyword in keywords:
            if keyword.lower() in query:
                matches += 1
        
        return matches / len(keywords) if keywords else 0.0
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算两个文本的相似度"""
        return difflib.SequenceMatcher(None, text1, text2).ratio()
    
    def _llm_answer(self, query: str) -> str:
        """使用LLM回答问题"""
        
        def generate_qa_response(user_query: str, env_file_path: str, response_model: Any) -> Any:
            """使用mofa的structor_llm生成回答"""
            sys_prompt = self.agent_config.get('agent', {}).get('prompt', '')
            
            # 格式化系统提示词
            formatted_prompt = sys_prompt.format(user_query=user_query)
            
            messages = [
                {
                    "role": "system",
                    "content": formatted_prompt
                },
                {
                    "role": "user", 
                    "content": user_query
                }
            ]
            
            response = structor_llm(
                env_file=env_file_path, 
                messages=messages, 
                prompt=user_query,
                response_model=response_model
            )
            return response
        
        # 环境文件路径
        env_file_path = os.path.join(self.config_dir, '.env.secret')
        
        # 调试信息
        # print(f"DEBUG agent-chat-qa:")
        # print(f"  config_dir: {self.config_dir}")
        # print(f"  env_file_path: {env_file_path}")
        # print(f"  env_file_exists: {os.path.exists(env_file_path)}")
        # print(f"  current_working_dir: {os.getcwd()}")
        if os.path.exists(env_file_path):
            with open(env_file_path, 'r') as f:
                content = f.read()
                print(f"  env_file_content preview: {content[:200]}...")
        
        # 调用LLM生成回答
        result = generate_qa_response(
            user_query=query,
            env_file_path=env_file_path,
            response_model=QAResponse
        )
        
        return result.answer
    
    def answer_question_with_memory(self, query: str, memories: List[Any]) -> QAResponse:
        """
        带记忆的问答方法
        
        Args:
            query: 用户的问题
            memories: 相关的历史记忆
            
        Returns:
            QAResponse: 包含答案、置信度和来源的响应对象
        """

        def generate_qa_response(user_query: str, env_file_path: str, response_model: Any) -> Any:
            """使用mofa的structor_llm生成回答"""
            sys_prompt = self.agent_config.get('agent', {}).get('prompt', '')
            
            # 格式化系统提示词
            formatted_prompt = sys_prompt.format(user_query=user_query)
            
            messages = [
                {
                    "role": "system",
                    "content": formatted_prompt
                },
                {
                    "role": "user", 
                    "content": user_query
                }
            ]
            
            response = structor_llm(
                env_file=env_file_path, 
                messages=messages, 
                prompt=user_query,
                response_model=response_model
            )
            return response

        if not query or not query.strip():
            return QAResponse(
                answer="请提供一个具体的算法问题。",
                confidence=0.0,
                source="error"
            )
        
        query = query.strip()
        
        # 第一层：FAQ快速匹配
        # faq_result = self._match_faq(query)
        # if faq_result[1] >= 0.8:  # 高置信度FAQ匹配
        #     return QAResponse(
        #         answer=faq_result[0],
        #         confidence=faq_result[1],
        #         source="faq"
        #     )
        
        # 第二层：LLM智能分析（结合记忆）
        try:
            # # 准备记忆上下文
            # memory_context = ""
            # if memories:
            #     memory_texts = []
            #     for mem in memories:
            #         if isinstance(mem, dict) and 'memory' in mem:
            #             memory_texts.append(mem['memory'])
            #         elif isinstance(mem, str):
            #             memory_texts.append(mem)
            #         elif hasattr(mem, 'content'):
            #             memory_texts.append(str(mem.content))
                
            #     if memory_texts:
            #         memory_context = f"\n\n相关历史对话:\n" + "\n".join(memory_texts[:3])
            
            # 增强的用户查询

            env_file_path = os.path.join(self.config_dir, '.env.secret')
            # enhanced_query = query + memory_context
            enhanced_query = query
            
            # 调用LLM生成回答
            result = generate_qa_response(
                user_query=enhanced_query,
                env_file_path=env_file_path,
                response_model=QAResponse
            )
            
            return QAResponse(
                answer=result.answer,
                confidence=0.8,
                source="llm_with_memory" if memories else "llm"
            )
            
        except Exception as e:
            logger.error(f"LLM analysis failed: {e}")
            # 降级到普通问答
            return self.answer_question(query)
    
    def classify_question_type(self, query: str) -> str:
        """
        分类问题类型
        
        Args:
            query: 用户问题
            
        Returns:
            问题类型: concept, complexity, implementation, comparison, other
        """
        query_lower = query.lower()
        question_types = self.faq_db.get('question_types', {})
        
        for q_type, keywords in question_types.items():
            for keyword in keywords:
                if keyword.lower() in query_lower:
                    return q_type
        
        return "other"
    
    def _get_default_faq(self) -> Dict:
        """默认FAQ数据库"""
        return {
            "concepts": {
                "什么是动态规划": {
                    "keywords": ["动态规划", "dp"],
                    "answer": "动态规划是一种算法设计技术，通过将复杂问题分解为更简单的子问题来解决优化问题。"
                }
            },
            "matching": {"threshold": 0.6}
        }
    
    def _get_default_config(self) -> Dict:
        """默认agent配置"""
        return {
            "agent": {
                "prompt": "请回答用户关于算法的问题: {user_query}"
            },
            "llm": {
                "model": "gpt-4o-mini",
                "temperature": 0.1
            }
        }


@run_agent
def run(agent: MofaAgent):
    """
    主运行函数 - 使用MofaAgent框架
    """
    # 初始化问答系统
    qa_system = AlgorithmQA(agent_config_dir_path)
    
    logger.info("Algorithm QA Agent started")
    
    # 接收输入参数
    receive_data = agent.receive_parameters(['query', 'intent_node'])
    
    # 获取用户查询和意图节点信息
    user_query = receive_data.get('query', '')
    intent_node = json.loads(receive_data.get('intent_node'))

    category = intent_node.get('category', None)

    if category is not None and category != 'qa':
        print("⚠️  Category is not 'qa'. Exiting early.")
        agent.send_output(agent_output_name='qa_result', agent_result={'used': False})
        return

    # config_path = 'llm_config.yaml'
    # memory = MemoryAgent(config_path)
    # logger.debug("MemoryAgent initialized")

    # 检查查询是否为空
    if not user_query:
        logger.error("No query received")
        error_result = {
            "answer": "没有收到问题，请提供一个具体的算法问题。",
            "confidence": 0.0,
            "source": "error",
            "processed": True,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        agent.send_output(agent_output_name='qa_result', agent_result=error_result)
        return
    
    # 回答用户问题
    try:
        # 查询相关记忆
        relevant_memories = []
        # if memory is not None:
        #     try:
        #         user_id = os.getenv('MEMORY_ID', 'mofa-memory-user')
        #         relevant_memories = memory.search(query=user_query, user_id=user_id, limit=5)
        #         logger.info(f"Found {len(relevant_memories)} relevant memories for query")
        #     except Exception as e:
        #         logger.warning(f"Failed to search memories: {e}")
        
        # 使用记忆增强的问答
        qa_response = qa_system.answer_question(user_query)
        question_type = qa_system.classify_question_type(user_query)
        
        # 记录处理结果
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # logger.info(f"[{timestamp}] Answered question: '{user_query[:50]}...' "
        #           f"(source: {qa_response.source}, confidence: {qa_response.confidence:.2f})")
        
        # 准备输出数据
        result = {
            "answer": qa_response.answer,
            "confidence": qa_response.confidence,
            "source": qa_response.source,
            "question_type": question_type,
            "original_query": user_query,
            "processed": True,
            "timestamp": timestamp
        }
        
        # 发送结果
        agent.send_output(agent_output_name='qa_result', agent_result=result)
        
        # 打印调试信息
        print(f"user_query: {user_query}")
        print(f"question_type: {question_type}")
        print(f"answer_source: {qa_response.source}")
        print(f"answer_length: {len(qa_response.answer)}")
        
    except Exception as e:
        logger.error(f"Error processing question: {e}")
        error_result = {
            "answer": f"处理问题时出现错误: {str(e)}",
            "confidence": 0.0,
            "source": "error",
            "processed": True,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "error": str(e)
        }
        agent.send_output(agent_output_name='qa_result', agent_result=error_result)


def main():
    """入口函数"""
    # config_path = 'llm_config.yaml'
    # load_dotenv('.env')
    try:
        agent = MofaAgent(agent_name='agent-chat-qa')
        run(agent)
    except Exception as e:
        print(f'Error initializing MemoryAgent: {e}')


if __name__ == "__main__":
    main()