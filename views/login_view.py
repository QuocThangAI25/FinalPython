# views/login_view.py
import tkinter as tk
from tkinter import ttk, messagebox
from database import login
from config import COLORS

class LoginView:
    def __init__(self, parent, on_login_success):
        self.parent = parent
        self.on_login_success = on_login_success
        
        # Cấu hình cửa sổ
        parent.configure(bg='#2c3e50')
        
        # === CĂN GIỮA MÀN HÌNH ===
        window_width = 450
        window_height = 520
        
        # Lấy kích thước màn hình
        screen_width = parent.winfo_screenwidth()
        screen_height = parent.winfo_screenheight()
        
        # Tính toán vị trí giữa màn hình
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        # Đặt kích thước và vị trí
        parent.geometry(f"{window_width}x{window_height}+{x}+{y}")
        parent.resizable(False, False)
        
        self.setup_ui()
    
    def setup_ui(self):
        # Frame chính
        self.main_frame = tk.Frame(self.parent, bg='#2c3e50')
        self.main_frame.pack(expand=True, fill='both')
        
        # Card đăng nhập
        login_card = tk.Frame(self.main_frame, bg='white', relief='flat', bd=0, 
                              highlightthickness=0, width=380, height=450)
        login_card.pack_propagate(False)
        login_card.pack(expand=True)
        
        # Header với icon
        header_frame = tk.Frame(login_card, bg='#3498db', height=100)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Icon xe
        icon_label = tk.Label(header_frame, text="🚗", font=('Segoe UI Emoji', 48), 
                              bg='#3498db', fg='white')
        icon_label.pack(pady=15)
        
        # Title
        tk.Label(login_card, text="ĐĂNG NHẬP HỆ THỐNG", 
                font=('Arial', 16, 'bold'), bg='white', fg='#2c3e50').pack(pady=(20, 5))
        tk.Label(login_card, text="Quản lý cho thuê xe", 
                font=('Arial', 10), bg='white', fg='#7f8c8d').pack(pady=(0, 20))
        
        # Form đăng nhập
        form_frame = tk.Frame(login_card, bg='white')
        form_frame.pack(padx=35, pady=5, fill='x')
        
        # Tên đăng nhập
        tk.Label(form_frame, text="Tên đăng nhập", font=('Arial', 10, 'bold'), 
                bg='white', fg='#2c3e50').pack(anchor='w', pady=(0, 5))
        
        self.username_entry = tk.Entry(form_frame, font=('Arial', 11), 
                                        bg='#f8f9fa', relief='solid', bd=1, 
                                        highlightthickness=0)
        self.username_entry.pack(fill='x', pady=(0, 15), ipady=8)
        self.username_entry.insert(0, "quocthang")
        self.username_entry.bind('<FocusIn>', lambda e: self.username_entry.configure(bg='white'))
        self.username_entry.bind('<FocusOut>', lambda e: self.username_entry.configure(bg='#f8f9fa'))
        
        # Mật khẩu
        tk.Label(form_frame, text="Mật khẩu", font=('Arial', 10, 'bold'), 
                bg='white', fg='#2c3e50').pack(anchor='w', pady=(0, 5))
        
        self.password_entry = tk.Entry(form_frame, font=('Arial', 11), 
                                        bg='#f8f9fa', relief='solid', bd=1, 
                                        highlightthickness=0, show="•")
        self.password_entry.pack(fill='x', pady=(0, 20), ipady=8)
        self.password_entry.bind('<FocusIn>', lambda e: self.password_entry.configure(bg='white'))
        self.password_entry.bind('<FocusOut>', lambda e: self.password_entry.configure(bg='#f8f9fa'))
        
        # Nút đăng nhập
        login_btn = tk.Button(form_frame, text="ĐĂNG NHẬP", 
                              bg='#3498db', fg='white', 
                              font=('Arial', 11, 'bold'), 
                              cursor='hand2', relief='flat', bd=0,
                              command=self.do_login)
        login_btn.pack(fill='x', pady=(5, 10), ipady=10)
        
        # Hover effect cho nút
        def on_enter(e):
            login_btn.config(bg='#2980b9')
        def on_leave(e):
            login_btn.config(bg='#3498db')
        login_btn.bind('<Enter>', on_enter)
        login_btn.bind('<Leave>', on_leave)
        
        # Separator
        separator = tk.Frame(login_card, bg='#ecf0f1', height=1)
        separator.pack(fill='x', padx=35, pady=15)
        
        # Thông tin tài khoản mặc định
        info_frame = tk.Frame(login_card, bg='#f8f9fa', relief='flat', bd=0)
        info_frame.pack(fill='x', padx=35, pady=(0, 20))
        
        tk.Label(info_frame, text="📋 Tài khoản mặc định:", 
                font=('Arial', 9, 'bold'), bg='#f8f9fa', fg='#7f8c8d').pack(pady=(8, 3))
        
        info_text = tk.Frame(info_frame, bg='#f8f9fa')
        info_text.pack()
        tk.Label(info_text, text="Tên đăng nhập: ", font=('Arial', 9), 
                bg='#f8f9fa', fg='#555').pack(side='left')
        tk.Label(info_text, text="quocthang", font=('Arial', 9, 'bold'), 
                bg='#f8f9fa', fg='#3498db').pack(side='left')
        
        pass_text = tk.Frame(info_frame, bg='#f8f9fa')
        pass_text.pack(pady=(3, 8))
        tk.Label(pass_text, text="Mật khẩu: ", font=('Arial', 9), 
                bg='#f8f9fa', fg='#555').pack(side='left')
        tk.Label(pass_text, text="123123", font=('Arial', 9, 'bold'), 
                bg='#f8f9fa', fg='#3498db').pack(side='left')
        
        # Footer
        footer_frame = tk.Frame(login_card, bg='white')
        footer_frame.pack(fill='x', pady=(10, 0))
        tk.Label(footer_frame, text="© 2024 - Car Rental System", 
                font=('Arial', 8), bg='white', fg='#bdc3c7').pack()
        
        # Bind phím Enter
        self.password_entry.bind('<Return>', lambda e: self.do_login())
        self.username_entry.bind('<Return>', lambda e: self.password_entry.focus())
    
    def do_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Lỗi", "Vui lòng nhập tên đăng nhập và mật khẩu!")
            return
        
        user = login(username, password)
        if user:
            self.on_login_success(user)
        else:
            messagebox.showerror("Lỗi", "Sai tên đăng nhập hoặc mật khẩu!")
            self.password_entry.delete(0, tk.END)
            self.password_entry.focus()