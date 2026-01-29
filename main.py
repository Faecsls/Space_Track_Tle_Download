import requests
import time
import os
import sys
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import queue


class LoginWindow:
    """登录窗口类"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Space-Track 登录")
        self.root.geometry("400x250")
        self.root.resizable(False, False)

        # 居中显示
        self.center_window(self.root)

        # 设置样式
        self.root.configure(bg='#f0f0f0')

        # 结果存储
        self.username = None
        self.password = None
        self.login_success = False

        self.setup_ui()

    def center_window(self, window):
        """窗口居中显示"""
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f'{width}x{height}+{x}+{y}')

    def setup_ui(self):
        """设置UI界面"""
        # 标题
        title_label = tk.Label(
            self.root,
            text="Space-Track 账户登录",
            font=("Arial", 14, "bold"),
            bg='#f0f0f0',
            fg='#333'
        )
        title_label.pack(pady=20)

        # 用户名框架
        username_frame = tk.Frame(self.root, bg='#f0f0f0')
        username_frame.pack(pady=5)

        tk.Label(username_frame, text="用户名:", bg='#f0f0f0', font=("Arial", 11)).pack(side=tk.LEFT, padx=(0, 10))
        self.username_entry = tk.Entry(username_frame, width=35, font=("Arial", 10))
        self.username_entry.pack(side=tk.LEFT)
        self.username_entry.insert(0, "panhy2000_hongyi@163.com")

        # 密码框架
        password_frame = tk.Frame(self.root, bg='#f0f0f0')
        password_frame.pack(pady=10)

        tk.Label(password_frame, text="密码:", bg='#f0f0f0', font=("Arial", 11)).pack(side=tk.LEFT, padx=(0, 10))
        self.password_entry = tk.Entry(password_frame, width=35, show="*", font=("Arial", 10))
        self.password_entry.pack(side=tk.LEFT)

        # 提示文本
        tip_label = tk.Label(
            self.root,
            text="请使用Space-Track.org的账户密码登录",
            font=("Arial", 9),
            bg='#f0f0f0',
            fg='#666'
        )
        tip_label.pack(pady=5)

        # 按钮框架
        button_frame = tk.Frame(self.root, bg='#f0f0f0')
        button_frame.pack(pady=20)

        # 登录按钮
        login_btn = tk.Button(
            button_frame,
            text="登录",
            command=self.on_login,
            bg='#4CAF50',
            fg='white',
            font=("Arial", 11, "bold"),
            width=10,
            height=1
        )
        login_btn.pack(side=tk.LEFT, padx=10)

        # 取消按钮
        cancel_btn = tk.Button(
            button_frame,
            text="取消",
            command=self.on_cancel,
            bg='#f44336',
            fg='white',
            font=("Arial", 11),
            width=10,
            height=1
        )
        cancel_btn.pack(side=tk.LEFT, padx=10)

        # 绑定回车键
        self.root.bind('<Return>', lambda e: self.on_login())

        # 初始焦点
        if self.username_entry.get():
            self.password_entry.focus_set()
        else:
            self.username_entry.focus_set()

    def on_login(self):
        """登录按钮点击事件"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username:
            messagebox.showwarning("输入错误", "请输入用户名")
            self.username_entry.focus_set()
            return

        if not password:
            messagebox.showwarning("输入错误", "请输入密码")
            self.password_entry.focus_set()
            return

        # 存储凭据
        self.username = username
        self.password = password
        self.login_success = True

        # 关闭窗口
        self.root.quit()

    def on_cancel(self):
        """取消按钮点击事件"""
        self.root.quit()

    def show(self):
        """显示窗口并返回结果"""
        self.root.mainloop()
        self.root.destroy()
        return self.login_success, self.username, self.password


