#!/usr/bin/env python3
"""
鼠标坐标获取工具
实时显示鼠标位置，按空格键记录坐标，ESC键退出
"""

import tkinter as tk
from PIL import ImageGrab
import threading
import time

class CoordinateHelper:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("坐标获取工具")
        self.root.geometry("300x200+100+100")
        
        # 设置窗口置顶
        self.root.attributes('-topmost', True)
        
        # 创建标签
        self.coord_label = tk.Label(self.root, text="移动鼠标查看坐标", font=("Arial", 12))
        self.coord_label.pack(pady=20)
        
        self.instruction_label = tk.Label(self.root, text="空格键: 记录坐标\nESC键: 退出", font=("Arial", 10))
        self.instruction_label.pack(pady=10)
        
        self.recorded_label = tk.Label(self.root, text="", font=("Arial", 10), fg="blue")
        self.recorded_label.pack(pady=10)
        
        # 绑定按键事件
        self.root.bind('<space>', self.record_coordinate)
        self.root.bind('<Escape>', self.exit_app)
        
        # 记录坐标列表
        self.recorded_coords = []
        
        # 启动坐标更新线程
        self.update_thread = threading.Thread(target=self.update_coordinates, daemon=True)
        self.update_thread.start()
        
    def update_coordinates(self):
        """实时更新鼠标坐标"""
        while True:
            try:
                # 获取鼠标位置
                x, y = self.root.winfo_pointerx(), self.root.winfo_pointery()
                
                # 更新标签
                self.coord_label.config(text=f"当前坐标: ({x}, {y})")
                
                # 每100ms更新一次
                time.sleep(0.1)
                
            except Exception as e:
                print(f"更新坐标时出错: {e}")
                break
    
    def record_coordinate(self, event):
        """记录当前坐标"""
        x, y = self.root.winfo_pointerx(), self.root.winfo_pointery()
        self.recorded_coords.append((x, y))
        
        # 更新记录显示
        if len(self.recorded_coords) == 1:
            self.recorded_label.config(text=f"起点: ({x}, {y})")
        elif len(self.recorded_coords) == 2:
            x1, y1 = self.recorded_coords[0]
            x2, y2 = self.recorded_coords[1]
            width = abs(x2 - x1)
            height = abs(y2 - y1)
            self.recorded_label.config(
                text=f"起点: ({x1}, {y1})\n终点: ({x2}, {y2})\n"
                     f"区域: ({min(x1,x2)}, {min(y1,y2)}, {max(x1,x2)}, {max(y1,y2)})\n"
                     f"尺寸: {width}x{height}"
            )
            print(f"记录坐标: bbox=({min(x1,x2)}, {min(y1,y2)}, {max(x1,x2)}, {max(y1,y2)})")
        else:
            # 超过2个点，重新开始
            self.recorded_coords = [(x, y)]
            self.recorded_label.config(text=f"起点: ({x}, {y})")
    
    def exit_app(self, event):
        """退出应用"""
        self.root.quit()
    
    def run(self):
        """运行应用"""
        print("坐标获取工具已启动")
        print("使用方法:")
        print("1. 移动鼠标查看实时坐标")
        print("2. 移动到起点位置，按空格键记录")
        print("3. 移动到终点位置，按空格键记录")
        print("4. 按ESC键退出")
        print("\n注意: 坐标格式为 (x1, y1, x2, y2)")
        
        self.root.mainloop()

def main():
    app = CoordinateHelper()
    app.run()

if __name__ == "__main__":
    main()