"""
Trae Pet - 超轻量桌面悬浮小宠物
透明置顶可拖动，自带四种状态动画，实时同步Trae工作进度
"""

import tkinter as tk
from tkinter import ttk
import json
import os
import time
from datetime import datetime
import threading

class PetState:
    """宠物状态枚举"""
    IDLE = "idle"
    THINKING = "thinking"
    BUSY = "busy"
    COMPLETE = "complete"
    
    @staticmethod
    def from_string(state_str):
        """从字符串转换为状态"""
        state_map = {
            "idle": PetState.IDLE,
            "thinking": PetState.THINKING,
            "thinking...": PetState.THINKING,
            "busy": PetState.BUSY,
            "working": PetState.BUSY,
            "complete": PetState.COMPLETE,
            "completed": PetState.COMPLETE,
            "done": PetState.COMPLETE
        }
        return state_map.get(state_str.lower(), PetState.IDLE)

class StatusReader:
    """状态文件读取器"""
    
    def __init__(self):
        self.status_file = os.path.join(os.environ.get('APPDATA', ''), 'trae-pet', 'status.json')
        self.last_data = {
            "state": "idle",
            "task": "等待任务...",
            "progress": 0,
            "message": ""
        }
    
    def read_status(self):
        """读取状态文件"""
        try:
            if os.path.exists(self.status_file):
                with open(self.status_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.last_data = {
                        "state": data.get("state", "idle"),
                        "task": data.get("task", "未知任务"),
                        "progress": data.get("progress", 0),
                        "message": data.get("message", "")
                    }
        except Exception as e:
            pass
        return self.last_data
    
    def write_status(self, state="idle", task="等待任务...", progress=0, message=""):
        """写入状态文件"""
        try:
            os.makedirs(os.path.dirname(self.status_file), exist_ok=True)
            with open(self.status_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "state": state,
                    "task": task,
                    "progress": progress,
                    "message": message,
                    "timestamp": datetime.now().isoformat()
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            pass

class PetAnimation:
    """宠物动画绘制"""
    
    def __init__(self, canvas, x, y, size=100):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.size = size
        self.frame = 0
        self.state = PetState.IDLE
        
        # 颜色定义
        self.body_color = "#FFB6C1"
        self.body_dark = "#FF69B4"
        self.eye_color = "#2C3E50"
        self.cheek_color = "#FF6B8A"
        
    def draw(self, state, frame):
        """绘制宠物"""
        self.state = state
        self.frame = frame
        
        self.canvas.delete("pet")
        
        # 根据状态计算动画偏移
        offset_y = 0
        scale = 1.0
        
        if state == PetState.IDLE:
            offset_y = abs(int(3 * (frame % 20) / 10 - 1.5))
            self._draw_idle(offset_y, scale)
        elif state == PetState.THINKING:
            offset_y = int(2 * (frame % 15) / 7.5 - 1)
            self._draw_thinking(offset_y, scale)
        elif state == PetState.BUSY:
            offset_y = int(4 * abs((frame % 10) / 5 - 1))
            scale = 1.0 + 0.05 * (frame % 10)
            self._draw_busy(offset_y, scale)
        elif state == PetState.COMPLETE:
            offset_y = int(5 * abs((frame % 12) / 6 - 1))
            self._draw_complete(offset_y, scale)
    
    def _draw_body(self, offset_y=0, scale=1.0):
        """绘制身体"""
        r = int(self.size * 0.4 * scale)
        x, y = self.x, self.y + offset_y
        
        # 阴影
        self.canvas.create_oval(
            x - r + 5, y - r + 8, x + r + 5, y + r + 8,
            fill="#00000015", tags="pet"
        )
        
        # 身体
        self.canvas.create_oval(
            x - r, y - r, x + r, y + r,
            fill=self.body_color, tags="pet"
        )
        
        # 身体高光
        self.canvas.create_oval(
            x - int(r * 0.7), y - int(r * 0.7),
            x + int(r * 0.3), y + int(r * 0.3),
            fill="#FFFFFF40", tags="pet"
        )
    
    def _draw_eyes(self, blink=False, happy=False, star=False):
        """绘制眼睛"""
        r = self.size * 0.4
        eye_y = self.y - int(r * 0.2)
        eye_spacing = int(r * 0.35)
        
        if happy or star:
            # 开心眼睛 - 弧线
            for ex in [self.x - eye_spacing, self.x + eye_spacing]:
                self.canvas.create_arc(
                    ex - 12, eye_y - 10, ex + 12, eye_y + 10,
                    start=0, extent=180,
                    fill=self.eye_color, tags="pet"
                )
        elif blink or (self.frame % 60 < 3 and self.state == PetState.IDLE):
            # 眨眼
            for ex in [self.x - eye_spacing, self.x + eye_spacing]:
                self.canvas.create_line(
                    ex - 8, eye_y, ex + 8, eye_y,
                    fill=self.eye_color, width=3, tags="pet"
                )
        else:
            # 正常眼睛
            for ex in [self.x - eye_spacing, self.x + eye_spacing]:
                self.canvas.create_oval(
                    ex - 6, eye_y - 6, ex + 6, eye_y + 6,
                    fill=self.eye_color, tags="pet"
                )
                # 眼睛高光
                self.canvas.create_oval(
                    ex - 3, eye_y - 3, ex, eye_y,
                    fill="#FFFFFF80", tags="pet"
                )
    
    def _draw_mouth(self, smile=False, open_mouth=False, thinking=False):
        """绘制嘴巴"""
        r = self.size * 0.4
        mouth_y = self.y + int(r * 0.3)
        
        if thinking:
            # 思考中的嘴巴 - 小圆
            self.canvas.create_oval(
                self.x - 4, mouth_y - 4,
                self.x + 4, mouth_y + 4,
                fill=self.eye_color, tags="pet"
            )
        elif open_mouth:
            # 张嘴
            self.canvas.create_oval(
                self.x - 10, mouth_y - 8,
                self.x + 10, mouth_y + 8,
                fill="#2C3E50", tags="pet"
            )
            self.canvas.create_oval(
                self.x - 6, mouth_y - 5,
                self.x + 6, mouth_y + 5,
                fill="#FF6B8A", tags="pet"
            )
        elif smile:
            # 微笑
            self.canvas.create_arc(
                self.x - 12, mouth_y - 8,
                self.x + 12, mouth_y + 8,
                start=0, extent=180,
                fill=self.eye_color, tags="pet"
            )
        else:
            # 普通嘴巴
            self.canvas.create_line(
                self.x - 8, mouth_y, self.x + 8, mouth_y,
                fill=self.eye_color, width=2, tags="pet"
            )
    
    def _draw_cheeks(self):
        """绘制脸颊"""
        r = self.size * 0.4
        cheek_y = self.y + int(r * 0.15)
        cheek_spacing = int(r * 0.6)
        
        for cx in [self.x - cheek_spacing, self.x + cheek_spacing]:
            self.canvas.create_oval(
                cx - 8, cheek_y - 5,
                cx + 8, cheek_y + 5,
                fill=self.cheek_color + "60", tags="pet"
            )
    
    def _draw_thought_bubble(self):
        """绘制思考气泡"""
        r = self.size * 0.4
        bubble_x = self.x + int(r * 0.8)
        bubble_y = self.y - int(r * 0.9)
        
        # 气泡
        for i, size in enumerate([8, 6, 4]):
            self.canvas.create_oval(
                bubble_x, bubble_y + i * 8,
                bubble_x + size * 2, bubble_y + i * 8 + size * 2,
                fill="#FFFFFF", outline="#CCCCCC", tags="pet"
            )
        
        # 省略号
        self.canvas.create_text(
            bubble_x + 8, bubble_y + 12,
            text="...", font=("Arial", 10, "bold"), tags="pet"
        )
    
    def _draw_sweat(self):
        """绘制汗滴"""
        r = self.size * 0.4
        sweat_x = self.x + int(r * 0.5)
        sweat_y = self.y - int(r * 0.6) + (self.frame % 20) * 2
        
        self.canvas.create_oval(
            sweat_x - 5, sweat_y - 8,
            sweat_x + 5, sweat_y + 8,
            fill="#87CEEB", tags="pet"
        )
    
    def _draw_stars(self):
        """绘制星星装饰"""
        r = self.size * 0.4
        positions = [
            (self.x - int(r * 0.7), self.y - int(r * 0.8)),
            (self.x + int(r * 0.8), self.y - int(r * 0.6)),
            (self.x - int(r * 0.6), self.y + int(r * 0.5))
        ]
        
        for i, (sx, sy) in enumerate(positions):
            offset = (self.frame + i * 5) % 20
            star_y = sy - offset
            alpha = int(255 * (20 - offset) / 20)
            
            self.canvas.create_text(
                sx, star_y, text="✦",
                font=("Arial", 12), fg="#FFD700", tags="pet"
            )
    
    def _draw_idle(self, offset_y, scale):
        """空闲状态"""
        self._draw_body(offset_y, scale)
        self._draw_eyes(blink=True)
        self._draw_mouth()
        self._draw_cheeks()
    
    def _draw_thinking(self, offset_y, scale):
        """思考状态"""
        self._draw_body(offset_y, scale)
        self._draw_eyes(thinking=True)
        self._draw_mouth(thinking=True)
        self._draw_cheeks()
        self._draw_thought_bubble()
    
    def _draw_busy(self, offset_y, scale):
        """忙碌状态"""
        self._draw_body(offset_y, scale)
        self._draw_eyes()
        self._draw_mouth(open_mouth=True)
        self._draw_cheeks()
        self._draw_sweat()
    
    def _draw_complete(self, offset_y, scale):
        """完成状态"""
        self._draw_body(offset_y, scale)
        self._draw_eyes(star=True)
        self._draw_mouth(smile=True)
        self._draw_cheeks()
        self._draw_stars()

class ProgressPanel:
    """侧边进度面板"""
    
    def __init__(self, parent):
        self.parent = parent
        self.visible = False
        self.panel = None
        self.task_label = None
        self.progress_label = None
        self.message_label = None
        self.progress_bar = None
        
    def create(self):
        """创建面板"""
        # 主面板
        self.panel = tk.Frame(
            self.parent,
            bg="#F8F9FA",
            bd=0,
            highlightthickness=0
        )
        
        # 内容区域
        content = tk.Frame(self.panel, bg="#F8F9FA")
        content.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 标题
        title = tk.Label(
            content,
            text="📋 任务状态",
            font=("Microsoft YaHei UI", 11, "bold"),
            bg="#F8F9FA",
            fg="#2C3E50"
        )
        title.pack(anchor="w", pady=(0, 10))
        
        # 分隔线
        separator = tk.Frame(content, height=2, bg="#DEE2E6")
        separator.pack(fill=tk.X, pady=(0, 10))
        
        # 任务名称
        task_title = tk.Label(
            content,
            text="当前任务:",
            font=("Microsoft YaHei UI", 9),
            bg="#F8F9FA",
            fg="#6C757D"
        )
        task_title.pack(anchor="w")
        
        self.task_label = tk.Label(
            content,
            text="等待任务...",
            font=("Microsoft YaHei UI", 10),
            bg="#F8F9FA",
            fg="#2C3E50",
            wraplength=170,
            justify="left"
        )
        self.task_label.pack(anchor="w", pady=(2, 12))
        
        # 进度条
        self.progress_bar = ttk.Progressbar(
            content,
            length=170,
            mode='determinate',
            maximum=100
        )
        self.progress_bar.pack(fill=tk.X, pady=(0, 8))
        
        # 进度文字
        self.progress_label = tk.Label(
            content,
            text="0%",
            font=("Microsoft YaHei UI", 10, "bold"),
            bg="#F8F9FA",
            fg="#28A745"
        )
        self.progress_label.pack(anchor="w", pady=(0, 12))
        
        # 消息区域
        msg_title = tk.Label(
            content,
            text="状态信息:",
            font=("Microsoft YaHei UI", 9),
            bg="#F8F9FA",
            fg="#6C757D"
        )
        msg_title.pack(anchor="w")
        
        self.message_label = tk.Label(
            content,
            text="",
            font=("Microsoft YaHei UI", 9),
            bg="#F8F9FA",
            fg="#495057",
            wraplength=170,
            justify="left"
        )
        self.message_label.pack(anchor="w", pady=(2, 0))
    
    def update(self, state, task, progress, message):
        """更新面板内容"""
        if not self.panel:
            return
            
        # 更新任务名称
        self.task_label.config(text=task if task else "等待任务...")
        
        # 更新进度
        self.progress_bar['value'] = progress
        self.progress_label.config(text=f"{progress}%")
        
        # 根据状态更新颜色
        if state == PetState.IDLE:
            self.progress_label.config(fg="#6C757D")
        elif state == PetState.THINKING:
            self.progress_label.config(fg="#FFC107")
        elif state == PetState.BUSY:
            self.progress_label.config(fg="#17A2B8")
        elif state == PetState.COMPLETE:
            self.progress_label.config(fg="#28A745")
        
        # 更新消息
        if message:
            self.message_label.config(text=message)
        else:
            state_text = {
                PetState.IDLE: "空闲中，等待任务...",
                PetState.THINKING: "正在分析任务...",
                PetState.BUSY: "正在执行任务...",
                PetState.COMPLETE: "任务已完成！"
            }
            self.message_label.config(text=state_text.get(state, ""))
    
    def toggle(self, x, y):
        """切换面板显示"""
        if self.visible:
            self.hide()
        else:
            self.show(x, y)
    
    def show(self, x, y):
        """显示面板"""
        if not self.panel:
            self.create()
            
        self.panel.place(x=x, y=y, width=200, height=280)
        self.panel.lift()
        self.visible = True
    
    def hide(self):
        """隐藏面板"""
        if self.panel:
            self.panel.place_forget()
        self.visible = False

class TraePet:
    """桌面宠物主类"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Trae Pet")
        
        # 窗口设置
        self.window_width = 120
        self.window_height = 120
        
        self._setup_window()
        
        # 组件
        self.canvas = tk.Canvas(
            self.root,
            width=self.window_width,
            height=self.window_height,
            bg='systemTransparent',
            highlightthickness=0,
            bd=0
        )
        self.canvas.pack()
        
        # 宠物动画
        self.pet = PetAnimation(
            self.canvas,
            self.window_width // 2,
            self.window_height // 2,
            self.window_width
        )
        
        # 进度面板
        self.progress_panel = ProgressPanel(self.root)
        
        # 状态读取器
        self.status_reader = StatusReader()
        
        # 动画控制
        self.frame = 0
        self.current_state = PetState.IDLE
        
        # 拖动控制
        self.dragging = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0
        
        # 绑定事件
        self._bind_events()
        
        # 加载位置
        self._load_position()
        
        # 启动动画
        self._animate()
        
        # 启动状态检查
        self._check_status()
    
    def _setup_window(self):
        """设置窗口属性"""
        # 无边框透明
        self.root.overrideredirect(True)
        self.root.attributes('-transparentcolor', 'systemTransparent')
        self.root.attributes('-topmost', True)
        
        # 居中显示
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - self.window_width) // 2
        y = (screen_height - self.window_height) // 2
        self.root.geometry(f'{self.window_width}x{self.window_height}+{x}+{y}')
        
        # 设置背景
        self.root.config(bg='systemTransparent')
    
    def _bind_events(self):
        """绑定鼠标事件"""
        # 左键按下 - 开始拖动
        self.root.bind('<Button-1>', self._on_drag_start)
        
        # 左键移动 - 拖动中
        self.root.bind('<B1-Motion>', self._on_drag_motion)
        
        # 左键释放 - 结束拖动
        self.root.bind('<ButtonRelease-1>', self._on_drag_end)
        
        # 双击 - 切换进度面板
        self.root.bind('<Double-Button-1>', self._on_double_click)
        
        # 右键 - 退出
        self.root.bind('<Button-3>', self._on_right_click)
        
        # ESC键 - 退出
        self.root.bind('<Escape>', lambda e: self.quit())
    
    def _on_drag_start(self, event):
        """开始拖动"""
        self.dragging = True
        self.drag_offset_x = event.x
        self.drag_offset_y = event.y
    
    def _on_drag_motion(self, event):
        """拖动中"""
        if self.dragging:
            x = self.root.winfo_x() + event.x - self.drag_offset_x
            y = self.root.winfo_y() + event.y - self.drag_offset_y
            self.root.geometry(f'+{x}+{y}')
    
    def _on_drag_end(self, event):
        """结束拖动"""
        self.dragging = False
        self._save_position()
    
    def _on_double_click(self, event):
        """双击事件"""
        x = self.window_width + 5
        y = 0
        self.progress_panel.toggle(x, y)
    
    def _on_right_click(self, event):
        """右键退出"""
        self.quit()
    
    def _load_position(self):
        """加载保存的位置"""
        try:
            config_file = os.path.join(os.environ.get('APPDATA', ''), 'trae-pet', 'position.json')
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    pos = json.load(f)
                    x = pos.get('x', -1)
                    y = pos.get('y', -1)
                    if x >= 0 and y >= 0:
                        self.root.geometry(f'+{x}+{y}')
        except Exception:
            pass
    
    def _save_position(self):
        """保存位置"""
        try:
            config_file = os.path.join(os.environ.get('APPDATA', ''), 'trae-pet', 'position.json')
            os.makedirs(os.path.dirname(config_file), exist_ok=True)
            geom = self.root.geometry()
            parts = geom.split('+')
            if len(parts) >= 3:
                with open(config_file, 'w') as f:
                    json.dump({
                        'x': int(parts[1]),
                        'y': int(parts[2])
                    }, f)
        except Exception:
            pass
    
    def _animate(self):
        """动画循环"""
        self.pet.draw(self.current_state, self.frame)
        
        self.frame += 1
        if self.frame >= 100:
            self.frame = 0
        
        # 根据状态调整帧率
        delay = 50
        if self.current_state == PetState.BUSY:
            delay = 30
        elif self.current_state == PetState.COMPLETE:
            delay = 80
        
        self.root.after(delay, self._animate)
    
    def _check_status(self):
        """检查状态更新"""
        status = self.status_reader.read_status()
        
        new_state = PetState.from_string(status.get('state', 'idle'))
        if new_state != self.current_state:
            self.current_state = new_state
        
        # 更新进度面板
        if self.progress_panel.visible:
            self.progress_panel.update(
                self.current_state,
                status.get('task', '等待任务...'),
                status.get('progress', 0),
                status.get('message', '')
            )
        
        # 每秒检查一次
        self.root.after(1000, self._check_status)
    
    def run(self):
        """运行应用"""
        self.root.mainloop()
    
    def quit(self):
        """退出应用"""
        self._save_position()
        self.root.quit()

def main():
    """主函数"""
    print("🚀 Trae Pet 启动中...")
    print("💡 使用提示:")
    print("   - 拖动: 鼠标左键拖动")
    print("   - 进度: 双击打开/关闭状态面板")
    print("   - 退出: 右键点击或 ESC 键")
    print()
    
    app = TraePet()
    app.run()

if __name__ == '__main__':
    main()
