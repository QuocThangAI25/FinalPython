# main.py
import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime
from PIL import Image, ImageTk
import requests
from io import BytesIO
import os
import threading

# === CẤU HÌNH MÀU SẮC ===
COLORS = {
    'primary': '#2c3e50',
    'secondary': '#3498db',
    'success': '#27ae60',
    'danger': '#e74c3c',
    'warning': '#f39c12',
    'light': '#ecf0f1',
    'dark': '#2c3e50',
    'white': '#ffffff',
    'bg': '#f0f2f5',
    'card_hover': '#f8f9fa'
}

# === KẾT NỐI DATABASE ===
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="car_rental_db"
    )

# === KHỞI TẠO DATABASE ===
def init_database():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cars (
                car_id VARCHAR(20) PRIMARY KEY,
                brand VARCHAR(50) NOT NULL,
                model VARCHAR(50) NOT NULL,
                year INT NOT NULL,
                price_per_day DECIMAL(10,2) NOT NULL,
                is_available BOOLEAN DEFAULT TRUE,
                image_url TEXT DEFAULT NULL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id VARCHAR(20) PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                phone VARCHAR(20) NOT NULL,
                email VARCHAR(100) NOT NULL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rentals (
                rental_id VARCHAR(20) PRIMARY KEY,
                car_id VARCHAR(20) NOT NULL,
                customer_id VARCHAR(20) NOT NULL,
                rent_date DATE NOT NULL,
                return_date DATE NOT NULL,
                total_cost DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (car_id) REFERENCES cars(car_id),
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            )
        """)
        
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Database initialized!")

# === CLASS CHÍNH ===
class CarRentalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Hệ Thống Quản Lý Cho Thuê Xe")
        self.root.geometry("1400x850")
        self.root.configure(bg=COLORS['bg'])
        self.root.state('zoomed')
        
        # Cache ảnh
        self.image_cache = {}
        
        # Khởi tạo database
        init_database()
        
        # Header
        self.create_header()
        
        # Main container
        self.main_container = tk.Frame(self.root, bg=COLORS['bg'])
        self.main_container.pack(fill='both', expand=True, padx=20, pady=(10, 20))
        
        # Menu
        self.create_menu()
        
        # Content area
        self.content_frame = tk.Frame(self.main_container, bg=COLORS['bg'])
        self.content_frame.pack(fill='both', expand=True, pady=(15, 0))
        
        # Filter panel
        self.create_filter_panel()
        
        # Hiển thị dashboard
        self.current_view = "dashboard"
        self.show_dashboard()
        
        # Footer
        self.create_footer()
    
    def create_header(self):
        header_frame = tk.Frame(self.root, bg=COLORS['primary'], height=80)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(
            header_frame,
            text="🚗 HỆ THỐNG QUẢN LÝ CHO THUÊ XE 🚗",
            font=('Arial', 26, 'bold'),
            bg=COLORS['primary'],
            fg='white'
        ).pack(pady=20)
    
    def create_menu(self):
        menu_frame = tk.Frame(self.main_container, bg=COLORS['primary'], height=55)
        menu_frame.pack(fill='x')
        menu_frame.pack_propagate(False)
        
        menus = [
            ("🏠 TẤT CẢ XE", "dashboard"),
            ("🚗 QUẢN LÝ XE", "cars"),
            ("👤 QUẢN LÝ KHÁCH HÀNG", "customers"),
            ("📄 QUẢN LÝ HỢP ĐỒNG", "rentals"),
            ("📊 THỐNG KÊ", "statistics")
        ]
        
        for text, view in menus:
            btn = tk.Button(
                menu_frame,
                text=text,
                font=('Arial', 12, 'bold'),
                bg=COLORS['primary'],
                fg='white',
                relief='flat',
                cursor='hand2',
                padx=25,
                pady=12,
                command=lambda v=view: self.switch_view(v)
            )
            btn.pack(side='left', padx=2)
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg='#34495e'))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg=COLORS['primary']))
    
    def create_filter_panel(self):
        self.filter_frame = tk.Frame(self.main_container, bg=COLORS['white'], width=280)
        self.filter_frame.pack(side='right', fill='y', padx=(15, 0))
        self.filter_frame.pack_propagate(False)
        
        tk.Label(
            self.filter_frame,
            text="🔍 BỘ LỌC",
            font=('Arial', 16, 'bold'),
            bg=COLORS['white'],
            fg=COLORS['primary']
        ).pack(pady=(20, 15))
        
        # Hãng xe
        tk.Label(
            self.filter_frame,
            text="HÃNG XE",
            font=('Arial', 11, 'bold'),
            bg=COLORS['white'],
            fg=COLORS['primary']
        ).pack(anchor='w', padx=20, pady=(10, 5))
        
        self.brand_filter_var = tk.StringVar(value="Tất cả")
        brand_combo = ttk.Combobox(
            self.filter_frame, 
            textvariable=self.brand_filter_var, 
            font=('Arial', 11),
            state='readonly',
            width=25
        )
        brand_combo['values'] = ['Tất cả', 'Toyota', 'Honda', 'Hyundai', 'Kia', 'Mazda', 'Mercedes', 'BMW', 'Ford']
        brand_combo.pack(padx=20, pady=(0, 10))
        brand_combo.bind('<<ComboboxSelected>>', lambda e: self.load_dashboard_data())
        
        # Khoảng giá
        tk.Label(
            self.filter_frame,
            text="KHOẢNG GIÁ",
            font=('Arial', 11, 'bold'),
            bg=COLORS['white'],
            fg=COLORS['primary']
        ).pack(anchor='w', padx=20, pady=(15, 5))
        
        price_frame = tk.Frame(self.filter_frame, bg=COLORS['white'])
        price_frame.pack(padx=20, pady=(0, 10), fill='x')
        
        tk.Label(price_frame, text="Từ:", font=('Arial', 10), bg=COLORS['white']).pack(side='left')
        self.min_price_entry = tk.Entry(price_frame, width=12, font=('Arial', 10))
        self.min_price_entry.pack(side='left', padx=(5, 10))
        
        tk.Label(price_frame, text="Đến:", font=('Arial', 10), bg=COLORS['white']).pack(side='left')
        self.max_price_entry = tk.Entry(price_frame, width=12, font=('Arial', 10))
        self.max_price_entry.pack(side='left', padx=(5, 0))
        
        # Số chỗ
        tk.Label(
            self.filter_frame,
            text="SỐ CHỖ",
            font=('Arial', 11, 'bold'),
            bg=COLORS['white'],
            fg=COLORS['primary']
        ).pack(anchor='w', padx=20, pady=(15, 5))
        
        self.seats_filter_var = tk.StringVar(value="Tất cả")
        seats_combo = ttk.Combobox(
            self.filter_frame, 
            textvariable=self.seats_filter_var, 
            font=('Arial', 11),
            state='readonly',
            width=25
        )
        seats_combo['values'] = ['Tất cả', '4 chỗ', '5 chỗ', '7 chỗ', '16 chỗ']
        seats_combo.pack(padx=20, pady=(0, 10))
        seats_combo.bind('<<ComboboxSelected>>', lambda e: self.load_dashboard_data())
        
        # Nút
        tk.Button(
            self.filter_frame,
            text="ÁP DỤNG BỘ LỌC",
            bg=COLORS['secondary'],
            fg='white',
            font=('Arial', 11, 'bold'),
            cursor='hand2',
            relief='flat',
            command=self.load_dashboard_data
        ).pack(padx=20, pady=(15, 8), fill='x')
        
        tk.Button(
            self.filter_frame,
            text="ĐẶT LẠI",
            bg=COLORS['warning'],
            fg='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief='flat',
            command=self.reset_filters
        ).pack(padx=20, pady=(0, 20), fill='x')
    
    def create_footer(self):
        footer_frame = tk.Frame(self.root, bg=COLORS['primary'], height=35)
        footer_frame.pack(fill='x', side='bottom')
        footer_frame.pack_propagate(False)
        
        tk.Label(
            footer_frame,
            text="© 2024 - Hệ Thống Quản Lý Cho Thuê Xe | Hotline: 1900 1234 | Email: support@carrental.com",
            font=('Arial', 9),
            bg=COLORS['primary'],
            fg='white'
        ).pack(pady=8)
    
    def switch_view(self, view):
        self.current_view = view
        
        if view == "dashboard":
            self.filter_frame.pack(side='right', fill='y', padx=(15, 0))
        else:
            self.filter_frame.pack_forget()
        
        if view == "dashboard":
            self.show_dashboard()
        elif view == "cars":
            self.show_cars_management()
        elif view == "customers":
            self.show_customers_management()
        elif view == "rentals":
            self.show_rentals_management()
        elif view == "statistics":
            self.show_statistics()
    
    def reset_filters(self):
        self.brand_filter_var.set("Tất cả")
        self.min_price_entry.delete(0, tk.END)
        self.max_price_entry.delete(0, tk.END)
        self.seats_filter_var.set("Tất cả")
        self.load_dashboard_data()
    
    # ==================== HÀM XỬ LÝ ẢNH ====================
    def get_car_image_url(self, brand, model):
        model_key = model.lower().replace(' ', '_')
        
        specific_images = {
            'vios': 'https://cdn-icons-png.flaticon.com/512/1998/1998629.png',
            'camry': 'https://cdn-icons-png.flaticon.com/512/1998/1998628.png',
            'fortuner': 'https://cdn-icons-png.flaticon.com/512/1998/1998640.png',
            'innova': 'https://cdn-icons-png.flaticon.com/512/1998/1998641.png',
            'city': 'https://cdn-icons-png.flaticon.com/512/1998/1998630.png',
            'civic': 'https://cdn-icons-png.flaticon.com/512/1998/1998631.png',
            'cr-v': 'https://cdn-icons-png.flaticon.com/512/1998/1998642.png',
            'accent': 'https://cdn-icons-png.flaticon.com/512/1998/1998632.png',
            'grand_i10': 'https://cdn-icons-png.flaticon.com/512/1998/1998643.png',
            'cerato': 'https://cdn-icons-png.flaticon.com/512/1998/1998633.png',
            'mazda3': 'https://cdn-icons-png.flaticon.com/512/1998/1998634.png',
            'c300': 'https://cdn-icons-png.flaticon.com/512/1998/1998635.png',
            '320i': 'https://cdn-icons-png.flaticon.com/512/1998/1998636.png',
            'ranger': 'https://cdn-icons-png.flaticon.com/512/1998/1998637.png',
        }
        
        for key, url in specific_images.items():
            if key in model_key:
                return url
        
        brand_images = {
            'Toyota': 'https://cdn-icons-png.flaticon.com/512/1998/1998628.png',
            'Honda': 'https://cdn-icons-png.flaticon.com/512/1998/1998630.png',
            'Hyundai': 'https://cdn-icons-png.flaticon.com/512/1998/1998632.png',
            'Kia': 'https://cdn-icons-png.flaticon.com/512/1998/1998633.png',
            'Mazda': 'https://cdn-icons-png.flaticon.com/512/1998/1998634.png',
            'Mercedes': 'https://cdn-icons-png.flaticon.com/512/1998/1998635.png',
            'BMW': 'https://cdn-icons-png.flaticon.com/512/1998/1998636.png',
            'Ford': 'https://cdn-icons-png.flaticon.com/512/1998/1998637.png'
        }
        
        return brand_images.get(brand, 'https://cdn-icons-png.flaticon.com/512/1998/1998628.png')
    
    def load_car_image(self, car_id, brand, model, image_url=None):
        try:
            if car_id in self.image_cache:
                return self.image_cache[car_id]
            
            if not image_url:
                image_url = self.get_car_image_url(brand, model)
            
            if image_url and image_url.startswith('http'):
                response = requests.get(image_url, timeout=10)
                if response.status_code == 200:
                    img = Image.open(BytesIO(response.content))
                    img.thumbnail((180, 120), Image.Resampling.LANCZOS)
                    
                    final_img = Image.new('RGBA', (180, 120), (245, 245, 245, 255))
                    x = (180 - img.width) // 2
                    y = (120 - img.height) // 2
                    final_img.paste(img, (x, y))
                    
                    photo = ImageTk.PhotoImage(final_img)
                    self.image_cache[car_id] = photo
                    return photo
            return None
        except Exception as e:
            print(f"Lỗi tải ảnh: {e}")
            return None
    
    # ==================== DASHBOARD ====================
    def show_dashboard(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        self.create_stat_cards()
        
        tk.Label(
            self.content_frame,
            text="🚗 DANH SÁCH XE CHO THUÊ",
            font=('Arial', 20, 'bold'),
            bg=COLORS['bg'],
            fg=COLORS['primary']
        ).pack(anchor='w', pady=(0, 15))
        
        canvas_frame = tk.Frame(self.content_frame, bg=COLORS['bg'])
        canvas_frame.pack(fill='both', expand=True)
        
        self.cars_canvas = tk.Canvas(canvas_frame, bg=COLORS['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(canvas_frame, orient='vertical', command=self.cars_canvas.yview)
        self.scrollable_frame = tk.Frame(self.cars_canvas, bg=COLORS['bg'])
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.cars_canvas.configure(scrollregion=self.cars_canvas.bbox("all"))
        )
        
        self.cars_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.cars_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.cars_canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.cards_grid = tk.Frame(self.scrollable_frame, bg=COLORS['bg'])
        self.cards_grid.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.load_dashboard_data()
        self.cars_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
    
    def create_stat_cards(self):
        stats_frame = tk.Frame(self.content_frame, bg=COLORS['bg'])
        stats_frame.pack(fill='x', pady=(0, 20))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM cars")
        total_cars = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM cars WHERE is_available=TRUE")
        available_cars = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM cars WHERE is_available=FALSE")
        rented_cars = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM customers")
        total_customers = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        stats = [
            ("🚙 TỔNG SỐ XE", total_cars, COLORS['secondary']),
            ("✅ XE CÓ SẴN", available_cars, COLORS['success']),
            ("❌ XE ĐÃ THUÊ", rented_cars, COLORS['danger']),
            ("👤 KHÁCH HÀNG", total_customers, COLORS['warning'])
        ]
        
        for i, (title, value, color) in enumerate(stats):
            card = tk.Frame(stats_frame, bg=COLORS['white'], relief='raised', bd=1)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
            stats_frame.grid_columnconfigure(i, weight=1)
            
            tk.Label(card, text=title, font=('Arial', 12), bg=COLORS['white'], fg='#7f8c8d').pack(pady=(15, 5))
            tk.Label(card, text=str(value), font=('Arial', 32, 'bold'), bg=COLORS['white'], fg=color).pack(pady=(0, 15))
    
    def load_dashboard_data(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM cars WHERE 1=1"
        params = []
        
        brand = self.brand_filter_var.get()
        if brand != "Tất cả":
            query += " AND brand = %s"
            params.append(brand)
        
        min_price = self.min_price_entry.get().strip()
        if min_price:
            query += " AND price_per_day >= %s"
            params.append(float(min_price))
        
        max_price = self.max_price_entry.get().strip()
        if max_price:
            query += " AND price_per_day <= %s"
            params.append(float(max_price))
        
        query += " ORDER BY brand, model"
        
        cursor.execute(query, params)
        cars = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for widget in self.cards_grid.winfo_children():
            widget.destroy()
        
        if not cars:
            tk.Label(
                self.cards_grid,
                text="🔍 Không tìm thấy xe nào phù hợp!",
                font=('Arial', 14),
                bg=COLORS['bg'],
                fg='#7f8c8d'
            ).pack(pady=50)
            return
        
        row, col = 0, 0
        max_cols = 3
        
        for i in range(max_cols):
            self.cards_grid.grid_columnconfigure(i, weight=1, uniform="col")
        
        for car in cars:
            cell = tk.Frame(self.cards_grid, bg=COLORS['bg'])
            cell.grid(row=row, column=col, padx=12, pady=12, sticky='nsew')
            self.create_car_card(cell, car)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
    
    def create_car_card(self, parent, car_data):
        card = tk.Frame(parent, bg='white', relief='raised', bd=1, width=340, height=450)
        card.pack_propagate(False)
        card.pack(fill='both', expand=True)
        
        # Hover effect
        def on_enter(e):
            card.config(bg=COLORS['card_hover'])
            for child in card.winfo_children():
                try:
                    child.config(bg=COLORS['card_hover'])
                except:
                    pass
        
        def on_leave(e):
            card.config(bg='white')
            for child in card.winfo_children():
                try:
                    child.config(bg='white')
                except:
                    pass
        
        card.bind('<Enter>', on_enter)
        card.bind('<Leave>', on_leave)
        
        # === KHUNG HÌNH ẢNH ===
        img_container = tk.Frame(card, bg='white')
        img_container.pack(fill='x', padx=15, pady=(15, 5))
        
        img_frame = tk.Frame(img_container, bg='#f5f5f5', relief='solid', bd=1, highlightbackground='#e0e0e0', height=150)
        img_frame.pack(fill='both', expand=True, padx=5, pady=5)
        img_frame.pack_propagate(False)
        
        car_image = self.load_car_image(
            car_data['car_id'], 
            car_data['brand'], 
            car_data['model'],
            car_data.get('image_url', None)
        )
        
        if car_image:
            img_label = tk.Label(img_frame, image=car_image, bg='#f5f5f5')
            img_label.image = car_image
        else:
            img_label = tk.Label(
                img_frame, 
                text="🚗", 
                font=('Segoe UI Emoji', 52), 
                bg='#f5f5f5', 
                fg='#3498db'
            )
        img_label.pack(expand=True, fill='both')
        
        # === THÔNG TIN XE ===
        tk.Label(
            card,
            text=f"{car_data['brand']} {car_data['model']}",
            font=('Arial', 15, 'bold'),
            bg='white',
            fg='#2c3e50'
        ).pack(anchor='w', padx=15, pady=(10, 2))
        
        tk.Label(
            card,
            text=f"📅 Năm {car_data['year']}",
            font=('Arial', 10),
            bg='white',
            fg='#7f8c8d'
        ).pack(anchor='w', padx=15)
        
        tk.Frame(card, bg='#ecf0f1', height=1).pack(fill='x', padx=15, pady=10)
        
        # Thông số
        specs_frame = tk.Frame(card, bg='white')
        specs_frame.pack(fill='x', padx=15, pady=5)
        
        tk.Label(specs_frame, text="👥", font=('Arial', 11), bg='white', fg='#555').pack(side='left')
        tk.Label(specs_frame, text="5 chỗ", font=('Arial', 10), bg='white', fg='#555').pack(side='left', padx=(3, 15))
        
        tk.Label(specs_frame, text="⛽", font=('Arial', 11), bg='white', fg='#555').pack(side='left')
        tk.Label(specs_frame, text="Xăng", font=('Arial', 10), bg='white', fg='#555').pack(side='left', padx=(3, 15))
        
        tk.Label(specs_frame, text="🔧", font=('Arial', 11), bg='white', fg='#555').pack(side='left')
        tk.Label(specs_frame, text="Số tự động", font=('Arial', 10), bg='white', fg='#555').pack(side='left', padx=(3, 0))
        
        tk.Frame(card, bg='#ecf0f1', height=1).pack(fill='x', padx=15, pady=10)
        
        # Giá
        price_frame = tk.Frame(card, bg='white')
        price_frame.pack(fill='x', padx=15, pady=5)
        
        tk.Label(price_frame, text="Giá thuê:", font=('Arial', 11), bg='white', fg='#7f8c8d').pack(side='left')
        tk.Label(price_frame, text=f"{car_data['price_per_day']:,.0f}", font=('Arial', 20, 'bold'), bg='white', fg='#e74c3c').pack(side='left', padx=(8, 3))
        tk.Label(price_frame, text="đ/ngày", font=('Arial', 11), bg='white', fg='#7f8c8d').pack(side='left')
        
        # Nút thuê
        rent_btn = tk.Button(
            card,
            text="📅 THUÊ NGAY",
            bg='#3498db',
            fg='white',
            font=('Arial', 11, 'bold'),
            cursor='hand2',
            relief='flat',
            command=lambda: self.open_rental_dialog(car_data)
        )
        rent_btn.pack(fill='x', padx=15, pady=(15, 15))
        rent_btn.bind('<Enter>', lambda e: rent_btn.config(bg='#2980b9'))
        rent_btn.bind('<Leave>', lambda e: rent_btn.config(bg='#3498db'))
        
        # Trạng thái
        status_color = '#2ecc71' if car_data['is_available'] else '#e74c3c'
        status_text = "● Có sẵn" if car_data['is_available'] else "● Đã thuê"
        
        tk.Label(card, text=status_text, font=('Arial', 9, 'bold'), bg='white', fg=status_color).place(relx=0.85, rely=0.12)
    
    # ==================== QUẢN LÝ XE ====================
    def show_cars_management(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(
            self.content_frame,
            text="🚗 QUẢN LÝ XE",
            font=('Arial', 24, 'bold'),
            bg=COLORS['bg'],
            fg=COLORS['primary']
        ).pack(anchor='w', pady=(0, 20))
        
        form_frame = tk.LabelFrame(self.content_frame, text="THÔNG TIN XE", font=('Arial', 12, 'bold'), bg='white', padx=15, pady=15)
        form_frame.pack(fill='x', pady=(0, 15))
        
        row1 = tk.Frame(form_frame, bg='white')
        row1.pack(fill='x', pady=5)
        
        tk.Label(row1, text="ID Xe:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.car_id_entry = tk.Entry(row1, font=('Arial', 10), width=15)
        self.car_id_entry.pack(side='left', padx=5)
        
        tk.Label(row1, text="Hãng Xe:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.car_brand_entry = tk.Entry(row1, font=('Arial', 10), width=20)
        self.car_brand_entry.pack(side='left', padx=5)
        
        tk.Label(row1, text="Model:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.car_model_entry = tk.Entry(row1, font=('Arial', 10), width=20)
        self.car_model_entry.pack(side='left', padx=5)
        
        row2 = tk.Frame(form_frame, bg='white')
        row2.pack(fill='x', pady=5)
        
        tk.Label(row2, text="Năm SX:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.car_year_entry = tk.Entry(row2, font=('Arial', 10), width=10)
        self.car_year_entry.pack(side='left', padx=5)
        
        tk.Label(row2, text="Giá/Ngày:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.car_price_entry = tk.Entry(row2, font=('Arial', 10), width=15)
        self.car_price_entry.pack(side='left', padx=5)
        
        row3 = tk.Frame(form_frame, bg='white')
        row3.pack(fill='x', pady=5)
        
        tk.Label(row3, text="URL Ảnh (tùy chọn):", font=('Arial', 10), bg='white', width=12, anchor='e').pack(side='left', padx=5)
        self.car_image_url_entry = tk.Entry(row3, font=('Arial', 10), width=45)
        self.car_image_url_entry.pack(side='left', padx=5)
        tk.Label(row3, text="(Để trống để tự động tìm)", font=('Arial', 8), bg='white', fg='gray').pack(side='left', padx=5)
        
        btn_frame = tk.Frame(form_frame, bg='white')
        btn_frame.pack(fill='x', pady=(10, 0))
        
        tk.Button(btn_frame, text="➕ THÊM XE", bg='#27ae60', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.add_car).pack(side='left', padx=5)
        tk.Button(btn_frame, text="✏️ CẬP NHẬT", bg='#f39c12', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.update_car).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🗑️ XÓA XE", bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.delete_car).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🔍 TÌM KIẾM", bg='#3498db', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.search_car).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🔄 LÀM MỚI", bg='#95a5a6', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.refresh_cars_table).pack(side='left', padx=5)
        
        tree_frame = tk.Frame(self.content_frame)
        tree_frame.pack(fill='both', expand=True)
        
        columns = ('ID', 'Hãng', 'Model', 'Năm', 'Giá/Ngày', 'Trạng Thái')
        self.cars_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=18)
        
        for col in columns:
            self.cars_tree.heading(col, text=col)
        
        self.cars_tree.column('ID', width=100)
        self.cars_tree.column('Hãng', width=120)
        self.cars_tree.column('Model', width=150)
        self.cars_tree.column('Năm', width=80)
        self.cars_tree.column('Giá/Ngày', width=120)
        self.cars_tree.column('Trạng Thái', width=100)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.cars_tree.yview)
        self.cars_tree.configure(yscrollcommand=scrollbar.set)
        self.cars_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.cars_tree.bind('<<TreeviewSelect>>', self.on_car_select)
        self.refresh_cars_table()
    
    def add_car(self):
        car_id = self.car_id_entry.get().strip()
        brand = self.car_brand_entry.get().strip()
        model = self.car_model_entry.get().strip()
        year = self.car_year_entry.get().strip()
        price = self.car_price_entry.get().strip().replace(',', '')
        image_url = self.car_image_url_entry.get().strip()
        
        if not all([car_id, brand, model, year, price]):
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin!")
            return
        
        try:
            year = int(year)
            price = float(price)
            if price <= 0:
                messagebox.showerror("Lỗi", "Giá thuê phải lớn hơn 0!")
                return
        except ValueError:
            messagebox.showerror("Lỗi", "Năm phải là số, giá phải là số!\n(Ví dụ: 2024 và 1000000)")
            return
        
        if not image_url:
            image_url = self.get_car_image_url(brand, model)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO cars (car_id, brand, model, year, price_per_day, is_available, image_url) VALUES (%s, %s, %s, %s, %s, TRUE, %s)",
                (car_id, brand, model, year, price, image_url)
            )
            conn.commit()
            messagebox.showinfo("Thành công", f"✅ Thêm xe thành công!\n\n🚗 {brand} {model}\n📅 Năm: {year}\n💰 Giá: {price:,.0f} đ/ngày")
            self.refresh_cars_table()
            self.load_dashboard_data()
            self.clear_car_entries()
        except mysql.connector.Error as err:
            if err.errno == 1062:
                messagebox.showerror("Lỗi", f"ID xe '{car_id}' đã tồn tại!")
            else:
                messagebox.showerror("Lỗi", f"Lỗi: {err}")
        finally:
            cursor.close()
            conn.close()
    
    def update_car(self):
        selected = self.cars_tree.selection()
        if not selected:
            messagebox.showerror("Lỗi", "Vui lòng chọn xe cần cập nhật!")
            return
        
        car_id = self.car_id_entry.get().strip()
        brand = self.car_brand_entry.get().strip()
        model = self.car_model_entry.get().strip()
        year = self.car_year_entry.get().strip()
        price = self.car_price_entry.get().strip().replace(',', '')
        image_url = self.car_image_url_entry.get().strip()
        
        if not all([brand, model, year, price]):
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin!")
            return
        
        try:
            year = int(year)
            price = float(price)
        except ValueError:
            messagebox.showerror("Lỗi", "Năm phải là số, giá phải là số!")
            return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE cars SET brand=%s, model=%s, year=%s, price_per_day=%s, image_url=%s WHERE car_id=%s",
                (brand, model, year, price, image_url if image_url else None, car_id)
            )
            conn.commit()
            
            if car_id in self.image_cache:
                del self.image_cache[car_id]
            
            messagebox.showinfo("Thành công", "Cập nhật xe thành công!")
            self.refresh_cars_table()
            self.load_dashboard_data()
            self.clear_car_entries()
        except mysql.connector.Error as err:
            messagebox.showerror("Lỗi", f"Lỗi: {err}")
        finally:
            cursor.close()
            conn.close()
    
    def delete_car(self):
        selected = self.cars_tree.selection()
        if not selected:
            messagebox.showerror("Lỗi", "Vui lòng chọn xe cần xóa!")
            return
        
        car_id = self.car_id_entry.get().strip()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM rentals WHERE car_id=%s", (car_id,))
        count = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        
        if count > 0:
            messagebox.showerror("Lỗi", f"Xe '{car_id}' đang có hợp đồng, không thể xóa!")
            return
        
        if messagebox.askyesno("Xác nhận", f"Xóa xe {car_id}?"):
            conn = get_db_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("DELETE FROM cars WHERE car_id=%s", (car_id,))
                conn.commit()
                
                if car_id in self.image_cache:
                    del self.image_cache[car_id]
                
                messagebox.showinfo("Thành công", "Xóa xe thành công!")
                self.refresh_cars_table()
                self.load_dashboard_data()
                self.clear_car_entries()
            except mysql.connector.Error as err:
                messagebox.showerror("Lỗi", f"Lỗi: {err}")
            finally:
                cursor.close()
                conn.close()
    
    def search_car(self):
        keyword = self.car_id_entry.get().strip() or self.car_brand_entry.get().strip()
        if not keyword:
            messagebox.showwarning("Cảnh báo", "Nhập từ khóa tìm kiếm!")
            return
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM cars WHERE car_id LIKE %s OR brand LIKE %s OR model LIKE %s",
            (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')
        )
        cars = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for row in self.cars_tree.get_children():
            self.cars_tree.delete(row)
        
        for car in cars:
            status = "Có sẵn" if car['is_available'] else "Đã thuê"
            self.cars_tree.insert('', 'end', values=(
                car['car_id'], car['brand'], car['model'],
                car['year'], f"{car['price_per_day']:,.0f}", status
            ))
    
    def refresh_cars_table(self):
        for row in self.cars_tree.get_children():
            self.cars_tree.delete(row)
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM cars ORDER BY car_id")
        cars = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for car in cars:
            status = "Có sẵn" if car['is_available'] else "Đã thuê"
            self.cars_tree.insert('', 'end', values=(
                car['car_id'], car['brand'], car['model'],
                car['year'], f"{car['price_per_day']:,.0f}", status
            ))
    
    def on_car_select(self, event):
        selected = self.cars_tree.selection()
        if selected:
            values = self.cars_tree.item(selected[0])['values']
            self.car_id_entry.delete(0, tk.END)
            self.car_id_entry.insert(0, values[0])
            self.car_brand_entry.delete(0, tk.END)
            self.car_brand_entry.insert(0, values[1])
            self.car_model_entry.delete(0, tk.END)
            self.car_model_entry.insert(0, values[2])
            self.car_year_entry.delete(0, tk.END)
            self.car_year_entry.insert(0, values[3])
            price = values[4].replace(',', '')
            self.car_price_entry.delete(0, tk.END)
            self.car_price_entry.insert(0, price)
            
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT image_url FROM cars WHERE car_id=%s", (values[0],))
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            self.car_image_url_entry.delete(0, tk.END)
            if result and result[0]:
                self.car_image_url_entry.insert(0, result[0])
    
    def clear_car_entries(self):
        self.car_id_entry.delete(0, tk.END)
        self.car_brand_entry.delete(0, tk.END)
        self.car_model_entry.delete(0, tk.END)
        self.car_year_entry.delete(0, tk.END)
        self.car_price_entry.delete(0, tk.END)
        self.car_image_url_entry.delete(0, tk.END)
    
    # ==================== QUẢN LÝ KHÁCH HÀNG ====================
    def show_customers_management(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(
            self.content_frame,
            text="👤 QUẢN LÝ KHÁCH HÀNG",
            font=('Arial', 24, 'bold'),
            bg=COLORS['bg'],
            fg=COLORS['primary']
        ).pack(anchor='w', pady=(0, 20))
        
        form_frame = tk.LabelFrame(self.content_frame, text="THÔNG TIN KHÁCH HÀNG", font=('Arial', 12, 'bold'), bg='white', padx=15, pady=15)
        form_frame.pack(fill='x', pady=(0, 15))
        
        row1 = tk.Frame(form_frame, bg='white')
        row1.pack(fill='x', pady=5)
        
        tk.Label(row1, text="ID KH:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.cust_id_entry = tk.Entry(row1, font=('Arial', 10), width=15)
        self.cust_id_entry.pack(side='left', padx=5)
        
        tk.Label(row1, text="Tên KH:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.cust_name_entry = tk.Entry(row1, font=('Arial', 10), width=25)
        self.cust_name_entry.pack(side='left', padx=5)
        
        row2 = tk.Frame(form_frame, bg='white')
        row2.pack(fill='x', pady=5)
        
        tk.Label(row2, text="SĐT:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.cust_phone_entry = tk.Entry(row2, font=('Arial', 10), width=15)
        self.cust_phone_entry.pack(side='left', padx=5)
        
        tk.Label(row2, text="Email:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.cust_email_entry = tk.Entry(row2, font=('Arial', 10), width=30)
        self.cust_email_entry.pack(side='left', padx=5)
        
        btn_frame = tk.Frame(form_frame, bg='white')
        btn_frame.pack(fill='x', pady=(10, 0))
        
        tk.Button(btn_frame, text="➕ THÊM KH", bg='#27ae60', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.add_customer).pack(side='left', padx=5)
        tk.Button(btn_frame, text="✏️ CẬP NHẬT", bg='#f39c12', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.update_customer).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🗑️ XÓA KH", bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.delete_customer).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🔍 TÌM KIẾM", bg='#3498db', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.search_customer).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🔄 LÀM MỚI", bg='#95a5a6', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.refresh_customers_table).pack(side='left', padx=5)
        
        tree_frame = tk.Frame(self.content_frame)
        tree_frame.pack(fill='both', expand=True)
        
        columns = ('ID', 'Tên', 'SĐT', 'Email')
        self.customers_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=18)
        
        for col in columns:
            self.customers_tree.heading(col, text=col)
        
        self.customers_tree.column('ID', width=100)
        self.customers_tree.column('Tên', width=200)
        self.customers_tree.column('SĐT', width=120)
        self.customers_tree.column('Email', width=250)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.customers_tree.yview)
        self.customers_tree.configure(yscrollcommand=scrollbar.set)
        self.customers_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.customers_tree.bind('<<TreeviewSelect>>', self.on_customer_select)
        self.refresh_customers_table()
    
    def add_customer(self):
        cust_id = self.cust_id_entry.get().strip()
        name = self.cust_name_entry.get().strip()
        phone = self.cust_phone_entry.get().strip()
        email = self.cust_email_entry.get().strip()
        
        if not all([cust_id, name, phone, email]):
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin!")
            return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO customers VALUES (%s, %s, %s, %s)", (cust_id, name, phone, email))
            conn.commit()
            messagebox.showinfo("Thành công", "Thêm khách hàng thành công!")
            self.refresh_customers_table()
            self.load_dashboard_data()
            self.clear_customer_entries()
        except mysql.connector.Error as err:
            if err.errno == 1062:
                messagebox.showerror("Lỗi", f"ID '{cust_id}' đã tồn tại!")
            else:
                messagebox.showerror("Lỗi", f"Lỗi: {err}")
        finally:
            cursor.close()
            conn.close()
    
    def update_customer(self):
        selected = self.customers_tree.selection()
        if not selected:
            messagebox.showerror("Lỗi", "Vui lòng chọn khách hàng cần cập nhật!")
            return
        
        cust_id = self.cust_id_entry.get().strip()
        name = self.cust_name_entry.get().strip()
        phone = self.cust_phone_entry.get().strip()
        email = self.cust_email_entry.get().strip()
        
        if not all([name, phone, email]):
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin!")
            return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE customers SET name=%s, phone=%s, email=%s WHERE customer_id=%s",
                (name, phone, email, cust_id)
            )
            conn.commit()
            messagebox.showinfo("Thành công", "Cập nhật khách hàng thành công!")
            self.refresh_customers_table()
            self.clear_customer_entries()
        except mysql.connector.Error as err:
            messagebox.showerror("Lỗi", f"Lỗi: {err}")
        finally:
            cursor.close()
            conn.close()
    
    def delete_customer(self):
        selected = self.customers_tree.selection()
        if not selected:
            messagebox.showerror("Lỗi", "Vui lòng chọn khách hàng cần xóa!")
            return
        
        cust_id = self.cust_id_entry.get().strip()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM rentals WHERE customer_id=%s", (cust_id,))
        count = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        
        if count > 0:
            messagebox.showerror("Lỗi", f"Khách hàng '{cust_id}' đang có hợp đồng, không thể xóa!")
            return
        
        if messagebox.askyesno("Xác nhận", f"Xóa khách hàng {cust_id}?"):
            conn = get_db_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("DELETE FROM customers WHERE customer_id=%s", (cust_id,))
                conn.commit()
                messagebox.showinfo("Thành công", "Xóa khách hàng thành công!")
                self.refresh_customers_table()
                self.load_dashboard_data()
                self.clear_customer_entries()
            except mysql.connector.Error as err:
                messagebox.showerror("Lỗi", f"Lỗi: {err}")
            finally:
                cursor.close()
                conn.close()
    
    def search_customer(self):
        keyword = self.cust_id_entry.get().strip() or self.cust_name_entry.get().strip()
        if not keyword:
            messagebox.showwarning("Cảnh báo", "Nhập từ khóa tìm kiếm!")
            return
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM customers WHERE customer_id LIKE %s OR name LIKE %s OR phone LIKE %s",
            (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')
        )
        customers = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for row in self.customers_tree.get_children():
            self.customers_tree.delete(row)
        
        for cust in customers:
            self.customers_tree.insert('', 'end', values=(
                cust['customer_id'], cust['name'], cust['phone'], cust['email']
            ))
    
    def refresh_customers_table(self):
        for row in self.customers_tree.get_children():
            self.customers_tree.delete(row)
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers ORDER BY customer_id")
        customers = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for cust in customers:
            self.customers_tree.insert('', 'end', values=(
                cust['customer_id'], cust['name'], cust['phone'], cust['email']
            ))
    
    def on_customer_select(self, event):
        selected = self.customers_tree.selection()
        if selected:
            values = self.customers_tree.item(selected[0])['values']
            self.cust_id_entry.delete(0, tk.END)
            self.cust_id_entry.insert(0, values[0])
            self.cust_name_entry.delete(0, tk.END)
            self.cust_name_entry.insert(0, values[1])
            self.cust_phone_entry.delete(0, tk.END)
            self.cust_phone_entry.insert(0, values[2])
            self.cust_email_entry.delete(0, tk.END)
            self.cust_email_entry.insert(0, values[3])
    
    def clear_customer_entries(self):
        self.cust_id_entry.delete(0, tk.END)
        self.cust_name_entry.delete(0, tk.END)
        self.cust_phone_entry.delete(0, tk.END)
        self.cust_email_entry.delete(0, tk.END)
    
    # ==================== QUẢN LÝ HỢP ĐỒNG ====================
    def show_rentals_management(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(
            self.content_frame,
            text="📄 QUẢN LÝ HỢP ĐỒNG THUÊ XE",
            font=('Arial', 24, 'bold'),
            bg=COLORS['bg'],
            fg=COLORS['primary']
        ).pack(anchor='w', pady=(0, 20))
        
        search_frame = tk.Frame(self.content_frame, bg='white', relief='solid', bd=1)
        search_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(search_frame, text="Tìm kiếm:", font=('Arial', 10), bg='white').pack(side='left', padx=10, pady=10)
        self.rental_search_entry = tk.Entry(search_frame, font=('Arial', 10), width=30)
        self.rental_search_entry.pack(side='left', padx=5, pady=10)
        tk.Button(search_frame, text="🔍 TÌM", bg='#3498db', fg='white', font=('Arial', 9, 'bold'), command=self.search_rental).pack(side='left', padx=5, pady=10)
        tk.Button(search_frame, text="🔄 TẤT CẢ", bg='#95a5a6', fg='white', font=('Arial', 9, 'bold'), command=self.refresh_rentals_table).pack(side='left', padx=5, pady=10)
        
        tree_frame = tk.Frame(self.content_frame)
        tree_frame.pack(fill='both', expand=True)
        
        columns = ('ID HĐ', 'ID Xe', 'ID KH', 'Ngày Thuê', 'Ngày Trả', 'Tổng Tiền')
        self.rentals_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=18)
        
        self.rentals_tree.heading('ID HĐ', text='Mã Hợp Đồng')
        self.rentals_tree.heading('ID Xe', text='Mã Xe')
        self.rentals_tree.heading('ID KH', text='Mã Khách Hàng')
        self.rentals_tree.heading('Ngày Thuê', text='Ngày Thuê')
        self.rentals_tree.heading('Ngày Trả', text='Ngày Trả')
        self.rentals_tree.heading('Tổng Tiền', text='Tổng Tiền (VNĐ)')
        
        self.rentals_tree.column('ID HĐ', width=150)
        self.rentals_tree.column('ID Xe', width=100)
        self.rentals_tree.column('ID KH', width=120)
        self.rentals_tree.column('Ngày Thuê', width=120)
        self.rentals_tree.column('Ngày Trả', width=120)
        self.rentals_tree.column('Tổng Tiền', width=150)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.rentals_tree.yview)
        self.rentals_tree.configure(yscrollcommand=scrollbar.set)
        self.rentals_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.refresh_rentals_table()
    
    def refresh_rentals_table(self):
        for row in self.rentals_tree.get_children():
            self.rentals_tree.delete(row)
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM rentals ORDER BY rent_date DESC")
        rentals = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for rental in rentals:
            self.rentals_tree.insert('', 'end', values=(
                rental['rental_id'], rental['car_id'], rental['customer_id'],
                rental['rent_date'], rental['return_date'], f"{rental['total_cost']:,.0f}"
            ))
    
    def search_rental(self):
        keyword = self.rental_search_entry.get().strip()
        if not keyword:
            self.refresh_rentals_table()
            return
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM rentals WHERE rental_id LIKE %s OR car_id LIKE %s OR customer_id LIKE %s",
            (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')
        )
        rentals = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for row in self.rentals_tree.get_children():
            self.rentals_tree.delete(row)
        
        for rental in rentals:
            self.rentals_tree.insert('', 'end', values=(
                rental['rental_id'], rental['car_id'], rental['customer_id'],
                rental['rent_date'], rental['return_date'], f"{rental['total_cost']:,.0f}"
            ))
    
    # ==================== THỐNG KÊ ====================
    def show_statistics(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(
            self.content_frame,
            text="📊 THỐNG KÊ",
            font=('Arial', 24, 'bold'),
            bg=COLORS['bg'],
            fg=COLORS['primary']
        ).pack(anchor='w', pady=(0, 20))
        
        stats_display = tk.Frame(self.content_frame, bg='white', relief='solid', bd=1)
        stats_display.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(stats_display, text="📈 THỐNG KÊ TỔNG QUAN", font=('Arial', 16, 'bold'), bg='white', fg='#2c3e50').pack(pady=(20, 15))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT SUM(total_cost) FROM rentals")
        total_revenue = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM rentals")
        total_contracts = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        stats_frame = tk.Frame(stats_display, bg='white')
        stats_frame.pack(pady=10)
        
        tk.Label(stats_frame, text=f"💰 Tổng doanh thu: {total_revenue:,.0f} VNĐ", font=('Arial', 14), bg='white', fg='#e74c3c').pack(pady=5)
        tk.Label(stats_frame, text=f"📄 Tổng số hợp đồng: {total_contracts}", font=('Arial', 14), bg='white', fg='#3498db').pack(pady=5)
        
        # Top xe
        tk.Label(stats_display, text="🏆 TOP XE ĐƯỢC THUÊ NHIỀU NHẤT", font=('Arial', 16, 'bold'), bg='white', fg='#2c3e50').pack(pady=(30, 15))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.brand, c.model, COUNT(r.rental_id) as count 
            FROM rentals r 
            JOIN cars c ON r.car_id = c.car_id 
            GROUP BY r.car_id 
            ORDER BY count DESC 
            LIMIT 5
        """)
        top_cars = cursor.fetchall()
        cursor.close()
        conn.close()
        
        top_frame = tk.Frame(stats_display, bg='white')
        top_frame.pack(pady=10)
        
        if top_cars:
            for i, car in enumerate(top_cars, 1):
                tk.Label(top_frame, text=f"{i}. {car[0]} {car[1]} - {car[2]} lượt thuê", font=('Arial', 12), bg='white').pack(pady=3)
        else:
            tk.Label(top_frame, text="Chưa có dữ liệu", font=('Arial', 12), bg='white', fg='#7f8c8d').pack()
        
        # Top khách hàng
        tk.Label(stats_display, text="👑 TOP KHÁCH HÀNG THÂN THIẾT", font=('Arial', 16, 'bold'), bg='white', fg='#2c3e50').pack(pady=(30, 15))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.name, COUNT(r.rental_id) as count, SUM(r.total_cost) as total
            FROM rentals r 
            JOIN customers c ON r.customer_id = c.customer_id 
            GROUP BY r.customer_id 
            ORDER BY count DESC 
            LIMIT 5
        """)
        top_customers = cursor.fetchall()
        cursor.close()
        conn.close()
        
        cust_frame = tk.Frame(stats_display, bg='white')
        cust_frame.pack(pady=10)
        
        if top_customers:
            for i, cust in enumerate(top_customers, 1):
                tk.Label(cust_frame, text=f"{i}. {cust[0]} - {cust[1]} hợp đồng - {cust[2]:,.0f} VNĐ", font=('Arial', 12), bg='white').pack(pady=3)
        else:
            tk.Label(cust_frame, text="Chưa có dữ liệu", font=('Arial', 12), bg='white', fg='#7f8c8d').pack()
    
    # ==================== THUÊ XE ====================
    def open_rental_dialog(self, car_data):
        if not car_data['is_available']:
            messagebox.showerror("Thông báo", f"Xe {car_data['brand']} {car_data['model']} đã được thuê!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Thuê xe")
        dialog.geometry("550x600")
        dialog.configure(bg='white')
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (550 // 2)
        y = (dialog.winfo_screenheight() // 2) - (600 // 2)
        dialog.geometry(f'+{x}+{y}')
        
        tk.Label(dialog, text="📝 THÔNG TIN THUÊ XE", font=('Arial', 18, 'bold'), bg='white', fg='#2c3e50').pack(pady=(25, 15))
        
        info_frame = tk.Frame(dialog, bg='#f0f0f0', relief='solid', bd=1)
        info_frame.pack(fill='x', padx=25, pady=10)
        
        tk.Label(info_frame, text=f"🚗 {car_data['brand']} {car_data['model']} ({car_data['year']})", font=('Arial', 13, 'bold'), bg='#f0f0f0', fg='#2c3e50').pack(pady=(12, 5))
        tk.Label(info_frame, text=f"💰 Giá thuê: {car_data['price_per_day']:,.0f} đ/ngày", font=('Arial', 12), bg='#f0f0f0', fg='#e74c3c').pack(pady=(0, 12))
        
        form_frame = tk.Frame(dialog, bg='white')
        form_frame.pack(fill='x', padx=25, pady=15)
        
        tk.Label(form_frame, text="ID Khách hàng:", bg='white', font=('Arial', 11, 'bold')).pack(anchor='w', pady=(0, 5))
        self.rental_cust_id_entry = tk.Entry(form_frame, font=('Arial', 12), width=35)
        self.rental_cust_id_entry.pack(fill='x', pady=(0, 12))
        
        tk.Label(form_frame, text="Ngày thuê (YYYY-MM-DD):", bg='white', font=('Arial', 11, 'bold')).pack(anchor='w', pady=(10, 5))
        self.rent_date_entry = tk.Entry(form_frame, font=('Arial', 12), width=35)
        self.rent_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.rent_date_entry.pack(fill='x', pady=(0, 12))
        
        tk.Label(form_frame, text="Ngày trả (YYYY-MM-DD):", bg='white', font=('Arial', 11, 'bold')).pack(anchor='w', pady=(10, 5))
        self.return_date_entry = tk.Entry(form_frame, font=('Arial', 12), width=35)
        self.return_date_entry.pack(fill='x', pady=(0, 15))
        
        self.rental_total_label = tk.Label(form_frame, text="💰 Tổng tiền: 0 đ", bg='white', font=('Arial', 14, 'bold'), fg='#e74c3c')
        self.rental_total_label.pack(pady=(5, 10))
        
        def calculate_total(*args):
            try:
                if self.rent_date_entry.get() and self.return_date_entry.get():
                    d1 = datetime.strptime(self.rent_date_entry.get(), "%Y-%m-%d")
                    d2 = datetime.strptime(self.return_date_entry.get(), "%Y-%m-%d")
                    days = max(0, (d2 - d1).days)
                    total = days * car_data['price_per_day']
                    if days > 0:
                        self.rental_total_label.config(text=f"💰 Tổng tiền: {total:,.0f} đ ({days} ngày)")
                    else:
                        self.rental_total_label.config(text="💰 Tổng tiền: 0 đ")
            except:
                self.rental_total_label.config(text="💰 Tổng tiền: 0 đ")
        
        self.rent_date_entry.bind('<KeyRelease>', calculate_total)
        self.return_date_entry.bind('<KeyRelease>', calculate_total)
        
        btn_frame = tk.Frame(dialog, bg='white')
        btn_frame.pack(pady=20)
        
        def process_rental():
            cust_id = self.rental_cust_id_entry.get().strip()
            rent_date = self.rent_date_entry.get().strip()
            return_date = self.return_date_entry.get().strip()
            
            if not all([cust_id, rent_date, return_date]):
                messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin!")
                return
            
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM customers WHERE customer_id=%s", (cust_id,))
            if cursor.fetchone()[0] == 0:
                messagebox.showerror("Lỗi", f"Khách hàng '{cust_id}' không tồn tại!")
                cursor.close()
                conn.close()
                return
            
            try:
                d1 = datetime.strptime(rent_date, "%Y-%m-%d")
                d2 = datetime.strptime(return_date, "%Y-%m-%d")
                days = (d2 - d1).days
                if days <= 0:
                    messagebox.showerror("Lỗi", "Ngày trả phải sau ngày thuê!")
                    cursor.close()
                    conn.close()
                    return
                total = days * car_data['price_per_day']
            except:
                messagebox.showerror("Lỗi", "Định dạng ngày không hợp lệ!")
                cursor.close()
                conn.close()
                return
            
            rental_id = f"HD{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            try:
                cursor.execute(
                    "INSERT INTO rentals VALUES (%s, %s, %s, %s, %s, %s)",
                    (rental_id, car_data['car_id'], cust_id, rent_date, return_date, total)
                )
                cursor.execute("UPDATE cars SET is_available=FALSE WHERE car_id=%s", (car_data['car_id'],))
                conn.commit()
                messagebox.showinfo("Thành công", f"✅ THUÊ XE THÀNH CÔNG!\n\n📄 Mã hợp đồng: {rental_id}\n🚗 Xe: {car_data['brand']} {car_data['model']}\n👤 Khách hàng: {cust_id}\n📅 Số ngày thuê: {days} ngày\n💰 Tổng tiền: {total:,.0f} đ")
                dialog.destroy()
                self.load_dashboard_data()
                self.refresh_cars_table()
                self.refresh_rentals_table()
            except mysql.connector.Error as err:
                messagebox.showerror("Lỗi", f"Không thể tạo hợp đồng: {err}")
            finally:
                cursor.close()
                conn.close()
        
        tk.Button(btn_frame, text="✅ XÁC NHẬN THUÊ XE", bg='#27ae60', fg='white', font=('Arial', 12, 'bold'), padx=25, pady=8, cursor='hand2', command=process_rental).pack(side='left', padx=10)
        tk.Button(btn_frame, text="❌ HỦY", bg='#95a5a6', fg='white', font=('Arial', 12, 'bold'), padx=25, pady=8, cursor='hand2', command=dialog.destroy).pack(side='left', padx=10)
    
    def _on_mousewheel(self, event):
        self.cars_canvas.yview_scroll(int(-1*(event.delta/120)), "units")

# === CHẠY CHƯƠNG TRÌNH ===
if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = CarRentalApp(root)
        root.mainloop()
    except Exception as e:
        print(f"LOI: {e}")
        import traceback
        traceback.print_exc()
        input("Nhan Enter de thoat...")