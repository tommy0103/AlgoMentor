

from openai import OpenAI
import os
import json

def read_user_input(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read().strip()  # 读取文件内容并去除首尾空格
    except FileNotFoundError:
        print(f"文件 {file_path} 未找到，请检查路径。")
        return ""
    except Exception as e:
        print(f"读取文件时发生错误: {e}")
        return ""

if __name__ == "__main__":
    client = OpenAI(base_url="http://127.0.0.1:8005/v1", api_key="sk-jsha-1234567890")

    # user_input = """"endpoint": "https://api.ipify.org?format=json","description": "Get the public IP address in IPv4 format.","documentation_url": "https://www.ipify.org/?ref=freepublicapis.com","request_type": "GET","request_parameter": "None","error": false    """
    
    # "3[a]2[bc]"

    # 得到aaabcbc 

    # “ 3[a 2[bc]] “
    # 得到abcbcabcbcabcbc
    # user_input = """

    # 问题描述
    # 给定按顺序排列的 $n$ 个立方体，每个立方体的大小为 $k_i$。需要建造若干座塔，要求每当两个立方体相叠时，上面的立方体必须小于下面的立方体。必须按照给定顺序处理立方体，每个立方体可以放在已有塔的顶部或新建一座塔。目标是求出塔的最小数量。

    # 输入格式
    # 第一行：整数 $n$，表示立方体数量

    # 第二行：$n$ 个整数 $k_1, k_2, \ldots, k_n$，表示立方体的大小

    # 输出格式
    # 一个整数：塔的最小数目

    # 限制条件
    # $1 \leq n \leq 2 \cdot 10^5$

    # $1 \leq k_i \leq 10^9$

    # 示例
    # 输入：

    # text
    # 5
    # 2 3 4 5 1
    # 输出：

    # text
    # 2
    # """
    user_input = read_user_input("test.txt")

    response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content":str(user_input)},
    ],
    )
    print(response)