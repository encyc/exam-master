from PIL import ImageGrab
import time

def capture_specific_region():
    """根据提供的坐标截取指定区域"""
    # 你提供的坐标点计算出的区域
    bbox = (434, 764, 2494, 1414)  # (左上角x, 左上角y, 右下角x, 右下角y)
    
    print(f"准备截取区域: {bbox}")
    print("3秒后开始截图...")
    time.sleep(3)
    
    try:
        # 截取指定区域
        region = ImageGrab.grab(bbox=bbox)
        region.save("region.png")
        print(f"截图已保存为 region.png")
        print(f"截图尺寸: {region.size[0]}x{region.size[1]} 像素")
        
        # 同时截取全屏作为参考
        screenshot = ImageGrab.grab()
        screenshot.save("full_screen_reference.png")
        print("全屏参考图已保存为 full_screen_reference.png")
        
        return True
        
    except Exception as e:
        print(f"截图失败: {e}")
        return False

def capture_custom_region(x1, y1, x2, y2):
    """自定义区域截图"""
    bbox = (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
    
    try:
        region = ImageGrab.grab(bbox=bbox)
        region.save("custom_region.png")
        print(f"自定义区域截图已保存: {bbox}")
        return True
    except Exception as e:
        print(f"截图失败: {e}")
        return False

if __name__ == "__main__":
    # 使用你提供的坐标进行截图
    print("=== 使用你的坐标进行截图 ===")
    capture_specific_region()
    
    print("\n=== 或者使用自定义坐标 ===")
    print("如果要使用其他坐标，可以调用 capture_custom_region(x1, y1, x2, y2)")