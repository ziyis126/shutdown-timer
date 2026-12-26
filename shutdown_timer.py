# windows定时关机工具v1.2.0 2026年11月9日 陈小玉
import tkinter as tk
from tkinter import messagebox
import os

class ShutdownTimerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("定时关机")
        self.root.geometry("270x230")
        #self.root.minsize(260, 220)   # 限制窗口最小尺寸
        self.root.resizable(True, True)

        # 设置窗口左上角图标，无ico文件不崩溃
        try:
            self.root.iconbitmap("timer.ico")
        except Exception:
            pass

        # 拦截窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.total_seconds = 0
        self.running = False
        self.timer_id = None
        self.is_topmost = True
        self.force_flag = tk.BooleanVar(value=True)

        # 倒计时主标签
        self.main_time_label = tk.Label(root, text="尚未设置定时", font=("Microsoft YaHei", 14, "bold"))
        self.main_time_label.pack(pady=4)

        # 命令预览行
        self.cmd_label = tk.Label(root, text="当前命令：shutdown -s -f -t 秒数", font=("Consolas", 10), fg="#2266bb")
        self.cmd_label.pack(pady=2)

        # 强制关机勾选框
        self.chk_force = tk.Checkbutton(root, text="强制关闭程序（-f）", variable=self.force_flag,
                       font=("Microsoft YaHei", 10), command=self.update_cmd_text)
        self.chk_force.pack(pady=2)

        # 自定义输入区域
        frame_input = tk.Frame(root)
        frame_input.pack(pady=4)
        tk.Label(frame_input, text="自定义分钟：", font=("Microsoft YaHei", 10)).grid(row=0, column=0)
        self.entry = tk.Entry(frame_input, font=("Microsoft YaHei", 11), width=8)
        self.entry.grid(row=0, column=1, padx=5)
        self.btn_custom = tk.Button(frame_input, text="确定", command=self.set_custom, bg="#4096ff", fg="white", width=6)
        self.btn_custom.grid(row=0, column=2)

        # 快捷时间按钮
        frame_quick = tk.Frame(root)
        frame_quick.pack(pady=6)
        self.btn10 = tk.Button(frame_quick, text="10 分钟", command=lambda: self.set_min(10), width=8)
        self.btn10.grid(row=0, column=0, padx=3)
        self.btn30 = tk.Button(frame_quick, text="30 分钟", command=lambda: self.set_min(30), width=8)
        self.btn30.grid(row=0, column=1, padx=3)
        self.btn60 = tk.Button(frame_quick, text="60 分钟", command=lambda: self.set_min(60), width=8)
        self.btn60.grid(row=0, column=2, padx=3)

        # 控制按钮行
        frame_ctrl = tk.Frame(root)
        frame_ctrl.pack(pady=4)
        self.btn_cancel = tk.Button(frame_ctrl, text="取消定时", command=self.cancel, bg="#666666", fg="white", width=10)
        self.btn_cancel.grid(row=0, column=0, padx=5)
        self.btn_top = tk.Button(frame_ctrl, text="取消置顶", command=self.toggle_top, width=10)
        self.btn_top.grid(row=0, column=1, padx=5)

        self.root.attributes("-topmost", self.is_topmost)
        self.update_top_btn_style()
        self.update_cmd_text()

    def on_closing(self):
        """点击窗口右上角X关闭时执行"""
        if self.running:
            res = messagebox.askyesnocancel("确认退出", "当前存在定时关机任务！\n是否取消任务并退出程序？\n是=取消任务并退出；否=直接退出(系统关机任务继续执行)；取消=不退出")
            if res is True:
                self.cancel()
                self.root.destroy()
            elif res is False:
                self.root.destroy()
            else:
                return
        else:
            res = messagebox.askyesno("确认退出", "确定要退出定时关机工具吗？")
            if res:
                self.root.destroy()

    def update_cmd_text(self):
        base = "shutdown -s"
        if self.force_flag.get():
            base += " -f"
        base += " -t 秒数"
        self.cmd_label.config(text=f"当前命令：{base}")

    def toggle_top(self):
        self.is_topmost = not self.is_topmost
        self.root.attributes("-topmost", self.is_topmost)
        self.update_top_btn_style()

    def update_top_btn_style(self):
        if self.is_topmost:
            self.btn_top.config(text="取消置顶", bg="#4096ff", fg="white")
        else:
            self.btn_top.config(text="置顶", bg="#f0f0f0", fg="black")

    def set_min(self, m):
        if self.running:
            messagebox.showwarning("提示", "已有定时任务运行，请先取消！")
            return
        self.total_seconds = m * 60
        self.start_timer()
        cmd = "shutdown -s"
        if self.force_flag.get():
            cmd += " -f"
        cmd += f" -t {self.total_seconds}"
        os.system(cmd)
        self.cmd_label.config(text=f"执行命令：{cmd}")
        tip = "【强制关机】" if self.force_flag.get() else "【普通关机】"
        messagebox.showinfo("成功", f"{tip}已设置 {m} 分钟后关机")
        # 计时中禁用勾选框，防止误解
        self.chk_force.config(state=tk.DISABLED)

    def set_custom(self):
        if self.running:
            messagebox.showwarning("提示", "已有定时任务运行，请先取消！")
            return
        try:
            m = int(self.entry.get().strip())
            if m <= 0:
                messagebox.showerror("错误", "请输入大于 0 的数字")
                return
            self.set_min(m)
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字！")

    def start_timer(self):
        self.running = True
        self.update_count()

    def update_count(self):
        if not self.running or self.total_seconds <= 0:
            self.main_time_label.config(text="即将关机")
            return
        m, s = divmod(self.total_seconds, 60)
        self.main_time_label.config(text=f"{m:02d} 分 {s:02d} 秒后关机")
        if self.total_seconds == 60:
            messagebox.showwarning("提醒", "距离关机还有 1 分钟！")
        self.total_seconds -= 1
        self.timer_id = self.root.after(1000, self.update_count)

    def cancel(self):
        os.system("shutdown -a")
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.running = False
        self.total_seconds = 0
        self.main_time_label.config(text="尚未设置定时")
        self.update_cmd_text()
        # 取消任务后恢复勾选框可用
        self.chk_force.config(state=tk.NORMAL)
        messagebox.showinfo("提示", "已取消定时关机")

if __name__ == "__main__":
    win = tk.Tk()
    app = ShutdownTimerApp(win)
    win.mainloop()
