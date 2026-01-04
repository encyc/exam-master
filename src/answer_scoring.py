from openai import OpenAI
from typing import Dict, Optional

def process_text(input_text: str, system_prompt: str, enable_thinking: bool = True) -> Dict[str, str]:
    """
    调用Qwen3-32B模型处理输入文本，返回推理过程和最终答案
    
    参数:
        input_text: 输入的文本内容（如图片识别结果）
        system_prompt: 系统提示文本（如"你是一名中学语文老师，需要分析输入答案的准确性"）
        enable_thinking: 是否启用推理过程输出（默认True）
    
    返回:
        包含推理过程(thinking)和最终答案(answer)的字典
    """
    # 初始化OpenAI客户端（连接ModelScope接口）
    client = OpenAI(
        base_url='https://api-inference.modelscope.cn/v1',
        api_key='ms-15989b4c-db65-4849-9f2c-1e45bcd367b1'  # 建议替换为自己的Token
    )
    
    # 配置推理控制参数
    extra_body = {
        "enable_thinking": enable_thinking,
        # 可根据需要添加thinking_budget，如"thinking_budget": 4096
    }
    
    # 调用模型接口（流式输出）
    response = client.chat.completions.create(
        model='Qwen/Qwen3-32B',
        messages=[{
            'role': 'system',
            'content': system_prompt  # 系统提示文本
        },{
            'role': 'user',
            'content': input_text  # 输入文本为图片识别结果
        }],
        stream=True,
        extra_body=extra_body
    )
    
    # 收集推理过程和最终答案
    thinking = []
    answer = []
    done_thinking = False
    
    for chunk in response:
        thinking_chunk = chunk.choices[0].delta.reasoning_content
        answer_chunk = chunk.choices[0].delta.content
        
        if thinking_chunk and not done_thinking:
            thinking.append(thinking_chunk)
        elif answer_chunk:
            if not done_thinking:
                done_thinking = True  # 推理结束，开始收集答案
            answer.append(answer_chunk)
    
    return {
        "thinking": ''.join(thinking),
        "answer": ''.join(answer)
    }

    