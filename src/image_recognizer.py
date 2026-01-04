from openai import OpenAI
import base64
import os

def recognize_image(image_path, prompt="描述这幅图"):
    """
    调用Qwen3-VL模型识别本地图像并返回描述结果
    
    参数:
        image_path: 本地图像文件路径（如region.png）
        prompt: 提示文本（默认："描述这幅图"）
    
    返回:
        识别结果的字符串
    """
    # 检查图片文件是否存在
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"图片文件不存在: {image_path}")
    
    # 将本地图片转换为base64编码（API需要图像的base64数据）
    with open(image_path, "rb") as f:
        image_data = f.read()
    base64_image = base64.b64encode(image_data).decode("utf-8")
    
    # 初始化OpenAI客户端（连接ModelScope接口）
    client = OpenAI(
        base_url='https://api-inference.modelscope.cn/v1',
        api_key='ms-15989b4c-db65-4849-9f2c-1e45bcd367b1'  # 注意：实际使用时建议替换为自己的Token
    )
    
    # 调用模型接口（流式输出）
    response = client.chat.completions.create(
        model='Qwen/Qwen3-VL-30B-A3B-Instruct',
        messages=[{
            'role': 'user',
            'content': [
                {'type': 'text', 'text': prompt},
                {
                    'type': 'image_url',
                    'image_url': {
                        # 用base64格式传递本地图片（替代网络URL）
                        'url': f"data:image/png;base64,{base64_image}"
                    }
                }
            ]
        }],
        stream=True
    )
    
    # 收集流式输出的完整结果
    result = []
    for chunk in response:
        content = chunk.choices[0].delta.content
        if content:
            result.append(content)
    
    return ''.join(result)