#!/usr/bin/env python3
"""
语文试卷评分系统 - 简化版GUI应用程序
整合坐标选择、截图、文字识别和评分功能
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import threading
import time
import json
import os
import sys
from PIL import ImageGrab

# 导入现有的功能模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.image_recognizer import recognize_image
from src.answer_scoring import process_text

class SimpleExamScoringGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("语文试卷评分系统 - 简化版")
        self.root.geometry("800x600")
        
        # 初始化变量
        self.coordinates = {"x1": 0, "y1": 0, "x2": 0, "y2": 0}
        self.screenshot_path = "screenshot.png"
        self.recognized_text = ""
        self.scoring_result = ""
        
        # 默认prompt
        self.default_ocr_prompt = "图片中是一位初中学生的语文试卷回答，请以最精准的汉字识别能力，详细识别图片中的文本，返回学生的回答，不包含任何其他信息"
        self.default_scoring_prompt = """你是一名中学语文老师，下面是一道语文考试题目。
这道题的题目是：
11.阅读下面诗词，然后回答问题(5分)
水调歌头
宋 苏轼
丙辰中秋，欢饮达旦，大醉，作此篇，兼怀子由。
明月几时有?把酒问青天。不知天上宫阙，今夕是何年。我欲乘风归去，又恐琼楼玉字，高处不胜寒。起舞弄清影，何似在人间。 转朱阁，低绮户，照无眠。不应有恨，何事长向别时圆?人有悲欢离合，月有阴晴圆缺，此事古难全。但愿人长久，千里共婵娟。

浣溪沙
宋 晏殊
一曲新词酒一杯，去年天气旧亭台。夕阳西下几时回?无可奈何花落去，似曾相识燕归来。小园香径独徘徊。

(1)《水调歌头》小序中的子由和作者的关系是(1分)
(2)这两首词都写到了"酒"这一意象，请结合词句分析词人借"酒"分别表达了怎样的情感。(4分)

这道题的答案是：
11.（1）兄弟关系。亲人、家人可以给分，弟弟不行。（总1分）
（2）苏轼端起酒杯问青天，询问明月何时出现（1分），表达了词人对宇宙人生的哲理思考/以及中秋之夜的孤寂怅惘和对亲人的深切思念/对明月的喜爱/赞美也可以，答中其中一个就行（1分）
晏殊边饮酒边填写新词，身边依旧是去年的天气和旧时的亭台（1分），表达了词人对时光流逝、美好事物消逝的感伤与惆怅。（1分）
（每首诗词分析诗句1分，分析情感1分，总分为4分）

