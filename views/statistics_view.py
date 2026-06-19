import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from tkcalendar import DateEntry
from database import get_db_connection
from utils.helpers import format_currency
from config import COLORS
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class StatisticsView:
    def __init__(self, parent):
        self.parent = parent
        self.setup_ui()
        self.load_statistics()
    
    def setup_ui(self):
        tk.Label(
            self.parent,
            text="📊 THỐNG KÊ",
            font=('Arial', 24, 'bold'),
            bg=COLORS['bg'],
            fg=COLORS['primary']
        ).pack(anchor='w', pady=(0, 20))
        
        # --- BỘ LỌC THỜI GIAN ---
        filter_frame = tk.LabelFrame(self.parent, text="📅 LỌC THEO THỜI GIAN", 
                                     font=('Arial', 11, 'bold'), bg='white', padx=15, pady=10)
        filter_frame.pack(fill='x', pady=(0, 15))
        
        self.time_filter_var = tk.StringVar(value="today")
        
        filter_row = tk.Frame(filter_frame, bg='white')
        filter_row.pack()
        
        tk.Radiobutton(filter_row, text="📆 Hôm nay", variable=self.time_filter_var, 
                      value="today", bg='white', font=('Arial', 10),
                      command=self.load_statistics).pack(side='left', padx=10)
        tk.Radiobutton(filter_row, text="📅 Tuần này", variable=self.time_filter_var, 
                      value="week", bg='white', font=('Arial', 10),
                      command=self.load_statistics).pack(side='left', padx=10)
        tk.Radiobutton(filter_row, text="📊 Tháng này", variable=self.time_filter_var, 
                      value="month", bg='white', font=('Arial', 10),
                      command=self.load_statistics).pack(side='left', padx=10)
        tk.Radiobutton(filter_row, text="📅 Tùy chỉnh", variable=self.time_filter_var, 
                      value="custom", bg='white', font=('Arial', 10),
                      command=self.toggle_custom_date).pack(side='left', padx=10)
        
        # Frame cho ngày tùy chỉnh
        self.custom_frame = tk.Frame(filter_frame, bg='white')
        self.custom_frame.pack(pady=5)
        
        tk.Label(self.custom_frame, text="Từ:", font=('Arial', 10), bg='white').pack(side='left', padx=5)
        self.from_date = DateEntry(self.custom_frame, font=('Arial', 10), width=12,
                                   background='#3498db', foreground='white', borderwidth=2,
                                   date_pattern='yyyy-mm-dd')
        self.from_date.pack(side='left', padx=5)
        self.from_date.set_date(datetime.now() - timedelta(days=30))
        
        tk.Label(self.custom_frame, text="Đến:", font=('Arial', 10), bg='white').pack(side='left', padx=5)
        self.to_date = DateEntry(self.custom_frame, font=('Arial', 10), width=12,
                                 background='#3498db', foreground='white', borderwidth=2,
                                 date_pattern='yyyy-mm-dd')
        self.to_date.pack(side='left', padx=5)
        self.to_date.set_date(datetime.now())
        
        tk.Button(self.custom_frame, text="🔄 ÁP DỤNG", bg='#27ae60', fg='white',
                 font=('Arial', 9, 'bold'), command=self.load_statistics).pack(side='left', padx=10)
        
        self.custom_frame.pack_forget()  # Ẩn mặc định
        
        # --- THỐNG KÊ TỔNG QUAN ---
        self.create_overview_frame()
        
        # --- BIỂU ĐỒ ---
        self.create_charts_frame()
    
    def toggle_custom_date(self):
        if self.time_filter_var.get() == "custom":
            self.custom_frame.pack(pady=5)
        else:
            self.custom_frame.pack_forget()
        self.load_statistics()
    
    def create_overview_frame(self):
        overview_frame = tk.LabelFrame(self.parent, text="📊 THỐNG KÊ TỔNG QUAN", 
                                       font=('Arial', 11, 'bold'), bg='white', padx=15, pady=10)
        overview_frame.pack(fill='x', pady=(0, 15))
        
        # Frame chứa các thẻ thống kê
        stats_frame = tk.Frame(overview_frame, bg='white')
        stats_frame.pack()
        
        # Tổng doanh thu
        self.revenue_label = self.create_stat_card(stats_frame, "💰 Tổng doanh thu", "0 VNĐ", "#27ae60", 0)
        
        # Tổng hợp đồng
        self.contracts_label = self.create_stat_card(stats_frame, "📄 Tổng hợp đồng", "0", "#3498db", 1)
        
        # Xe đang thuê
        self.renting_label = self.create_stat_card(stats_frame, "🚗 Xe đang thuê", "0", "#e67e22", 2)
        
        # Khách hàng
        self.customers_label = self.create_stat_card(stats_frame, "👤 Khách hàng", "0", "#8e44ad", 3)
    
    def create_stat_card(self, parent, title, value, color, column):
        frame = tk.Frame(parent, bg='white', relief='solid', bd=1, padx=20, pady=10)
        frame.grid(row=0, column=column, padx=10, pady=5)
        
        tk.Label(frame, text=title, font=('Arial', 10), bg='white', fg='gray').pack()
        label = tk.Label(frame, text=value, font=('Arial', 16, 'bold'), bg='white', fg=color)
        label.pack()
        return label
    
    def create_charts_frame(self):
        chart_frame = tk.LabelFrame(self.parent, text="📈 BIỂU ĐỒ", 
                                    font=('Arial', 11, 'bold'), bg='white', padx=15, pady=10)
        chart_frame.pack(fill='x', pady=(0, 15))
        
        # Tạo figure với 2 biểu đồ
        self.fig = Figure(figsize=(10, 4), dpi=80)
        self.fig.subplots_adjust(wspace=0.3)
        
        # Biểu đồ doanh thu
        self.ax1 = self.fig.add_subplot(121)
        self.ax1.set_title('Doanh thu theo ngày', fontsize=10)
        self.ax1.set_xlabel('Ngày', fontsize=8)
        self.ax1.set_ylabel('Doanh thu (VNĐ)', fontsize=8)
        
        # Biểu đồ tròn phân loại xe
        self.ax2 = self.fig.add_subplot(122)
        self.ax2.set_title('Tỷ lệ xe được thuê theo hãng', fontsize=10)
        
        # Canvas hiển thị
        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True, pady=5)
    
    def get_date_range(self):
        """Lấy khoảng thời gian lọc"""
        filter_type = self.time_filter_var.get()
        
        if filter_type == "today":
            start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            end = datetime.now().replace(hour=23, minute=59, second=59, microsecond=999999)
        elif filter_type == "week":
            start = datetime.now() - timedelta(days=7)
            end = datetime.now()
        elif filter_type == "month":
            start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            end = datetime.now()
        else:  # custom
            start = self.from_date.get_date()
            end = self.to_date.get_date()
            start = datetime.combine(start, datetime.min.time())
            end = datetime.combine(end, datetime.max.time())
        
        return start, end
    
    def load_statistics(self):
        try:
            start, end = self.get_date_range()
            start_str = start.strftime("%Y-%m-%d %H:%M:%S")
            end_str = end.strftime("%Y-%m-%d %H:%M:%S")
            
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            # 1. Tổng doanh thu
            cursor.execute("""
                SELECT IFNULL(SUM(amount), 0) as total 
                FROM payments 
                WHERE payment_date BETWEEN %s AND %s
            """, (start_str, end_str))
            result = cursor.fetchone()
            total_revenue = float(result['total']) if result else 0
            self.revenue_label.config(text=f"{format_currency(total_revenue)} VNĐ")
            
            # 2. Tổng hợp đồng
            cursor.execute("""
                SELECT COUNT(*) as total 
                FROM rentals 
                WHERE contract_date BETWEEN %s AND %s
            """, (start_str, end_str))
            result = cursor.fetchone()
            total_contracts = result['total'] if result else 0
            self.contracts_label.config(text=f"{total_contracts}")
            
            # 3. Xe đang thuê
            cursor.execute("SELECT COUNT(*) as total FROM cars WHERE is_available = FALSE")
            result = cursor.fetchone()
            total_renting = result['total'] if result else 0
            self.renting_label.config(text=f"{total_renting}")
            
            # 4. Tổng khách hàng
            cursor.execute("SELECT COUNT(*) as total FROM customers")
            result = cursor.fetchone()
            total_customers = result['total'] if result else 0
            self.customers_label.config(text=f"{total_customers}")
            
            # 5. Biểu đồ doanh thu theo ngày
            cursor.execute("""
                SELECT DATE(payment_date) as day, IFNULL(SUM(amount), 0) as total
                FROM payments
                WHERE payment_date BETWEEN %s AND %s
                GROUP BY DATE(payment_date)
                ORDER BY day
            """, (start_str, end_str))
            daily_revenue = cursor.fetchall()
            
            self.ax1.clear()
            self.ax1.set_title('Doanh thu theo ngày', fontsize=10)
            self.ax1.set_xlabel('Ngày', fontsize=8)
            self.ax1.set_ylabel('Doanh thu (VNĐ)', fontsize=8)
            
            if daily_revenue:
                days = [d['day'].strftime('%d/%m') for d in daily_revenue]
                revenues = [float(d['total']) for d in daily_revenue]
                bars = self.ax1.bar(days, revenues, color='#3498db')
                # Thêm số liệu lên đầu cột
                for bar, revenue in zip(bars, revenues):
                    height = bar.get_height()
                    self.ax1.text(bar.get_x() + bar.get_width()/2., height,
                                 f'{revenue:,.0f}', ha='center', va='bottom', fontsize=7)
                self.ax1.tick_params(axis='x', rotation=45, labelsize=7)
            else:
                self.ax1.text(0.5, 0.5, 'Chưa có dữ liệu', ha='center', va='center', transform=self.ax1.transAxes)
            
            # 6. Biểu đồ tròn phân loại xe
            cursor.execute("""
                SELECT c.brand, COUNT(r.rental_id) as rent_count
                FROM cars c
                LEFT JOIN rentals r ON c.car_id = r.car_id
                WHERE r.contract_date BETWEEN %s AND %s
                GROUP BY c.brand
                HAVING rent_count > 0
            """, (start_str, end_str))
            car_stats = cursor.fetchall()
            
            self.ax2.clear()
            self.ax2.set_title('Tỷ lệ xe được thuê theo hãng', fontsize=10)
            
            if car_stats:
                labels = [c['brand'] for c in car_stats]
                sizes = [c['rent_count'] for c in car_stats]
                colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c', '#e67e22', '#2c3e50']
                patches, texts, autotexts = self.ax2.pie(
                    sizes, labels=labels, autopct='%1.1f%%', startangle=90, 
                    colors=colors[:len(labels)], textprops={'fontsize': 8}
                )
                # Làm đậm phần trăm
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')
                    autotext.set_fontsize(9)
                self.ax2.axis('equal')
            else:
                self.ax2.text(0.5, 0.5, 'Chưa có dữ liệu', ha='center', va='center', transform=self.ax2.transAxes)
            
            self.canvas.draw()
            
            cursor.close()
            conn.close()
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi tải thống kê: {e}")
            import traceback
            traceback.print_exc()