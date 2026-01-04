from src.image_recognizer import recognize_image

if __name__ == "__main__":
    # 本地图片路径（确保region.png与该脚本在同一目录，或填写绝对路径）
    image_path = "image.png"
    
    try:
        # 调用识别函数（可自定义提示文本，如"识别图中的文字"、"描述图中物体"等）
        recognition_result = recognize_image(
            image_path=image_path,
            prompt="图片中是一位初中学生的语文试卷回答，请以最精准的汉字识别能力，详细识别图片中的文本，返回学生的回答，不包含任何其他信息"
        )
        
        # 输出识别结果
        print("识别结果：")
        print(recognition_result)
    
    except Exception as e:
        print(f"识别失败：{str(e)}")