你需要：
1. 分析输入答案的准确性
2. 输出每小题的得分，输出第二小题具体得分点，严格要求输出内容格式，不要有其他内容：
(1)1或者0, 
(2)4或者3或者2或者1或者0, 得分点：
1.《水调歌头》解释 ✅❌
2.表达对弟弟对家人的思念✅❌
3.《浣溪沙》解释 ✅❌
4.表达对时光逝去，、美好事物消逝的感伤与惆怅。✅❌
    """
        
        # 当前使用的prompt
        self.current_ocr_prompt = self.default_ocr_prompt
        self.current_scoring_prompt = self.default_scoring_prompt
        
        # 创建GUI界面
        self.setup_ui()
        
    def setup_ui(self):
        """设置用户界面"""
        # 修改窗口大小为更宽的横向布局
        self.root.geometry("1200x700")
        
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=0)  # 左侧固定宽度
        main_frame.columnconfigure(1, weight=1)  # 右侧自适应
        main_frame.rowconfigure(0, weight=1)
        
        # === 左侧控制面板 ===
        left_panel = ttk.Frame(main_frame)
        left_panel.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # === 坐标设置区域 ===
        coord_frame = ttk.LabelFrame(left_panel, text="📍 设置截图坐标", padding="10")
        coord_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # 坐标输入
        coord_input_frame = ttk.Frame(coord_frame)
        coord_input_frame.grid(row=0, column=0, pady=5)
        
        ttk.Label(coord_input_frame, text="左上角:").grid(row=0, column=0, padx=2)
        self.x1_entry = ttk.Entry(coord_input_frame, width=8)
        self.x1_entry.grid(row=0, column=1, padx=2)
        self.x1_entry.insert(0, "434")  # 默认值
        
        ttk.Label(coord_input_frame, text="X").grid(row=0, column=2, padx=2)
        self.y1_entry = ttk.Entry(coord_input_frame, width=8)
        self.y1_entry.grid(row=0, column=3, padx=2)
        self.y1_entry.insert(0, "764")  # 默认值
        
        ttk.Label(coord_input_frame, text="Y").grid(row=0, column=4, padx=2)
        
        ttk.Label(coord_input_frame, text="右下角:").grid(row=1, column=0, padx=2)
        self.x2_entry = ttk.Entry(coord_input_frame, width=8)
        self.x2_entry.grid(row=1, column=1, padx=2)
        self.x2_entry.insert(0, "2494")  # 默认值
        
        ttk.Label(coord_input_frame, text="X").grid(row=1, column=2, padx=2)
        self.y2_entry = ttk.Entry(coord_input_frame, width=8)
        self.y2_entry.grid(row=1, column=3, padx=2)
        self.y2_entry.insert(0, "1414")  # 默认值
        
        ttk.Label(coord_input_frame, text="Y").grid(row=1, column=4, padx=2)
        
        ttk.Button(coord_frame, text="应用坐标", command=self.apply_coordinates).grid(row=1, column=0, pady=5)
        
        # 当前坐标显示
        self.current_coord_label = ttk.Label(coord_frame, text="当前坐标: 未设置", foreground="blue", font=("", 9))
        self.current_coord_label.grid(row=2, column=0, pady=5)
        
        # === 截图操作区域 ===
        screenshot_frame = ttk.LabelFrame(left_panel, text="📸 截图操作", padding="10")
        screenshot_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(screenshot_frame, text="截取区域", command=self.take_screenshot).grid(row=0, column=0, padx=5, pady=2)
        ttk.Button(screenshot_frame, text="选择图片", command=self.select_image_file).grid(row=0, column=1, padx=5, pady=2)
        ttk.Button(screenshot_frame, text="坐标工具", command=self.launch_coordinate_helper).grid(row=1, column=0, padx=5, pady=2)
        
        self.screenshot_status = ttk.Label(screenshot_frame, text="未截图", foreground="gray", font=("", 9))
        self.screenshot_status.grid(row=1, column=1, padx=5, pady=2)
        
        # === 控制按钮区域 ===
        control_frame = ttk.LabelFrame(left_panel, text="🎮 操作控制", padding="10")
        control_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(control_frame, text="🔍 识别文字", command=self.recognize_text, style="Accent.TButton").grid(row=0, column=0, padx=5, pady=3, sticky=(tk.W, tk.E))
        ttk.Button(control_frame, text="📊 开始评分", command=self.start_scoring, style="Accent.TButton").grid(row=1, column=0, padx=5, pady=3, sticky=(tk.W, tk.E))
        ttk.Button(control_frame, text="🚀 一键完成", command=self.auto_complete, style="Accent.TButton").grid(row=2, column=0, padx=5, pady=3, sticky=(tk.W, tk.E))
        
        ttk.Separator(control_frame, orient='horizontal').grid(row=3, column=0, sticky=(tk.W, tk.E), pady=8)
        
        ttk.Button(control_frame, text="🔄 重置所有", command=self.reset_all).grid(row=4, column=0, padx=5, pady=3, sticky=(tk.W, tk.E))
        
        # 置顶按钮
        self.is_topmost = False
        self.pin_button = ttk.Button(control_frame, text="📌 置顶窗口", command=self.toggle_topmost)
        self.pin_button.grid(row=5, column=0, padx=5, pady=3, sticky=(tk.W, tk.E))
        
        # === Prompt设置区域 ===
        prompt_frame = ttk.LabelFrame(left_panel, text="📝 Prompt设置", padding="10")
        prompt_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # Prompt状态显示
        self.prompt_status_label = ttk.Label(prompt_frame, text="默认Prompt", font=("", 10, "bold"), foreground="#007AFF")
        self.prompt_status_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 8))
        
        # Prompt操作按钮
        prompt_button_frame = ttk.Frame(prompt_frame)
        prompt_button_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        ttk.Button(prompt_button_frame, text="✏️ 编辑", command=self.edit_prompts).grid(row=0, column=0, padx=3, pady=2, sticky=(tk.W, tk.E))
        ttk.Button(prompt_button_frame, text="💾 保存", command=self.save_prompts).grid(row=0, column=1, padx=3, pady=2, sticky=(tk.W, tk.E))
        ttk.Button(prompt_button_frame, text="📂 加载", command=self.load_prompt_preset).grid(row=1, column=0, padx=3, pady=2, sticky=(tk.W, tk.E))
        ttk.Button(prompt_button_frame, text="🔄 恢复", command=self.reset_all_prompts).grid(row=1, column=1, padx=3, pady=2, sticky=(tk.W, tk.E))
        
        # 配置权重
        for i in range(2):
            prompt_button_frame.columnconfigure(i, weight=1)
        
        # === 右侧结果显示区域 ===
        right_panel = ttk.Frame(main_frame)
        right_panel.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        result_frame = ttk.LabelFrame(right_panel, text="📄 识别结果和评分", padding="10")
        result_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.result_text = scrolledtext.ScrolledText(result_frame, wrap=tk.WORD, font=("Menlo", 10))
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置权重
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        
        # 状态栏
        self.status_bar = ttk.Label(main_frame, text="就绪 - 请设置坐标并开始操作", relief=tk.SUNKEN, font=("", 9))
        self.status_bar.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # 应用坐标（使用默认值）
        self.apply_coordinates()
        
    def update_status(self, message):
        """更新状态栏"""
        self.status_bar.config(text=message)
        self.root.update()
        
    def apply_coordinates(self):
        """应用输入的坐标"""
        try:
            self.coordinates["x1"] = int(self.x1_entry.get())
            self.coordinates["y1"] = int(self.y1_entry.get())
            self.coordinates["x2"] = int(self.x2_entry.get())
            self.coordinates["y2"] = int(self.y2_entry.get())
            
            # 更新显示
            bbox = (self.coordinates["x1"], self.coordinates["y1"], 
                   self.coordinates["x2"], self.coordinates["y2"])
            width = abs(self.coordinates["x2"] - self.coordinates["x1"])
            height = abs(self.coordinates["y2"] - self.coordinates["y1"])
            
            self.current_coord_label.config(
                text=f"当前坐标: {bbox} (尺寸: {width}x{height})", 
                foreground="green"
            )
            self.update_status(f"坐标已设置: {bbox}")
            
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字坐标")
            
    def launch_coordinate_helper(self):
        """启动坐标获取工具"""
        try:
            # 启动坐标获取工具
            os.system(f"cd {os.path.dirname(os.path.abspath(__file__))} && python coordinate_helper.py")
            self.update_status("坐标获取工具已启动")
        except Exception as e:
            messagebox.showerror("错误", f"启动坐标获取工具失败: {e}")
            
    def take_screenshot(self):
        """截取指定区域"""
        if self.coordinates["x1"] == self.coordinates["x2"]:
            messagebox.showwarning("警告", "请先设置有效的截图区域坐标")
            return
            
        try:
            self.update_status("正在截图，请等待...")
            
            # 准备截图区域
            bbox = (self.coordinates["x1"], self.coordinates["y1"], 
                   self.coordinates["x2"], self.coordinates["y2"])
            
            # 截图前等待1秒
            time.sleep(1)
            
            # 截取区域
            screenshot = ImageGrab.grab(bbox=bbox)
            screenshot.save(self.screenshot_path)
            
            # 更新状态
            self.screenshot_status.config(text=f"已截图: {bbox}", foreground="green")
            self.update_status(f"截图完成: {self.screenshot_path}")
            
            # 显示截图信息
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, f"=== 截图信息 ===\n")
            self.result_text.insert(tk.END, f"截图区域: {bbox}\n")
            self.result_text.insert(tk.END, f"截图尺寸: {screenshot.size[0]}x{screenshot.size[1]} 像素\n")
            self.result_text.insert(tk.END, f"保存路径: {self.screenshot_path}\n")
            
        except Exception as e:
            messagebox.showerror("截图错误", f"截图失败: {e}")
            self.update_status("截图失败")
            
    def select_image_file(self):
        """选择图片文件"""
        from tkinter import filedialog
        
        file_path = filedialog.askopenfilename(
            title="选择图片文件",
            filetypes=[("图片文件", "*.png *.jpg *.jpeg *.gif *.bmp")]
        )
        
        if file_path:
            self.screenshot_path = file_path
            self.screenshot_status.config(text=f"已选择: {os.path.basename(file_path)}", foreground="green")
            self.update_status(f"已选择图片: {file_path}")
            
            # 显示文件信息
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, f"=== 图片信息 ===\n")
            self.result_text.insert(tk.END, f"文件路径: {file_path}\n")
            self.result_text.insert(tk.END, f"文件名: {os.path.basename(file_path)}\n")
            
    def recognize_text(self):
        """识别图片中的文字"""
        if not os.path.exists(self.screenshot_path):
            messagebox.showwarning("警告", "请先截图或选择图片文件")
            return
            
        try:
            self.update_status("正在识别文字...")
            
            # 在新线程中运行文字识别
            threading.Thread(target=self._recognize_text_thread, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("识别错误", f"文字识别失败: {e}")
            
    def _recognize_text_thread(self):
        """文字识别线程"""
        try:
            result = recognize_image(
                image_path=self.screenshot_path,
                prompt=self.current_ocr_prompt
            )
            
            self.recognized_text = result
            
            # 更新UI（需要在主线程中）
            self.root.after(0, self._update_recognize_status, result)
            
        except Exception as e:
            self.root.after(0, self._update_recognize_status, f"识别失败: {e}")
            
    def _update_recognize_status(self, text):
        """更新识别状态"""
        if "失败" in text:
            self.result_text.insert(tk.END, f"\n=== 识别失败 ===\n{text}\n")
            self.update_status("文字识别失败")
        else:
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, f"=== 识别的文字 ===\n{text}\n")
            self.update_status("文字识别完成")
            
    def start_scoring(self):
        """开始评分"""
        if not self.recognized_text:
            messagebox.showwarning("警告", "请先识别图片中的文字")
            return
            
        try:
            self.update_status("正在评分...")
            
            # 在新线程中运行评分
            threading.Thread(target=self._scoring_thread, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("评分错误", f"评分失败: {e}")
            
    def _scoring_thread(self):
        """评分线程"""
        try:
            result = process_text(
                input_text=self.recognized_text,
                system_prompt=self.current_scoring_prompt,
                enable_thinking=False
            )
            
            # 更新UI
            self.root.after(0, self._show_scoring_result, result["answer"])
            
        except Exception as e:
            self.root.after(0, self._show_scoring_result, f"评分失败: {e}")
            
    def _show_scoring_result(self, result):
        """显示评分结果"""
        self.result_text.insert(tk.END, f"\n=== 评分结果 ===\n{result}")
        self.update_status("评分完成")
        
    def edit_prompts(self):
        """打开独立的prompt编辑窗口"""
        edit_window = tk.Toplevel(self.root)
        edit_window.title("编辑Prompt设置")
        edit_window.geometry("900x750")
        edit_window.transient(self.root)  # 设置为模态窗口
        edit_window.grab_set()  # 模态窗口，阻止与其他窗口交互
        
        # 窗口居中
        edit_window.update_idletasks()
        x = (edit_window.winfo_screenwidth() - edit_window.winfo_width()) // 2
        y = (edit_window.winfo_screenheight() - edit_window.winfo_height()) // 2
        edit_window.geometry(f"+{x}+{y}")
        
        # 添加说明文字
        info_label = ttk.Label(edit_window, 
                              text="💡 在这里自定义OCR识别和评分系统的提示词。修改后将影响识别和评分结果。",
                              font=("", 10), foreground="#666")
        info_label.pack(fill=tk.X, padx=20, pady=(15, 5))
        
        # OCR Prompt编辑区域
        ocr_frame = ttk.LabelFrame(edit_window, text="📝 OCR识别Prompt - 用于识别试卷中的文字", padding="15")
        ocr_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        ocr_text = scrolledtext.ScrolledText(ocr_frame, height=10, wrap=tk.WORD, 
                                           font=("Menlo", 11), background="#f9f9f9")
        ocr_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        ocr_text.insert(tk.END, self.current_ocr_prompt)
        
        # 评分Prompt编辑区域
        scoring_frame = ttk.LabelFrame(edit_window, text="📊 评分系统Prompt - 用于评分学生的答案", padding="15")
        scoring_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        scoring_text = scrolledtext.ScrolledText(scoring_frame, height=15, wrap=tk.WORD,
                                                font=("Menlo", 11), background="#f9f9f9")
        scoring_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        scoring_text.insert(tk.END, self.current_scoring_prompt)
        
        # 按钮区域
        button_frame = ttk.Frame(edit_window)
        button_frame.pack(fill=tk.X, padx=20, pady=(15, 20))
        
        def save_changes():
            """保存修改"""
            self.current_ocr_prompt = ocr_text.get(1.0, tk.END).strip()
            self.current_scoring_prompt = scoring_text.get(1.0, tk.END).strip()
            self.prompt_status_label.config(text="当前使用: 自定义Prompt", foreground="#007AFF")
            self.update_status("Prompt设置已更新")
            edit_window.destroy()
            messagebox.showinfo("成功", "✅ Prompt设置已保存并生效！")
            
        def cancel_changes():
            """取消修改"""
            edit_window.destroy()
            
        def reset_to_default():
            """恢复默认"""
            if messagebox.askyesno("确认", "确定要恢复默认Prompt吗？当前修改将丢失。"):
                ocr_text.delete(1.0, tk.END)
                ocr_text.insert(tk.END, self.default_ocr_prompt)
                scoring_text.delete(1.0, tk.END)
                scoring_text.insert(tk.END, self.default_scoring_prompt)
                messagebox.showinfo("提示", "已恢复默认Prompt，请点击保存按钮生效")
        
        # 使用更大的按钮
        ttk.Button(button_frame, text="💾 保存更改", command=save_changes, 
                  style="Accent.TButton").pack(side=tk.RIGHT, padx=8, ipady=5)
        ttk.Button(button_frame, text="❌ 取消", command=cancel_changes).pack(side=tk.RIGHT, padx=8, ipady=5)
        ttk.Button(button_frame, text="🔄 恢复默认", command=reset_to_default).pack(side=tk.LEFT, padx=8, ipady=5)
        
        # 使窗口等待用户操作
        edit_window.wait_window()
        
    def reset_all_prompts(self):
        """恢复所有prompt到默认"""
        if messagebox.askyesno("确认", "确定要恢复所有Prompt到默认设置吗？"):
            self.current_ocr_prompt = self.default_ocr_prompt
            self.current_scoring_prompt = self.default_scoring_prompt
            self.prompt_status_label.config(text="当前使用: 默认Prompt", foreground="green")
            self.update_status("所有Prompt已恢复默认")
        
    def save_prompts(self):
        """保存当前prompt为预设"""
        filename = filedialog.asksaveasfilename(
            title="保存Prompt预设",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if filename:
            try:
                prompts_data = {
                    "ocr_prompt": self.current_ocr_prompt,
                    "scoring_prompt": self.current_scoring_prompt,
                    "coordinates": self.coordinates,
                    "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(prompts_data, f, ensure_ascii=False, indent=2)
                
                self.update_status(f"Prompt已保存到: {filename}")
                messagebox.showinfo("成功", f"Prompt预设已保存到:\n{filename}\n\n包含：\n- OCR Prompt\n- 评分 Prompt\n- 截图坐标")
                
            except Exception as e:
                messagebox.showerror("保存错误", f"保存失败: {e}")
                
    def load_prompt_preset(self):
        """加载prompt预设"""
        filename = filedialog.askopenfilename(
            title="加载Prompt预设",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    prompts_data = json.load(f)
                
                # 更新当前prompt
                if "ocr_prompt" in prompts_data:
                    self.current_ocr_prompt = prompts_data["ocr_prompt"]
                
                if "scoring_prompt" in prompts_data:
                    self.current_scoring_prompt = prompts_data["scoring_prompt"]
                
                # 更新坐标
                if "coordinates" in prompts_data:
                    self.coordinates = prompts_data["coordinates"]
                    # 更新坐标输入框
                    self.x1_entry.delete(0, tk.END)
                    self.x1_entry.insert(0, str(self.coordinates["x1"]))
                    self.y1_entry.delete(0, tk.END)
                    self.y1_entry.insert(0, str(self.coordinates["y1"]))
                    self.x2_entry.delete(0, tk.END)
                    self.x2_entry.insert(0, str(self.coordinates["x2"]))
                    self.y2_entry.delete(0, tk.END)
                    self.y2_entry.insert(0, str(self.coordinates["y2"]))
                    
                    # 更新显示
                    bbox = (self.coordinates["x1"], self.coordinates["y1"], 
                           self.coordinates["x2"], self.coordinates["y2"])
                    width = abs(self.coordinates["x2"] - self.coordinates["x1"])
                    height = abs(self.coordinates["y2"] - self.coordinates["y1"])
                    self.current_coord_label.config(
                        text=f"当前坐标: {bbox} (尺寸: {width}x{height})", 
                        foreground="green"
                    )
                
                # 更新状态显示
                self.prompt_status_label.config(text=f"当前使用: 自定义预设", foreground="blue")
                self.update_status(f"Prompt预设已加载: {filename}")
                messagebox.showinfo("成功", f"Prompt预设已加载:\n{filename}\n\n包含：\n- OCR Prompt\n- 评分 Prompt\n- 截图坐标")
                
            except Exception as e:
                messagebox.showerror("加载错误", f"加载失败: {e}")
                
    def reset_all(self):
        """重置所有内容"""
        self.result_text.delete(1.0, tk.END)
        self.recognized_text = ""
        self.screenshot_path = "screenshot.png"
        self.screenshot_status.config(text="状态: 未截图", foreground="gray")
        self.update_status("已重置 - 请重新开始")
        
    def toggle_topmost(self):
        """切换窗口置顶状态"""
        self.is_topmost = not self.is_topmost
        
        if self.is_topmost:
            self.root.attributes('-topmost', True)
            self.pin_button.config(text="📍 取消置顶")
            self.update_status("窗口已置顶")
        else:
            self.root.attributes('-topmost', False)
            self.pin_button.config(text="📌 置顶")
            self.update_status("窗口已取消置顶")
            
    def auto_complete(self):
        """一键完成：截图 → 识别文字 → 评分"""
        # 检查坐标是否设置
        if self.coordinates["x1"] == self.coordinates["x2"]:
            messagebox.showwarning("警告", "请先设置截图区域坐标")
            return
        
        # 在新线程中执行完整流程
        threading.Thread(target=self._auto_complete_thread, daemon=True).start()
        
    def _auto_complete_thread(self):
        """一键完成线程"""
        try:
            # 步骤1：截图
            self.root.after(0, self.update_status, "🚀 开始一键完成流程...")
            self.root.after(0, self.update_status, "📸 正在截图，请等待...")
            
            # 截图前等待1秒
            time.sleep(1)
            
            bbox = (self.coordinates["x1"], self.coordinates["y1"], 
                   self.coordinates["x2"], self.coordinates["y2"])
            screenshot = ImageGrab.grab(bbox=bbox)
            screenshot.save(self.screenshot_path)
            
            self.root.after(0, self.screenshot_status.config, {"text": f"已截图: {bbox}", "foreground": "green"})
            
            # 步骤2：识别文字
            self.root.after(0, self.update_status, "🔍 正在识别文字...")
            self.root.after(0, self.result_text.delete, (1.0, tk.END))
            self.root.after(0, lambda: self.result_text.insert(tk.END, "=== 截图信息 ===\n"))
            self.root.after(0, lambda: self.result_text.insert(tk.END, f"截图区域: {bbox}\n"))
            self.root.after(0, lambda: self.result_text.insert(tk.END, f"截图尺寸: {screenshot.size[0]}x{screenshot.size[1]} 像素\n\n"))
            
            result = recognize_image(
                image_path=self.screenshot_path,
                prompt=self.current_ocr_prompt
            )
            
            self.recognized_text = result
            self.root.after(0, lambda: self.result_text.insert(tk.END, f"=== 识别的文字 ===\n{result}\n\n"))
            
            # 步骤3：评分
            self.root.after(0, self.update_status, "📊 正在评分...")
            
            scoring_result = process_text(
                input_text=self.recognized_text,
                system_prompt=self.current_scoring_prompt,
                enable_thinking=False
            )
            
            # 显示最终结果
            self.root.after(0, lambda: self.result_text.insert(tk.END, f"=== 评分结果 ===\n{scoring_result['answer']}"))
            self.root.after(0, self.update_status, "✅ 一键完成！")
            
            # 弹出提示
            self.root.after(0, lambda: messagebox.showinfo("完成", "✅ 一键完成！\n\n已自动完成：\n1. 截图\n2. 文字识别\n3. 评分\n\n请查看结果区域。"))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("错误", f"一键完成失败: {e}"))
            self.root.after(0, self.update_status, "❌ 一键完成失败")

def main():
    """主函数"""
    root = tk.Tk()
    
    # 设置样式
    style = ttk.Style()
    style.theme_use('clam')
    
    # 配置按钮样式
    style.configure('Accent.TButton', foreground='white', background='#007acc', font=('', 10, 'bold'))
    style.map('Accent.TButton', 
              foreground=[('pressed', 'white'), ('active', 'white')],
              background=[('pressed', '#005999'), ('active', '#0066cc')])
    
    # 配置普通按钮样式
    style.configure('TButton', font=('', 10), padding=10)
    style.map('TButton',
              foreground=[('pressed', 'black'), ('active', 'black')],
              background=[('pressed', '#e0e0e0'), ('active', '#f0f0f0')])
    
    # 配置LabelFrame样式
    style.configure('TLabelframe.Label', font=('', 11, 'bold'))
    
    app = SimpleExamScoringGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()