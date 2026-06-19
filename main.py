# main.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta, date
from tkcalendar import DateEntry

from config import COLORS, SIDEBAR_WIDTH, CAR_BRANDS, SEATS_OPTIONS
from database import init_database, get_db_connection, get_statistics
from utils.helpers import load_car_image, get_car_image_url, format_currency

from views.login_view import LoginView
from views.dashboard_view import DashboardView
from views.car_management import CarManagementView
from views.customer_management import CustomerManagementView
from views.rental_management import RentalManagementView
from views.statistics_view import StatisticsView

class CarRentalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Hệ Thống Quản Lý Cho Thuê Xe")
        self.root.configure(bg='#2c3e50')
        
        self.current_user = None
        self.filter_frame = None
        
        init_database()
        self.show_login()
    
    def show_login(self):
        window_width = 450
        window_height = 520
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.root.resizable(False, False)
        self.root.state('normal')
        
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.login_view = LoginView(self.root, self.on_login_success)
    
    def on_login_success(self, user):
        self.current_user = user
        self.setup_main_app()
    
    def setup_main_app(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.root.geometry("1400x850")
        self.root.resizable(True, True)
        self.root.state('zoomed')
        self.root.configure(bg=COLORS['bg'])
        
        self.create_header()
        
        self.main_container = tk.Frame(self.root, bg=COLORS['bg'])
        self.main_container.pack(fill='both', expand=True)
        
        self.create_sidebar()
        
        self.content_frame = tk.Frame(self.main_container, bg=COLORS['bg'])
        self.content_frame.pack(side='right', fill='both', expand=True)
        
        self.inner_content = tk.Frame(self.content_frame, bg=COLORS['bg'])
        self.inner_content.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.current_view = None
        self.views = {}
        self.switch_view("dashboard")
        
        self.create_footer()
    
    def create_header(self):
        header_frame = tk.Frame(self.root, bg=COLORS['primary'], height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(
            header_frame,
            text="🚗 HỆ THỐNG QUẢN LÝ CHO THUÊ XE",
            font=('Arial', 18, 'bold'),
            bg=COLORS['primary'],
            fg='white'
        ).pack(side='left', padx=30, pady=18)
        
        user_frame = tk.Frame(header_frame, bg=COLORS['primary'])
        user_frame.pack(side='right', padx=30)
        
        tk.Label(
            user_frame,
            text=f"👤 {self.current_user['full_name']} ({self.current_user['role']})",
            font=('Arial', 10),
            bg=COLORS['primary'],
            fg='white'
        ).pack(side='left', padx=10)
        
        logout_btn = tk.Button(
            user_frame,
            text="ĐĂNG XUẤT",
            bg='#e74c3c',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief='flat',
            padx=12,
            command=self.logout
        )
        logout_btn.pack(side='left')
        logout_btn.bind('<Enter>', lambda e: logout_btn.config(bg='#c0392b'))
        logout_btn.bind('<Leave>', lambda e: logout_btn.config(bg='#e74c3c'))
    
    def create_sidebar(self):
        self.sidebar = tk.Frame(self.main_container, bg=COLORS['sidebar'], width=250)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)
        
        logo_frame = tk.Frame(self.sidebar, bg=COLORS['sidebar'], height=80)
        logo_frame.pack(fill='x', pady=(15, 10))
        logo_frame.pack_propagate(False)
        
        tk.Label(
            logo_frame,
            text="🚗\nCAR RENTAL",
            font=('Arial', 16, 'bold'),
            bg=COLORS['sidebar'],
            fg='white'
        ).pack(expand=True)
        
        menus = [
            ("🏠 Dashboard", "dashboard"),
            ("🚗 Quản lý xe", "cars"),
            ("👤 Quản lý khách hàng", "customers"),
            ("📄 Quản lý hợp đồng", "rentals"),
            ("📊 Thống kê", "statistics")
        ]
        
        self.menu_buttons = {}
        for text, view in menus:
            btn = tk.Button(
                self.sidebar,
                text=text,
                font=('Arial', 11),
                bg=COLORS['sidebar'],
                fg='white',
                relief='flat',
                cursor='hand2',
                anchor='w',
                padx=20,
                pady=10,
                command=lambda v=view: self.switch_view(v)
            )
            btn.pack(fill='x', pady=2)
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg=COLORS['sidebar_hover']))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg=COLORS['sidebar']))
            self.menu_buttons[view] = btn
        
        tk.Frame(self.sidebar, bg='#34495e', height=1).pack(fill='x', pady=10)
        
        self.create_filter()
        self.filter_frame.pack_forget()
    
    def create_filter(self):
        self.filter_frame = tk.Frame(self.sidebar, bg=COLORS['sidebar'])
        
        tk.Label(
            self.filter_frame,
            text="🔍 BỘ LỌC",
            font=('Arial', 11, 'bold'),
            bg=COLORS['sidebar'],
            fg='white'
        ).pack(anchor='w', pady=(0, 8))
        
        tk.Label(
            self.filter_frame,
            text="Hãng xe:",
            font=('Arial', 9),
            bg=COLORS['sidebar'],
            fg='#bdc3c7'
        ).pack(anchor='w')
        
        self.brand_filter_var = tk.StringVar(value="Tất cả")
        brand_combo = ttk.Combobox(
            self.filter_frame,
            textvariable=self.brand_filter_var,
            font=('Arial', 9),
            state='readonly',
            width=22
        )
        brand_combo['values'] = CAR_BRANDS
        brand_combo.pack(pady=(3, 8), fill='x')
        brand_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_filter())
        
        tk.Label(
            self.filter_frame,
            text="Khoảng giá:",
            font=('Arial', 9),
            bg=COLORS['sidebar'],
            fg='#bdc3c7'
        ).pack(anchor='w')
        
        price_frame = tk.Frame(self.filter_frame, bg=COLORS['sidebar'])
        price_frame.pack(fill='x', pady=5)
        
        tk.Label(price_frame, text="Từ:", font=('Arial', 8), bg=COLORS['sidebar'], fg='#bdc3c7').pack(side='left')
        self.min_price_entry = tk.Entry(price_frame, width=9, font=('Arial', 9))
        self.min_price_entry.pack(side='left', padx=(5, 8))
        
        tk.Label(price_frame, text="Đến:", font=('Arial', 8), bg=COLORS['sidebar'], fg='#bdc3c7').pack(side='left')
        self.max_price_entry = tk.Entry(price_frame, width=9, font=('Arial', 9))
        self.max_price_entry.pack(side='left', padx=5)
        
        tk.Label(
            self.filter_frame,
            text="Số chỗ:",
            font=('Arial', 9),
            bg=COLORS['sidebar'],
            fg='#bdc3c7'
        ).pack(anchor='w', pady=(8, 0))
        
        self.seats_filter_var = tk.StringVar(value="Tất cả")
        seats_combo = ttk.Combobox(
            self.filter_frame,
            textvariable=self.seats_filter_var,
            font=('Arial', 9),
            state='readonly',
            width=22
        )
        seats_combo['values'] = SEATS_OPTIONS
        seats_combo.pack(pady=(3, 8), fill='x')
        seats_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_filter())
        
        btn_frame = tk.Frame(self.filter_frame, bg=COLORS['sidebar'])
        btn_frame.pack(fill='x', pady=5)
        
        tk.Button(
            btn_frame,
            text="ÁP DỤNG",
            bg=COLORS['secondary'],
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief='flat',
            command=self.apply_filter
        ).pack(side='left', padx=(0, 5), fill='x', expand=True)
        
        tk.Button(
            btn_frame,
            text="ĐẶT LẠI",
            bg=COLORS['warning'],
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief='flat',
            command=self.reset_filter
        ).pack(side='left', padx=(5, 0), fill='x', expand=True)
    
    def create_footer(self):
        footer_frame = tk.Frame(self.root, bg=COLORS['primary'], height=30)
        footer_frame.pack(fill='x', side='bottom')
        footer_frame.pack_propagate(False)
        
        tk.Label(
            footer_frame,
            text=f"© 2026 - Hệ Thống Quản Lý Cho Thuê Xe | Người dùng: {self.current_user['username']}",
            font=('Arial', 8),
            bg=COLORS['primary'],
            fg='white'
        ).pack(pady=6)
    
    def switch_view(self, view):
        for v, btn in self.menu_buttons.items():
            btn.config(bg=COLORS['sidebar'])
        if view in self.menu_buttons:
            self.menu_buttons[view].config(bg=COLORS['sidebar_hover'])
        
        if view == "dashboard":
            self.filter_frame.pack(fill='x', padx=15, pady=5)
        else:
            self.filter_frame.pack_forget()
        
        for widget in self.inner_content.winfo_children():
            widget.destroy()
        
        if view == "dashboard":
            self.views['dashboard'] = DashboardView(self.inner_content, self.open_rental_dialog)
        elif view == "cars":
            self.views['cars'] = CarManagementView(self.inner_content, self.on_data_changed)
        elif view == "customers":
            self.views['customers'] = CustomerManagementView(self.inner_content, self.on_data_changed)
        elif view == "rentals":
            self.views['rentals'] = RentalManagementView(self.inner_content)
        elif view == "statistics":
            self.views['statistics'] = StatisticsView(self.inner_content)
        
        self.current_view = view
    
    def apply_filter(self):
        if self.current_view == 'dashboard' and 'dashboard' in self.views:
            filters = {
                'brand': self.brand_filter_var.get(),
                'min_price': self.min_price_entry.get().strip(),
                'max_price': self.max_price_entry.get().strip(),
                'seats': self.seats_filter_var.get()
            }
            self.views['dashboard'].refresh(filters)
    
    def reset_filter(self):
        self.brand_filter_var.set("Tất cả")
        self.min_price_entry.delete(0, tk.END)
        self.max_price_entry.delete(0, tk.END)
        self.seats_filter_var.set("Tất cả")
        self.apply_filter()
    
    def on_data_changed(self):
        if 'dashboard' in self.views:
            self.views['dashboard'].refresh()
        if 'rentals' in self.views:
            self.views['rentals'].refresh_table()
    
    def load_customers_for_dialog(self):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT customer_id, customer_code, name FROM customers ORDER BY customer_id")
            customers = cursor.fetchall()
            cursor.close()
            conn.close()
            
            values = ["-- Chọn khách hàng --"]
            customer_map = {}
            for cust in customers:
                customer_map[cust[1]] = cust[0]
                values.append(f"{cust[1]} - {cust[2]}")
            
            return values, customer_map
        except Exception as e:
            print(f"Lỗi load khách hàng: {e}")
            return ["-- Chọn khách hàng --"], {}
    
    def open_rental_dialog(self, car_data):
        if not car_data['is_available']:
            messagebox.showerror("Thông báo", f"Xe {car_data['brand']} {car_data['model']} đã được thuê!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Thuê xe")
        dialog.geometry("550x650")
        dialog.configure(bg='white')
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (550 // 2)
        y = (dialog.winfo_screenheight() // 2) - (650 // 2)
        dialog.geometry(f'+{x}+{y}')
        
        tk.Label(dialog, text="📝 THÔNG TIN THUÊ XE", font=('Arial', 18, 'bold'), bg='white', fg='#2c3e50').pack(pady=(20, 15))
        
        info_frame = tk.Frame(dialog, bg='#f0f0f0', relief='solid', bd=1)
        info_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(info_frame, text=f"🚗 {car_data['brand']} {car_data['model']} ({car_data['year']})", 
                font=('Arial', 13, 'bold'), bg='#f0f0f0', fg='#2c3e50').pack(pady=(10, 5))
        tk.Label(info_frame, text=f"💰 Giá thuê: {format_currency(car_data['price_per_day'])} đ/ngày", 
                font=('Arial', 12), bg='#f0f0f0', fg='#e74c3c').pack(pady=(0, 10))
        
        form_frame = tk.Frame(dialog, bg='white')
        form_frame.pack(fill='x', padx=20, pady=15)
        
        # Ngày hợp đồng
        tk.Label(form_frame, text="Ngày hợp đồng:", bg='white', font=('Arial', 11, 'bold')).pack(anchor='w', pady=(0, 5))
        contract_date_display = tk.Entry(form_frame, font=('Arial', 11), width=35, state='readonly')
        contract_date_display.pack(fill='x', pady=(0, 10))
        contract_date_display.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Chọn khách hàng - KHÔNG dùng self
        tk.Label(form_frame, text="Chọn khách hàng:", bg='white', font=('Arial', 11, 'bold')).pack(anchor='w', pady=(10, 5))
        
        cust_frame = tk.Frame(form_frame, bg='white')
        cust_frame.pack(fill='x', pady=(0, 12))
        
        customer_combo = ttk.Combobox(cust_frame, font=('Arial', 11), width=38, state='readonly')
        customer_combo.pack(side='left', padx=(0, 10))
        customer_combo.set("-- Chọn khách hàng --")
        
        customer_values, customer_map = self.load_customers_for_dialog()
        customer_combo['values'] = customer_values
        customer_combo.set("-- Chọn khách hàng --")
        
        # Ngày thuê
        tk.Label(form_frame, text="Ngày thuê:", bg='white', font=('Arial', 11, 'bold')).pack(anchor='w', pady=(10, 5))
        rent_frame = tk.Frame(form_frame, bg='white')
        rent_frame.pack(fill='x', pady=(0, 10))
        
        rent_date = DateEntry(rent_frame, font=('Arial', 11), width=25,
                              background='#3498db', foreground='white', borderwidth=2,
                              date_pattern='yyyy-mm-dd', locale='vi_VN')
        rent_date.pack(side='left', padx=5)
        rent_date.set_date(datetime.now())
        
        # Ngày trả
        tk.Label(form_frame, text="Ngày trả:", bg='white', font=('Arial', 11, 'bold')).pack(anchor='w', pady=(10, 5))
        return_frame = tk.Frame(form_frame, bg='white')
        return_frame.pack(fill='x', pady=(0, 10))
        
        return_date = DateEntry(return_frame, font=('Arial', 11), width=25,
                                background='#3498db', foreground='white', borderwidth=2,
                                date_pattern='yyyy-mm-dd', locale='vi_VN')
        return_date.pack(side='left', padx=5)
        return_date.set_date(datetime.now() + timedelta(days=1))
        
        # Tổng tiền
        total_label = tk.Label(form_frame, text="💰 Tổng tiền: 0 đ", bg='white', font=('Arial', 14, 'bold'), fg='#e74c3c')
        total_label.pack(pady=(15, 10))
        
        def calculate_total(*args):
            try:
                rent_raw = rent_date.get()
                ret_raw = return_date.get()
                
                if rent_raw and ret_raw:
                    if isinstance(rent_raw, str):
                        rent = datetime.strptime(rent_raw, "%Y-%m-%d")
                    else:
                        rent = rent_raw
                        
                    if isinstance(ret_raw, str):
                        ret = datetime.strptime(ret_raw, "%Y-%m-%d")
                    else:
                        ret = ret_raw
                    
                    days = (ret - rent).days
                    if days > 0:
                        total = days * car_data['price_per_day']
                        total_label.config(text=f"💰 Tổng tiền: {format_currency(total)} đ ({days} ngày)")
                    else:
                        total_label.config(text="💰 Tổng tiền: 0 đ (Ngày trả phải sau ngày thuê)")
            except Exception as e:
                print(f"Lỗi tính tiền: {e}")
                total_label.config(text="💰 Tổng tiền: 0 đ")
        
        rent_date.bind('<<DateEntrySelected>>', calculate_total)
        return_date.bind('<<DateEntrySelected>>', calculate_total)
        
        # Nút bấm
        btn_frame = tk.Frame(dialog, bg='white')
        btn_frame.pack(pady=20)
        
        def process_rental():
            try:
                selected = customer_combo.get()
                if not selected or selected == "-- Chọn khách hàng --":
                    messagebox.showerror("Lỗi", "Vui lòng chọn khách hàng!")
                    return
                
                customer_code = selected.split(" - ")[0]
                customer_id = customer_map.get(customer_code)
                
                if not customer_id:
                    messagebox.showerror("Lỗi", f"Khách hàng '{customer_code}' không tồn tại!")
                    return
                
                contract_date = datetime.now().strftime("%Y-%m-%d")
                
                rent_raw = rent_date.get()
                ret_raw = return_date.get()
                
                if isinstance(rent_raw, date):
                    rent = rent_raw.strftime("%Y-%m-%d")
                else:
                    rent = rent_raw
                    
                if isinstance(ret_raw, date):
                    ret = ret_raw.strftime("%Y-%m-%d")
                else:
                    ret = ret_raw
                
                if not all([customer_id, rent, ret]):
                    messagebox.showerror("Lỗi", "Vui lòng chọn đầy đủ thông tin!")
                    return
                
                conn = get_db_connection()
                cursor = conn.cursor()
                
                cursor.execute("SELECT COUNT(*) FROM customers WHERE customer_id = %s", (customer_id,))
                if cursor.fetchone()[0] == 0:
                    messagebox.showerror("Lỗi", f"Khách hàng '{customer_code}' không tồn tại!")
                    cursor.close()
                    conn.close()
                    return
                
                d1 = datetime.strptime(rent, "%Y-%m-%d")
                d2 = datetime.strptime(ret, "%Y-%m-%d")
                days = (d2 - d1).days
                if days <= 0:
                    messagebox.showerror("Lỗi", "Ngày trả phải sau ngày thuê!")
                    cursor.close()
                    conn.close()
                    return
                total = days * car_data['price_per_day']
                
                rental_id = f"HD{datetime.now().strftime('%Y%m%d%H%M%S')}"
                
                cursor.execute(
                    "INSERT INTO rentals (rental_id, contract_date, car_id, customer_id, rent_date, return_date, total_cost) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (rental_id, contract_date, car_data['car_id'], customer_id, rent, ret, total)
                )
                cursor.execute("UPDATE cars SET is_available=FALSE WHERE car_id=%s", (car_data['car_id'],))
                conn.commit()
                
                messagebox.showinfo("Thành công", f"✅ THUÊ XE THÀNH CÔNG!\n\n"
                                   f"📄 Mã hợp đồng: {rental_id}\n"
                                   f"📅 Ngày HĐ: {contract_date}\n"
                                   f"🚗 Xe: {car_data['brand']} {car_data['model']}\n"
                                   f"👤 Khách hàng: {customer_code}\n"
                                   f"📅 Số ngày: {days}\n"
                                   f"💰 Tổng tiền: {format_currency(total)} đ")
                dialog.destroy()
                self.on_data_changed()
                
            except Exception as e:
                messagebox.showerror("Lỗi", f"Lỗi: {str(e)}")
                import traceback
                traceback.print_exc()
            finally:
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
        
        tk.Button(btn_frame, text="✅ XÁC NHẬN", bg='#27ae60', fg='white', font=('Arial', 12, 'bold'), 
                 padx=25, pady=8, cursor='hand2', command=process_rental).pack(side='left', padx=10)
        tk.Button(btn_frame, text="❌ HỦY", bg='#95a5a6', fg='white', font=('Arial', 12, 'bold'), 
                 padx=25, pady=8, cursor='hand2', command=dialog.destroy).pack(side='left', padx=10)
    
    def logout(self):
        if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn đăng xuất?"):
            self.current_user = None
            self.show_login()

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