import tkinter as tk
from tkinter import ttk
from database import get_db_connection, get_statistics
from utils.helpers import load_car_image_async, format_currency
from config import COLORS, CARD_WIDTH, CARD_HEIGHT


class DashboardView:
    def __init__(self, parent, on_rent_callback):
        self.parent = parent
        self.on_rent_callback = on_rent_callback
        self.cars_canvas = None
        self.scrollable_frame = None
        self.cards_grid = None
        self.current_filters = None
        self.all_cars = []
        self.current_page = 0
        self.PAGE_SIZE = 12
        self.is_loading = False
        
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        # Stats cards
        self.create_stat_cards()
        
        # Title
        tk.Label(
            self.parent,
            text="🚗 DANH SÁCH XE CHO THUÊ",
            font=('Arial', 20, 'bold'),
            bg=COLORS['bg'],
            fg=COLORS['primary']
        ).pack(anchor='w', pady=(15, 15))
        
        # Canvas cho danh sách xe
        canvas_frame = tk.Frame(self.parent, bg=COLORS['bg'])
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
        
        self.cars_canvas.bind_all("<MouseWheel>", self._on_mousewheel_with_load)
    
    def create_stat_cards(self):
        stats_frame = tk.Frame(self.parent, bg=COLORS['bg'])
        stats_frame.pack(fill='x', pady=(0, 15))
        
        total_cars, available_cars, rented_cars, total_customers = get_statistics()
        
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
            
            tk.Label(card, text=title, font=('Arial', 11), bg=COLORS['white'], fg='#7f8c8d').pack(pady=(12, 5))
            tk.Label(card, text=str(value), font=('Arial', 28, 'bold'), bg=COLORS['white'], fg=color).pack(pady=(0, 12))
    
    def load_data(self, filters=None):
        """Load dữ liệu từ database"""
        self.current_filters = filters
        self.current_page = 0
        self.is_loading = False
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM cars WHERE 1=1"
        params = []
        
        if filters:
            brand = filters.get('brand', 'Tất cả')
            if brand != "Tất cả":
                query += " AND brand = %s"
                params.append(brand)
            
            min_price = filters.get('min_price', '')
            if min_price:
                query += " AND price_per_day >= %s"
                params.append(float(min_price))
            
            max_price = filters.get('max_price', '')
            if max_price:
                query += " AND price_per_day <= %s"
                params.append(float(max_price))
        
        query += " ORDER BY brand, model"
        
        cursor.execute(query, params)
        self.all_cars = cursor.fetchall()
        cursor.close()
        conn.close()
        
        self.display_cars()
    
    def display_cars(self):
        """Hiển thị danh sách xe theo phân trang"""
        if self.is_loading:
            return
        
        start = self.current_page * self.PAGE_SIZE
        end = start + self.PAGE_SIZE
        cars_to_show = self.all_cars[start:end]
        
        if not cars_to_show and self.current_page == 0:
            for widget in self.cards_grid.winfo_children():
                widget.destroy()
            tk.Label(
                self.cards_grid,
                text="🔍 Không tìm thấy xe nào phù hợp!",
                font=('Arial', 14),
                bg=COLORS['bg'],
                fg='#7f8c8d'
            ).pack(pady=50)
            return
        
        if self.current_page == 0:
            for widget in self.cards_grid.winfo_children():
                widget.destroy()
            
            for i in range(4):
                self.cards_grid.grid_columnconfigure(i, weight=1, uniform="col")
        
        row = self.current_page * (self.PAGE_SIZE // 4)
        col = 0
        
        for car in cars_to_show:
            cell = tk.Frame(self.cards_grid, bg=COLORS['bg'])
            cell.grid(row=row, column=col, padx=8, pady=8, sticky='nsew')
            self.create_car_card(cell, car)
            
            col += 1
            if col >= 4:
                col = 0
                row += 1
    
    def create_car_card(self, parent, car_data):
        """Tạo thẻ xe"""
        card = tk.Frame(parent, bg='white', relief='raised', bd=1, width=CARD_WIDTH, height=CARD_HEIGHT)
        card.pack_propagate(False)
        card.pack(fill='both', expand=True)
        
        rent_btn = None
        
        def on_enter(e):
            card.config(bg=COLORS['card_hover'])
            for child in card.winfo_children():
                if child != rent_btn:
                    try:
                        child.config(bg=COLORS['card_hover'])
                    except:
                        pass
        
        def on_leave(e):
            card.config(bg='white')
            for child in card.winfo_children():
                if child != rent_btn:
                    try:
                        child.config(bg='white')
                    except:
                        pass
        
        card.bind('<Enter>', on_enter)
        card.bind('<Leave>', on_leave)
        
        # Khung ảnh
        img_frame = tk.Frame(card, bg='#f5f5f5', height=120, width=260)
        img_frame.pack(fill='x', padx=10, pady=(10, 5))
        img_frame.pack_propagate(False)
        
        img_label = tk.Label(img_frame, text="⏳", font=('Segoe UI Emoji', 30), bg='#f5f5f5', fg='#999')
        img_label.pack(expand=True, fill='both')
        
        def update_image(photo):
            if photo:
                img_label.config(image=photo, text='')
                img_label.image = photo
            else:
                img_label.config(text="🚗", font=('Segoe UI Emoji', 40), fg='#3498db')
        
        load_car_image_async(
            car_data['car_id'],
            car_data['brand'],
            car_data['model'],
            car_data.get('image_url', None),
            update_image
        )
        
        # Tên xe
        tk.Label(
            card,
            text=f"{car_data['brand']} {car_data['model']}",
            font=('Arial', 13, 'bold'),
            bg='white',
            fg='#2c3e50'
        ).pack(anchor='w', padx=10, pady=(8, 2))
        
        # Năm sản xuất
        tk.Label(
            card,
            text=f"📅 {car_data['year']}",
            font=('Arial', 9),
            bg='white',
            fg='#7f8c8d'
        ).pack(anchor='w', padx=10)
        
        # Biển số xe
        if car_data.get('license_plate') and car_data['license_plate']:
            tk.Label(
                card,
                text=f"🔢 {car_data['license_plate']}",
                font=('Arial', 9),
                bg='white',
                fg='#555'
            ).pack(anchor='w', padx=10)
        
        # Thông số
        specs_frame = tk.Frame(card, bg='white')
        specs_frame.pack(fill='x', padx=10, pady=(8, 5))
        
        seats = car_data.get('seats', 5)
        tk.Label(specs_frame, text=f"👥 {seats} chỗ", font=('Arial', 9), bg='white', fg='#555').pack(side='left', padx=(0, 10))
        tk.Label(specs_frame, text="⛽ Xăng", font=('Arial', 9), bg='white', fg='#555').pack(side='left')
        
        tk.Frame(card, bg='#ecf0f1', height=1).pack(fill='x', padx=10, pady=8)
        
        # Giá thuê
        price_frame = tk.Frame(card, bg='white')
        price_frame.pack(fill='x', padx=10, pady=(5, 5))
        
        tk.Label(
            price_frame, 
            text=format_currency(car_data['price_per_day']), 
            font=('Arial', 16, 'bold'), 
            bg='white', 
            fg='#e74c3c'
        ).pack(side='left')
        
        tk.Label(
            price_frame, 
            text="đ/ngày", 
            font=('Arial', 9), 
            bg='white', 
            fg='#7f8c8d'
        ).pack(side='left', padx=(3, 0))
        
        # Nút THUÊ NGAY
        rent_btn = tk.Button(
            card,
            text="📅 THUÊ NGAY",
            bg='#e74c3c',
            fg='white',
            activebackground='#c0392b',
            activeforeground='white',
            font=('Arial', 10, 'bold'),
            cursor='hand2',
            relief='raised',
            bd=2,
            padx=5,
            pady=8,
            command=lambda: self.on_rent_callback(car_data)
        )
        
        if not car_data['is_available']:
            rent_btn.config(text="❌ ĐÃ THUÊ", bg='#95a5a6', state='disabled')
        
        rent_btn.pack(fill='x', padx=10, pady=(10, 10))
        
        rent_btn.bind('<Enter>', lambda e: rent_btn.config(bg='#c0392b'))
        rent_btn.bind('<Leave>', lambda e: rent_btn.config(bg='#e74c3c'))
        
        # Trạng thái xe
        status_color = '#2ecc71' if car_data['is_available'] else '#e74c3c'
        status_text = "● Có sẵn" if car_data['is_available'] else "● Đã thuê"
        
        status_label = tk.Label(
            card, 
            text=status_text, 
            font=('Arial', 9, 'bold'), 
            bg='white', 
            fg=status_color
        )
        status_label.place(relx=0.85, rely=0.08)
    
    def _on_mousewheel_with_load(self, event):
        """Cuộn chuột - tải thêm xe khi gần cuối"""
        if self.cars_canvas.yview()[1] > 0.8:
            if not self.is_loading:
                if (self.current_page + 1) * self.PAGE_SIZE < len(self.all_cars):
                    self.is_loading = True
                    self.current_page += 1
                    self.display_cars()
                    self.is_loading = False
        
        self.cars_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def refresh(self, filters=None):
        """Làm mới dữ liệu"""
        self.load_data(filters)