class ProgressWindow:
    """进度窗口类"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("TLE数据下载进度")
        self.root.geometry("600x500")
        self.root.resizable(True, True)

        # 居中显示
        self.center_window(self.root)

        # 设置网格权重
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self.setup_ui()

        # 消息队列用于线程间通信
        self.message_queue = queue.Queue()

    def center_window(self, window):
        """窗口居中显示"""
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f'{width}x{height}+{x}+{y}')

    def setup_ui(self):
        """设置UI界面"""
        # 主框架
        main_frame = tk.Frame(self.root)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        # 配置网格
        main_frame.grid_rowconfigure(4, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)

        # 标题
        title_label = tk.Label(
            main_frame,
            text="TLE数据下载进度",
            font=("Arial", 14, "bold"),
            pady=10
        )
        title_label.grid(row=0, column=0, sticky="w")

        # 总体进度条
        self.overall_label = tk.Label(
            main_frame,
            text="总体进度: 0/5",
            font=("Arial", 11)
        )
        self.overall_label.grid(row=1, column=0, sticky="w", pady=(5, 0))

        self.overall_progress = ttk.Progressbar(
            main_frame,
            length=550,
            mode='determinate',
            maximum=5
        )
        self.overall_progress.grid(row=2, column=0, sticky="ew", pady=5)

        # 当前项目进度
        self.current_label = tk.Label(
            main_frame,
            text="当前下载: 等待开始...",
            font=("Arial", 11)
        )
        self.current_label.grid(row=3, column=0, sticky="w", pady=(10, 5))

        # 详细信息标签
        tk.Label(
            main_frame,
            text="下载日志:",
            font=("Arial", 11)
        ).grid(row=4, column=0, sticky="w", pady=(10, 0))

        # 文本框框架
        text_frame = tk.Frame(main_frame)
        text_frame.grid(row=5, column=0, sticky="nsew", pady=5)

        # 配置文本框框架的网格
        text_frame.grid_rowconfigure(0, weight=1)
        text_frame.grid_columnconfigure(0, weight=1)

        # 详细信息文本框
        self.details_text = tk.Text(
            text_frame,
            height=15,
            font=("Consolas", 9),
            wrap="word"
        )
        self.details_text.grid(row=0, column=0, sticky="nsew")

        # 文本框滚动条
        text_scrollbar = tk.Scrollbar(text_frame, command=self.details_text.yview)
        text_scrollbar.grid(row=0, column=1, sticky="ns")
        self.details_text.config(yscrollcommand=text_scrollbar.set)

        # 状态标签
        self.status_label = tk.Label(
            main_frame,
            text="准备开始下载...",
            font=("Arial", 10)
        )
        self.status_label.grid(row=6, column=0, sticky="w", pady=(10, 5))

        # 关闭按钮框架
        button_frame = tk.Frame(main_frame)
        button_frame.grid(row=7, column=0, pady=10)

        # 关闭按钮
        self.close_btn = tk.Button(
            button_frame,
            text="关闭窗口",
            command=self.close,
            bg='#2196F3',
            fg='white',
            font=("Arial", 11, "bold"),
            width=15,
            height=1,
            state='disabled'
        )
        self.close_btn.pack()

    def add_detail(self, text):
        """添加详细信息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.details_text.insert(tk.END, f"[{timestamp}] {text}\n")
        self.details_text.see(tk.END)

    def update_overall(self, current, total):
        """更新总体进度"""
        self.overall_label.config(text=f"总体进度: {current}/{total}")
        self.overall_progress['value'] = current

    def update_current(self, text):
        """更新当前项目状态"""
        self.current_label.config(text=f"当前下载: {text}")

    def update_status(self, text):
        """更新状态标签"""
        self.status_label.config(text=text)

    def enable_close(self):
        """启用关闭按钮"""
        self.close_btn.config(state='normal')

    def close(self):
        """关闭窗口"""
        self.root.quit()
        self.root.destroy()

    def process_queue(self):
        """处理消息队列"""
        try:
            while True:
                msg_type, *args = self.message_queue.get_nowait()
                if msg_type == 'log':
                    self.add_detail(args[0])
                elif msg_type == 'overall':
                    self.update_overall(args[0], args[1])
                elif msg_type == 'current':
                    self.update_current(args[0])
                elif msg_type == 'status':
                    self.update_status(args[0])
                elif msg_type == 'enable_close':
                    self.enable_close()
                elif msg_type == 'close':
                    self.close()
                    return
        except queue.Empty:
            pass
        finally:
            # 继续检查队列
            self.root.after(100, self.process_queue)

    def start(self):
        """启动窗口"""
        # 开始处理消息队列
        self.root.after(100, self.process_queue)
        self.root.mainloop()


