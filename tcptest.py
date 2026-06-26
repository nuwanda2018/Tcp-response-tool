import customtkinter as ctk
from tkinter import filedialog, messagebox
import socket
import threading
import os
import datetime

ctk.set_appearance_mode("system")  # 可切换 "light" "dark" "system"  修改部分注释
# ctk.set_default_color_theme("light")  # 可选 "blue" "green" "dark-blue"

class TCPServerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TCP测试工具 v3.0.1")
        self.root.geometry("1200x780")
        self.response_rules = {}
        self.server_threads = {}
        self.server_sockets = {}
        self.active_clients = []
        self.current_filters = set()
        self.server_running = False

        self.create_widgets()

    def create_widgets(self):
        # 标题栏
        title = ctk.CTkLabel(self.root, text="TCP测试工具 v3.0.1", font=ctk.CTkFont(family="微软雅黑",size=28, weight="bold"))
        title.pack(pady=(18,7))
        author = ctk.CTkLabel(self.root, text="Nuwanda", font=ctk.CTkFont(family="Broadway",size=14))
        author.pack(pady=(0,0))
        # 顶部设置区
        top_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        top_frame.pack(side="top", fill="x", padx=24, pady=(0, 7))

        # 服务器设置
        server_group = ctk.CTkFrame(top_frame, corner_radius=15)
        server_group.pack(side="left", fill="x", padx=(0,18), pady=0, ipadx=8, ipady=8)

        ctk.CTkLabel(server_group, text="监听IP:").grid(row=0, column=0, padx=6, pady=6)
        self.entry_ip = ctk.CTkEntry(server_group, width=110)
        self.entry_ip.insert(0, "0.0.0.0")
        self.entry_ip.grid(row=0, column=1, padx=5, pady=6)

        ctk.CTkLabel(server_group, text="端口:").grid(row=0, column=2, padx=5, pady=6)
        self.entry_port = ctk.CTkEntry(server_group, width=70)
        self.entry_port.insert(0, "51230")
        self.entry_port.grid(row=0, column=3, padx=5, pady=6)

        self.btn_add = ctk.CTkButton(server_group, text="添加监听", command=self.add_listener, width=110)
        self.btn_add.grid(row=0, column=4, padx=(10,4), pady=6)
        self.btn_remove = ctk.CTkButton(server_group, text="移除选中", command=self.remove_listener, width=100, fg_color="#f87171", hover_color="#dc2626", text_color="white")
        self.btn_remove.grid(row=0, column=5, padx=5, pady=6)

        self.listbox_listeners = ctk.CTkTextbox(server_group, height=150, width=500, font=("微软雅黑", 14), corner_radius=8, wrap="none", border_width=1)
        self.listbox_listeners.grid(row=1, column=0, columnspan=6, padx=5, pady=(2,8), sticky="ew")
        self.listbox_listeners.configure(state="disabled")

        # 配置文件操作
        config_group = ctk.CTkFrame(top_frame, corner_radius=15)
        config_group.pack(side="left", fill="x", padx=(0,18), pady=0)
        self.btn_load = ctk.CTkButton(config_group, text="加载配置文件", command=self.load_config, width=150)
        self.btn_load.pack(padx=12, pady=18)

        # 服务器控制
        control_group = ctk.CTkFrame(top_frame, corner_radius=15)
        control_group.pack(side="left", fill="x", padx=(0,18), pady=0)
        self.btn_start = ctk.CTkButton(control_group, text="启动所有服务器", command=self.start_all_servers, width=150)
        self.btn_start.pack(padx=12, pady=18)
        control_group = ctk.CTkFrame(top_frame, corner_radius=15)
        control_group.pack(side="left", fill="x", padx=(0,18), pady=0)
        self.btn_stop = ctk.CTkButton(control_group, text="停止所有服务器", command=self.stop_all_servers, width=150,state="disabled")
        self.btn_stop.pack(padx=12, pady=18)
   
    

        # 日志区
        log_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        log_frame.pack(fill="both", expand=True, padx=22, pady=(0,10))

        # 状态日志
        status_group = ctk.CTkFrame(log_frame, corner_radius=15)
        status_group.pack(side="left", fill="both", expand=True, padx=(0,10), pady=0)
        ctk.CTkLabel(status_group, text="网络连接状态日志", font=ctk.CTkFont("微软雅黑",size=22)).pack(anchor="w", padx=18, pady=(10,0))
        self.text_status_log = ctk.CTkTextbox(status_group, height=330, font=("微软雅黑", 14), corner_radius=10, wrap="word", border_width=1)
        self.text_status_log.pack(fill="both", expand=True, padx=16, pady=(6,16))

        # 数据日志
        data_group = ctk.CTkFrame(log_frame, corner_radius=15)
        data_group.pack(side="right", fill="both", expand=True, padx=(10,0), pady=0)
        # ctk.CTkLabel(data_group, text="数据响应日志", font=ctk.CTkFont("微软雅黑",size=17, weight="bold")).pack(anchor="w", padx=18, pady=(10,0))
        ctk.CTkLabel(data_group, text="数据响应日志", font=ctk.CTkFont(family="微软雅黑", size=22)).pack(anchor="w", padx=18, pady=(10,0))
        self.text_data_log = ctk.CTkTextbox(data_group, height=330, font=("微软雅黑", 14), corner_radius=10, wrap="word", border_width=1)
        self.text_data_log.pack(fill="both", expand=True, padx=16, pady=(6,4))
        filter_frame = ctk.CTkFrame(data_group, fg_color="transparent")
        filter_frame.pack(fill="x", padx=16, pady=(0,10))
        self.filter_button = ctk.CTkButton(filter_frame, text="设置日志过滤", command=self.set_log_filter, width=150)
        self.filter_button.pack(side="left", padx=0, pady=0)

        # 主题切换
        theme_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        theme_frame.pack(side="bottom", anchor="e", fill="x", padx=22, pady=(0,6))
        ctk.CTkLabel(theme_frame, text="主题:", font=("微软雅黑", 14)).pack(side="left", padx=(0,4))
        self.theme_option = ctk.CTkOptionMenu(theme_frame, values=["system","light","dark"], command=self.change_theme, width=100)
        self.theme_option.set("system")
        self.theme_option.pack(side="left", padx=0)

        # 初始化监听列表数据
        self.listeners_data = []
    
    def change_theme(self, mode):
        ctk.set_appearance_mode(mode)

    def set_log_filter(self):
        listeners = self.listeners_data
        if not listeners:
            messagebox.showinfo("提示", "没有可选的监听IP和端口", parent=self.root)
            return

        filter_window = ctk.CTkToplevel(self.root)
        filter_window.title("选择日志过滤条件")
        filter_window.geometry("340x380")
        filter_window.grab_set()
        filter_window.resizable(False, False)

        ctk.CTkLabel(filter_window, text="请选择过滤模式：", font=("微软雅黑", 14)).pack(pady=(18,0))

        mode_var = ctk.StringVar(value="multi")
        rb_multi = ctk.CTkRadioButton(filter_window, text="多选", variable=mode_var, value="multi")
        rb_single = ctk.CTkRadioButton(filter_window, text="单选", variable=mode_var, value="single")
        rb_multi.pack(anchor="w", padx=22, pady=(10,0))
        rb_single.pack(anchor="w", padx=22, pady=(0,6))

        listbox = ctk.CTkScrollableFrame(filter_window, height=170)
        listbox.pack(fill="both", expand=True, padx=18, pady=(0,10))

        # 用CheckBox多选，单选时只允许选一个
        check_vars = []
        for idx, listener in enumerate(listeners):
            var = ctk.BooleanVar(value=listener in self.current_filters)
            cb = ctk.CTkCheckBox(listbox, text=listener, variable=var)
            cb.pack(anchor="w", pady=2)
            check_vars.append((listener, var, cb))

        def on_mode_change():
            if mode_var.get() == "single":
                # 单选模式，只允许一个被勾选
                for l, v, cb in check_vars:
                    cb.configure(command=lambda lv=(l, v, cb): check_only_one(lv))
            else:
                for l, v, cb in check_vars:
                    cb.configure(command=None)
        def check_only_one(selected_tuple):
            l, v, cb = selected_tuple
            if v.get():
                # 取消其他
                for l2, v2, cb2 in check_vars:
                    if l2 != l:
                        v2.set(False)
        mode_var.trace_add("write", lambda *args: on_mode_change())
        on_mode_change()

        btn_frame = ctk.CTkFrame(filter_window, fg_color="transparent")
        btn_frame.pack(pady=8, fill="x")
        def apply_filter():
            if mode_var.get() == "multi":
                selected = [l for l, v, cb in check_vars if v.get()]
            else:
                selected = [l for l, v, cb in check_vars if v.get()]
                if len(selected) > 1:
                    selected = selected[:1]
            self.current_filters = set(selected)
            if selected:
                self.log_status_message(f"日志过滤: {', '.join(self.current_filters)}")
            else:
                self.log_status_message("日志过滤已清除")
            filter_window.destroy()
        def clear_filter():
            for l, v, cb in check_vars:
                v.set(False)
            self.current_filters = set()
            self.log_status_message("日志过滤已清除")
            filter_window.destroy()
        ctk.CTkButton(btn_frame, text="应用过滤", command=apply_filter, width=90).pack(side="left", padx=6)
        ctk.CTkButton(btn_frame, text="关闭过滤", command=clear_filter, width=90, fg_color="#f87171", hover_color="#dc2626", text_color="white").pack(side="left", padx=12)
        ctk.CTkButton(btn_frame, text="取消", command=filter_window.destroy, width=80, fg_color="#94a3b8", text_color="white").pack(side="left", padx=8)

        # 居中
        self.root.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - 340) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - 380) // 2
        filter_window.geometry(f"+{x}+{y}")

    def load_config(self):
        file_path = filedialog.askopenfilename(title="选择配置文件", filetypes=[("Text files", "*.txt")])
        if not file_path:
            return
        try:
            self.response_rules.clear()
            current_received = None
            current_response = []
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    if line.startswith("[IP_PORT]"):
                        continue
                    if line.startswith("{") and line.endswith("}"):
                        listener = line[1:-1]
                        if listener not in self.listeners_data:
                            self.listeners_data.append(listener)
                            self.update_listeners_box()
                        continue
                    if ';' in line and not line.startswith('//'):
                        if current_received and current_response:
                            self.response_rules[current_received] = ''.join(current_response)
                        parts = line.split(';')
                        current_received = parts[0].strip().replace(' ', '').upper()
                        current_response = []
                        if len(parts) > 1 and '//' in parts[1]:
                            response_part = parts[1].split('//')[1].strip()
                            if response_part:
                                current_response.append(response_part.replace(' ', '').upper())
                    elif line.startswith('//') and current_received:
                        response_part = line.split('//')[1].strip()
                        if response_part:
                            current_response.append(response_part.replace(' ', '').upper())
            if current_received and current_response:
                self.response_rules[current_received] = ''.join(current_response)
            self.log_status_message(f"成功加载配置文件: {os.path.basename(file_path)}")
            self.log_status_message(f"已加载 {len(self.response_rules)} 条响应规则")
        except Exception as e:
            messagebox.showerror("错误", f"加载配置文件失败: {str(e)}", parent=self.root)

    def add_listener(self):
        ip = self.entry_ip.get()
        port = self.entry_port.get()
        try:
            port = int(port)
            if not 0 < port <= 65535:
                raise ValueError("端口号必须在1-65535之间")
            listener = f"{ip}:{port}"
            if listener not in self.listeners_data:
                self.listeners_data.append(listener)
                self.update_listeners_box()
            else:
                messagebox.showinfo("提示", "监听已存在", parent=self.root)
        except ValueError as e:
            messagebox.showerror("错误", f"无效的端口号: {str(e)}", parent=self.root)

    def remove_listener(self):
            # 获取用户在监听列表中选中的条目
            selected_text = self.listbox_listeners.get("sel.first", "sel.last")
            selected_listener = selected_text.strip()

            if not selected_listener:
                messagebox.showinfo("提示", "请先选中要移除的监听地址", parent=self.root)
                return

            if selected_listener in self.listeners_data:
                self.listeners_data.remove(selected_listener)
                self.update_listeners_box()
                self.log_status_message(f"监听地址已移除: {selected_listener}")
            else:
                messagebox.showerror("错误", "未找到选中的监听地址", parent=self.root)

    def update_listeners_box(self):
        self.listbox_listeners.configure(state="normal")
        self.listbox_listeners.delete("0.0", ctk.END)
        for l in self.listeners_data:
            self.listbox_listeners.insert(ctk.END, l + "\n")
        self.listbox_listeners.configure(state="normal")  # 允许交互

    def start_all_servers(self):
        self.server_running = True
        for listener in self.listeners_data:
            ip, port = listener.split(":")
            port = int(port)
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_socket.bind((ip, port))
            server_socket.listen(5)
            self.server_sockets[listener] = server_socket
            thread = threading.Thread(target=self.start_server, args=(listener, server_socket), daemon=True)
            self.server_threads[listener] = thread
            thread.start()
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.log_status_message("所有服务器已启动")

    def start_server(self, listener, server_socket):
        ip, port = listener.split(":")
        self.log_status_message(f"服务器已启动: {ip}:{port}")
        while self.server_running:
            try:
                server_socket.settimeout(1)
                client_socket, client_address = server_socket.accept()
                self.active_clients.append(client_socket)
                self.log_status_message(
                    f"客户端连接: {client_address[0]}:{client_address[1]} -> 服务端 {ip}:{port}"
                )
                threading.Thread(target=self.handle_client, args=(client_socket, client_address, listener), daemon=True).start()
            except socket.timeout:
                continue

    def stop_all_servers(self):
        self.server_running = False
        for client_socket in self.active_clients:
            try:
                client_socket.close()
            except:
                pass
        self.active_clients.clear()
        for listener, server_socket in self.server_sockets.items():
            try:
                server_socket.close()
                self.log_status_message(f"服务器已停止: {listener}")
            except:
                pass
        self.server_threads.clear()
        self.server_sockets.clear()
        self.btn_start.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        self.log_status_message("所有服务器已停止")

    def handle_client(self, client_socket, client_address, listener):
        try:
            while self.server_running:
                data = client_socket.recv(1024)
                if not data:
                    break
                received_msg = data.hex().upper()
                self.log_data_message(f"[{listener}] 收到消息: {received_msg}")
                response_msg = self.response_rules.get(received_msg, None)
                if response_msg:
                    try:
                        response_bytes = bytes.fromhex(response_msg)
                        client_socket.send(response_bytes)
                        self.log_data_message(f"[{listener}] 已发送响应: {response_msg}")
                    except Exception as e:
                        self.log_data_message(f"[{listener}] 响应消息格式错误: {str(e)}")
        except Exception as e:
            self.log_status_message(f"[{listener}] 客户端错误: {str(e)}")
        finally:
            client_socket.close()
            self.log_status_message(f"[{listener}] 客户端断开: {client_address[0]}:{client_address[1]}")

    def log_status_message(self, message):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.text_status_log.configure(state="normal")
        self.text_status_log.insert(ctk.END, f"[{timestamp}] {message}\n")
        self.text_status_log.see(ctk.END)
        self.text_status_log.configure(state="disabled")

    def log_data_message(self, message):
        if self.current_filters:
            if not any(f in message for f in self.current_filters):
                return
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.text_data_log.configure(state="normal")
        self.text_data_log.insert(ctk.END, f"[{timestamp}] {message}\n")
        self.text_data_log.see(ctk.END)
        self.text_data_log.configure(state="disabled")

    def on_closing(self):
        if self.server_running:
            self.stop_all_servers()
        self.root.destroy()

if __name__ == "__main__":
    root = ctk.CTk()
    app = TCPServerApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()