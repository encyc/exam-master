#!/usr/bin/env python3
"""
语文试卷评分系统启动器
提供简单的命令行界面来选择运行模式
"""

import sys
import os

def main():
    print("🎯 语文试卷评分系统")
    print("=" * 40)
    print("请选择运行模式:")
    print("1. 🖥️  图形界面模式 (推荐)")
    print("2. 📋 命令行模式")
    print("3. 🎯 坐标获取工具")
    print("4. 📸 截图工具")
    print("5. ❌ 退出")
    print("=" * 40)
    
    while True:
        choice = input("请输入选项 (1-5): ").strip()
        
        if choice == '1':
            print("\n🖥️  启动图形界面模式...")
            try:
                os.system("python src/simple_gui.py")
            except KeyboardInterrupt:
                print("\n程序被中断")
            break
            
        elif choice == '2':
            print("\n📋 启动命令行模式...")
            try:
                os.system("python run_test.py")
            except KeyboardInterrupt:
                print("\n程序被中断")
            break
            
        elif choice == '3':
            print("\n🎯 启动坐标获取工具...")
            try:
                os.system("python src/coordinate_helper.py")
            except KeyboardInterrupt:
                print("\n程序被中断")
            break
            
        elif choice == '4':
            print("\n📸 启动截图工具...")
            try:
                os.system("python src/screen_shot.py")
            except KeyboardInterrupt:
                print("\n程序被中断")
            break
            
        elif choice == '5':
            print("\n👋 感谢使用，再见！")
            sys.exit(0)
            
        else:
            print("❌ 无效选项，请输入 1-5")

if __name__ == "__main__":
    main()