class SpaceTrackTLEBatch:
    def __init__(self, progress_window):
        self.base_url = "https://www.space-track.org"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': '*/*'
        })

        # 账户信息（从GUI获取）
        self.username = None
        self.password = None

        # 轨道类型列表
        self.orbit_types = ['GEO', 'LEO', 'MEO', 'HEO', 'ALL']

        # 进度窗口
        self.progress_window = progress_window

    def _queue_message(self, msg_type, *args):
        """发送消息到队列"""
        if self.progress_window and hasattr(self.progress_window, 'message_queue'):
            self.progress_window.message_queue.put((msg_type, *args))

    def login(self):
        """登录Space-Track"""
        self._queue_message('log', "正在登录Space-Track...")

        try:
            resp = self.session.post(
                f'{self.base_url}/ajaxauth/login',
                data={'identity': self.username, 'password': self.password},
                timeout=30
            )

            self._queue_message('log', f"登录状态码: {resp.status_code}")

            if resp.status_code == 200:
                # 验证登录是否成功
                test_url = f'{self.base_url}/basicspacedata/query/class/boxscore/format/json'
                test_resp = self.session.get(test_url, timeout=15)

                if test_resp.status_code == 200:
                    self._queue_message('log', "登录成功并通过验证")
                    return True
                else:
                    self._queue_message('log', f"API验证失败: {test_resp.status_code}")
                    return False
            else:
                self._queue_message('log', f"登录失败: {resp.text[:200]}")
                return False

        except Exception as e:
            self._queue_message('log', f"登录错误: {e}")
            return False

    def download_orbit_tle(self, orbit_type):
        """
        下载指定轨道类型的TLE数据
        使用已验证的B方案查询
        """
        # 原始成功的查询基础
        base_query = "class/gp/EPOCH/%3Enow-30/MEAN_MOTION/0.99--1.01/ECCENTRICITY/%3C0.01/OBJECT_TYPE/payload/orderby/NORAD_CAT_ID,EPOCH"

        # 不同轨道的参数调整
        orbit_params = {
            'GEO': {'mean_motion': '0.99--1.01', 'eccentricity': '%3C0.01'},
            'LEO': {'mean_motion': '%3E11.25', 'eccentricity': '%3C0.1'},
            'MEO': {'mean_motion': '1.99--2.01', 'eccentricity': '%3C0.1'},
            'HEO': {'mean_motion': '0.5--2.5', 'eccentricity': '%3E0.2'},
            'ALL': {}
        }

        params = orbit_params.get(orbit_type, {})

        if orbit_type == 'ALL':
            # ALL使用简化查询
            url = f"{self.base_url}/basicspacedata/query/class/gp/OBJECT_TYPE/payload/orderby/NORAD_CAT_ID,EPOCH/format/3le"
        else:
            # 替换参数
            query = base_query
            if 'mean_motion' in params:
                query = query.replace('MEAN_MOTION/0.99--1.01', f'MEAN_MOTION/{params["mean_motion"]}')
            if 'eccentricity' in params:
                query = query.replace('ECCENTRICITY/%3C0.01', f'ECCENTRICITY/{params["eccentricity"]}')

            url = f"{self.base_url}/basicspacedata/query/{query}/format/3le"

        self._queue_message('log', f"正在下载 {orbit_type} 轨道数据...")
        self._queue_message('current', f"{orbit_type} 轨道数据")

        try:
            resp = self.session.get(url, timeout=60)

            if resp.status_code == 200 and resp.content:
                # 解码并处理数据
                text = resp.content.decode('utf-8').strip()
                lines = text.split('\n')

                self._queue_message('log', f"下载成功: {len(lines)} 行")

                # 统计TLE条目数（每3行一个TLE）
                tle_count = len([l for l in lines if l.startswith('1 ')])
                self._queue_message('log', f"TLE条目: {tle_count} 个")

                return text
            else:
                self._queue_message('log', f"下载失败: HTTP {resp.status_code}")
                if resp.content:
                    self._queue_message('log', f"错误信息: {resp.text[:150]}")
                return None

        except Exception as e:
            self._queue_message('log', f"下载错误: {e}")
            return None

    def save_tle_file(self, data, orbit_type):
        """保存TLE数据到文件"""
        if not data:
            self._queue_message('log', f"{orbit_type}: 无数据可保存")
            return False

        # 文件名
        filename = f"{orbit_type}.txt"

        try:
            # 直接覆盖写入
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(data)

            # 获取文件信息
            file_size = os.path.getsize(filename)
            with open(filename, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            self._queue_message('log', f"已保存: {filename}")
            self._queue_message('log', f"文件大小: {file_size:,} 字节 ({file_size / 1024:.1f} KB)")
            self._queue_message('log', f"行数: {len(lines)}")

            # 显示文件预览
            if len(lines) > 0:
                self._queue_message('log', f"文件前3行预览:")
                for i in range(min(3, len(lines))):
                    self._queue_message('log', f"  {i + 1}: {lines[i].rstrip()}")

            return True

        except Exception as e:
            self._queue_message('log', f"保存失败: {e}")
            return False

    def run_batch_download(self):
        """批量下载所有轨道类型的数据"""
        try:
            self._queue_message('log', "=" * 60)
            self._queue_message('log', "Space-Track TLE 批量下载器")
            self._queue_message('log', "=" * 60)
            self._queue_message('log', f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            self._queue_message('log', "-" * 60)
            self._queue_message('status', "正在登录Space-Track...")

            # 1. 登录
            if not self.login():
                self._queue_message('log', "登录失败，程序终止")
                self._queue_message('status', "登录失败！")
                self._queue_message('enable_close')
                return

            self._queue_message('log', "")
            self._queue_message('log', "开始批量下载五个轨道类型的数据...")
            self._queue_message('log', "=" * 60)
            self._queue_message('status', "开始下载...")

            # 2. 依次下载每个轨道类型
            results = {}
            total_start_time = time.time()

            for i, orbit_type in enumerate(self.orbit_types, 1):
                self._queue_message('log', f"[{i}/5] {'=' * 40}")
                self._queue_message('log', f"处理: {orbit_type}")
                self._queue_message('log', f"{'=' * 40}")

                # 更新进度窗口
                self._queue_message('overall', i - 1, len(self.orbit_types))

                orbit_start_time = time.time()

                # 下载数据
                data = self.download_orbit_tle(orbit_type)
                results[orbit_type] = data

                # 保存文件
                if data:
                    self.save_tle_file(data, orbit_type)

                orbit_time = time.time() - orbit_start_time
                self._queue_message('log', f"处理用时: {orbit_time:.1f} 秒")

                # 如果不是最后一个，等待一下避免请求过快
                if i < len(self.orbit_types):
                    wait_time = 2
                    self._queue_message('log', f"等待{wait_time}秒后继续...")
                    time.sleep(wait_time)

            # 更新最后进度
            self._queue_message('overall', len(self.orbit_types), len(self.orbit_types))

            total_time = time.time() - total_start_time

            # 3. 显示最终报告
            self._queue_message('log', "")
            self._queue_message('log', "批量下载完成报告")
            self._queue_message('log', "=" * 60)
            self._queue_message('log', f"完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            self._queue_message('log', f"总用时: {total_time:.1f} 秒")
            self._queue_message('log', "-" * 60)

            successful = 0
            total_lines = 0
            total_tles = 0

            for orbit_type in self.orbit_types:
                data = results.get(orbit_type)
                if data:
                    lines = data.split('\n')
                    tle_count = len([l for l in lines if l.startswith('1 ')])

                    self._queue_message('log', f"{orbit_type}.txt: {len(lines):,} 行, {tle_count} 个TLE条目")
                    successful += 1
                    total_lines += len(lines)
                    total_tles += tle_count
                else:
                    self._queue_message('log', f"{orbit_type}: 下载失败")

            self._queue_message('log', "-" * 60)
            self._queue_message('log', f"完成情况: {successful}/5 个文件下载成功")
            self._queue_message('log', f"总计: {total_lines:,} 行, {total_tles} 个TLE条目")

            # 4. 显示生成的文件列表
            self._queue_message('log', "")
            self._queue_message('log', "当前目录生成的文件:")
            self._queue_message('log', "-" * 40)
            for orbit_type in self.orbit_types:
                filename = f"{orbit_type}.txt"
                if os.path.exists(filename):
                    file_size = os.path.getsize(filename)
                    with open(filename, 'r', encoding='utf-8') as f:
                        lines = len(f.readlines())

                    size_kb = file_size / 1024
                    self._queue_message('log', f"  {filename:<10} - {lines:>6,} 行 ({size_kb:>6.1f} KB)")
                else:
                    self._queue_message('log', f"  {filename:<10} - 文件未生成")

            self._queue_message('log', "")
            self._queue_message('log', "所有操作已完成！")
            self._queue_message('log', "=" * 60)

            # 下载完成，启用关闭按钮
            self._queue_message('status', "下载完成！点击关闭按钮退出")
            self._queue_message('enable_close')

        except Exception as e:
            self._queue_message('log', f"程序运行错误: {e}")
            import traceback
            error_msg = traceback.format_exc()
            self._queue_message('log', error_msg)
            self._queue_message('status', "程序出错！")
            self._queue_message('enable_close')


def main():
    """主函数"""
    # 显示登录窗口
    login_window = LoginWindow()
    login_success, username, password = login_window.show()

    if not login_success:
        print("用户取消登录")
        return

    # 创建进度窗口并启动
    progress_window = ProgressWindow()

    # 创建下载器实例
    downloader = SpaceTrackTLEBatch(progress_window)
    downloader.username = username
    downloader.password = password

    # 在新线程中运行下载
    download_thread = threading.Thread(target=downloader.run_batch_download)
    download_thread.daemon = True
    download_thread.start()

    # 启动进度窗口（在主线程中运行事件循环）
    progress_window.start()

    # 等待下载线程完成
    download_thread.join()


if __name__ == "__main__":
    main()
