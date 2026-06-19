import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
from tkcalendar import DateEntry
from database import get_db_connection
from utils.helpers import format_currency
from config import COLORS


class RentalManagementView:
    def __init__(self, parent, on_data_changed=None):
        self.parent = parent
        self.on_data_changed = on_data_changed
        self.rentals_tree = None
        self.current_rental_id = None
        self.current_car_id = None
        
        self.car_combo = None
        self.customer_combo = None
        self.rent_date_picker = None
        self.return_date_picker = None
        
        self._total_deducted = 0
        self._return_amount = 0
        
        self.setup_ui()
        self.refresh_table()
    
    def setup_ui(self):
        tk.Label(
            self.parent,
            text="📄 QUẢN LÝ HỢP ĐỒNG THUÊ XE",
            font=('Arial', 24, 'bold'),
            bg=COLORS['bg'],
            fg=COLORS['primary']
        ).pack(anchor='w', pady=(0, 20))
        
        self.create_form()
        self.create_buttons()
        self.create_search()
        self.create_treeview()
    
    def create_form(self):
        form_frame = tk.LabelFrame(self.parent, text="THÔNG TIN HỢP ĐỒNG", font=('Arial', 12, 'bold'), bg='white', padx=15, pady=15)
        form_frame.pack(fill='x', pady=(0, 15))
        
        row1 = tk.Frame(form_frame, bg='white')
        row1.pack(fill='x', pady=5)
        tk.Label(row1, text="Mã hợp đồng:", font=('Arial', 10), bg='white', width=12, anchor='e').pack(side='left', padx=5)
        self.rental_id_entry = tk.Entry(row1, font=('Arial', 10), width=20, state='readonly')
        self.rental_id_entry.pack(side='left', padx=5)
        tk.Label(row1, text="(Tự động)", font=('Arial', 8), bg='white', fg='gray').pack(side='left', padx=2)
        
        row2 = tk.Frame(form_frame, bg='white')
        row2.pack(fill='x', pady=5)
        tk.Label(row2, text="Ngày hợp đồng:", font=('Arial', 10, 'bold'), bg='white', width=12, anchor='e').pack(side='left', padx=5)
        self.contract_date_entry = tk.Entry(row2, font=('Arial', 10), width=20, state='readonly')
        self.contract_date_entry.pack(side='left', padx=5)
        self.contract_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        tk.Label(row2, text="(Tự động)", font=('Arial', 8), bg='white', fg='gray').pack(side='left', padx=2)
        
        row3 = tk.Frame(form_frame, bg='white')
        row3.pack(fill='x', pady=5)
        tk.Label(row3, text="Chọn xe:", font=('Arial', 10, 'bold'), bg='white', width=12, anchor='e').pack(side='left', padx=5)
        self.car_combo = ttk.Combobox(row3, font=('Arial', 11), width=35, state='readonly')
        self.car_combo.pack(side='left', padx=5)
        self.car_combo.set("-- Chọn xe --")
        tk.Button(row3, text="🔄", bg='#3498db', fg='white', font=('Arial', 10, 'bold'),
                 width=3, cursor='hand2', command=self.load_cars_to_combo).pack(side='left', padx=2)
        self.load_cars_to_combo()
        self.car_combo.bind('<<ComboboxSelected>>', self.calculate_total)
        
        row4 = tk.Frame(form_frame, bg='white')
        row4.pack(fill='x', pady=5)
        tk.Label(row4, text="Chọn khách hàng:", font=('Arial', 10, 'bold'), bg='white', width=12, anchor='e').pack(side='left', padx=5)
        self.customer_combo = ttk.Combobox(row4, font=('Arial', 11), width=35, state='readonly')
        self.customer_combo.pack(side='left', padx=5)
        self.customer_combo.set("-- Chọn khách hàng --")
        tk.Button(row4, text="🔄", bg='#3498db', fg='white', font=('Arial', 10, 'bold'),
                 width=3, cursor='hand2', command=self.load_customers_to_combo).pack(side='left', padx=2)
        self.load_customers_to_combo()
        
        row5 = tk.Frame(form_frame, bg='white')
        row5.pack(fill='x', pady=5)
        tk.Label(row5, text="Ngày thuê:", font=('Arial', 10, 'bold'), bg='white', width=12, anchor='e').pack(side='left', padx=5)
        self.rent_date_picker = DateEntry(row5, font=('Arial', 11), width=15,
                                          background='#3498db', foreground='white', borderwidth=2,
                                          date_pattern='yyyy-mm-dd')
        self.rent_date_picker.pack(side='left', padx=5)
        self.rent_date_picker.set_date(datetime.now())
        self.rent_date_picker.bind('<<DateEntrySelected>>', self.calculate_total)
        
        tk.Label(row5, text="Ngày trả:", font=('Arial', 10, 'bold'), bg='white', width=12, anchor='e').pack(side='left', padx=5)
        self.return_date_picker = DateEntry(row5, font=('Arial', 11), width=15,
                                            background='#3498db', foreground='white', borderwidth=2,
                                            date_pattern='yyyy-mm-dd')
        self.return_date_picker.pack(side='left', padx=5)
        self.return_date_picker.set_date(datetime.now())
        self.return_date_picker.bind('<<DateEntrySelected>>', self.calculate_total)
        
        row6 = tk.Frame(form_frame, bg='white')
        row6.pack(fill='x', pady=5)
        tk.Label(row6, text="Tổng tiền:", font=('Arial', 10, 'bold'), bg='white', width=12, anchor='e').pack(side='left', padx=5)
        self.total_label = tk.Label(row6, text="0 đ", font=('Arial', 10, 'bold'), bg='white', fg='#e74c3c')
        self.total_label.pack(side='left', padx=5)
        
        row7 = tk.Frame(form_frame, bg='white')
        row7.pack(fill='x', pady=5)
        tk.Label(row7, text="Tiền cọc:", font=('Arial', 10, 'bold'), bg='white', width=12, anchor='e').pack(side='left', padx=5)
        self.deposit_entry = tk.Entry(row7, font=('Arial', 10), width=15)
        self.deposit_entry.pack(side='left', padx=5)
        tk.Label(row7, text="(Gợi ý: 50% giá 1 ngày)", font=('Arial', 8), bg='white', fg='gray').pack(side='left', padx=5)
        self.deposit_entry.bind('<KeyRelease>', self.on_deposit_change)
        
        row8 = tk.Frame(form_frame, bg='white')
        row8.pack(fill='x', pady=5)
        tk.Label(row8, text="Đã thanh toán:", font=('Arial', 10, 'bold'), bg='white', width=12, anchor='e').pack(side='left', padx=5)
        self.paid_label = tk.Label(row8, text="0 đ", font=('Arial', 10, 'bold'), bg='white', fg='#27ae60')
        self.paid_label.pack(side='left', padx=5)
        
        row9 = tk.Frame(form_frame, bg='white')
        row9.pack(fill='x', pady=5)
        tk.Label(row9, text="Còn lại:", font=('Arial', 10, 'bold'), bg='white', width=12, anchor='e').pack(side='left', padx=5)
        self.remaining_label = tk.Label(row9, text="0 đ", font=('Arial', 10, 'bold'), bg='white', fg='#e74c3c')
        self.remaining_label.pack(side='left', padx=5)
    
    def on_deposit_change(self, event=None):
        """Tự động cập nhật khi thay đổi tiền cọc"""
        if not self.current_rental_id:
            return
        
        try:
            deposit_str = self.deposit_entry.get().strip().replace(',', '')
            if not deposit_str:
                return
            
            new_deposit = float(deposit_str)
            
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT total_cost, total_paid FROM rentals WHERE rental_id = %s", 
                          (self.current_rental_id,))
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if result:
                total_cost = float(result[0]) if result[0] else 0
                total_paid = float(result[1]) if result[1] else 0
                
                remaining = total_cost + new_deposit - total_paid
                
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE rentals 
                    SET deposit_amount = %s, remaining_balance = %s
                    WHERE rental_id = %s
                """, (new_deposit, remaining, self.current_rental_id))
                conn.commit()
                cursor.close()
                conn.close()
                
                self.remaining_label.config(text=f"{format_currency(remaining)} đ")
                self.refresh_table()
                
        except ValueError:
            pass
        except Exception as e:
            print(f"Lỗi cập nhật tiền cọc: {e}")
    
    def load_cars_to_combo(self):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT car_id, brand, model, is_available FROM cars ORDER BY car_id")
            cars = cursor.fetchall()
            cursor.close()
            conn.close()
            if self.car_combo:
                self.car_combo['values'] = []
            values = ["-- Chọn xe --"]
            for car in cars:
                status = "✅" if car[3] else "❌"
                values.append(f"{car[0]} - {car[1]} {car[2]} {status}")
            if self.car_combo:
                self.car_combo['values'] = values
                self.car_combo.set("-- Chọn xe --")
        except Exception as e:
            print(f"Lỗi load xe: {e}")
    
    def load_customers_to_combo(self):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT customer_code, name FROM customers ORDER BY customer_id")
            customers = cursor.fetchall()
            cursor.close()
            conn.close()
            if self.customer_combo:
                self.customer_combo['values'] = []
            values = ["-- Chọn khách hàng --"]
            for cust in customers:
                values.append(f"{cust[0]} - {cust[1]}")
            if self.customer_combo:
                self.customer_combo['values'] = values
                self.customer_combo.set("-- Chọn khách hàng --")
        except Exception as e:
            print(f"Lỗi load khách hàng: {e}")
    
    def get_customer_id_by_code(self, customer_code):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT customer_id FROM customers WHERE customer_code = %s", (customer_code,))
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            return result[0] if result else None
        except Exception as e:
            print(f"Lỗi lấy customer_id: {e}")
            return None
    
    def get_customer_code_by_id(self, customer_id):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT customer_code FROM customers WHERE customer_id = %s", (customer_id,))
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            return result[0] if result else None
        except Exception as e:
            print(f"Lỗi lấy customer_code: {e}")
            return None
    
    def safe_date_to_obj(self, value):
        """Chuyển đổi an toàn từ nhiều định dạng sang datetime.date"""
        if value is None:
            return datetime.now().date()
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            try:
                return datetime.strptime(value, "%Y-%m-%d").date()
            except ValueError:
                try:
                    return datetime.strptime(value, "%d/%m/%Y").date()
                except ValueError:
                    return datetime.now().date()
        return datetime.now().date()
    
    def calculate_total(self, event=None):
        car_selected = self.car_combo.get() if self.car_combo else ""
        
        try:
            rent_date_obj = self.rent_date_picker.get_date() if self.rent_date_picker else None
            return_date_obj = self.return_date_picker.get_date() if self.return_date_picker else None
            
            if not rent_date_obj or not return_date_obj:
                self.total_label.config(text="0 đ")
                return
            
            rent_date = self.safe_date_to_obj(rent_date_obj)
            return_date = self.safe_date_to_obj(return_date_obj)
            
            days = (return_date - rent_date).days
            
            if days <= 0:
                self.total_label.config(text="Ngày trả phải sau ngày thuê")
                return
                
        except Exception as e:
            self.total_label.config(text="Lỗi định dạng ngày")
            print(f"Lỗi: {e}")
            return
        
        if not car_selected or car_selected == "-- Chọn xe --":
            self.total_label.config(text="0 đ")
            return
        
        car_id = car_selected.split(" - ")[0]
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT price_per_day FROM cars WHERE car_id = %s", (car_id,))
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if not result:
                self.total_label.config(text="Xe không tồn tại")
                return
            
            total = days * float(result[0])
            self.total_label.config(text=f"{total:,.0f} đ ({days} ngày)")
        except Exception as e:
            self.total_label.config(text="Lỗi tính tiền")
            print(f"Lỗi tính tiền: {e}")
    
    def create_buttons(self):
        btn_frame = tk.Frame(self.parent, bg=COLORS['bg'])
        btn_frame.pack(fill='x', pady=10)
        
        tk.Button(btn_frame, text="➕ THÊM HỢP ĐỒNG", bg='#27ae60', fg='white', 
                 font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.add_rental).pack(side='left', padx=5)
        tk.Button(btn_frame, text="✏️ CẬP NHẬT", bg='#f39c12', fg='white', 
                 font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.update_rental).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🗑️ XÓA", bg='#e74c3c', fg='white', 
                 font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.delete_rental).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🔄 TRẢ XE", bg='#2980b9', fg='white', 
                 font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.return_car).pack(side='left', padx=5)
        tk.Button(btn_frame, text="💳 THANH TOÁN", bg='#8e44ad', fg='white', 
                 font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.open_payment).pack(side='left', padx=5)
        tk.Button(btn_frame, text="📄 IN HỢP ĐỒNG", bg='#1abc9c', fg='white', 
                 font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.print_contract).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🔄 LÀM MỚI", bg='#95a5a6', fg='white', 
                 font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.clear_entries).pack(side='left', padx=5)
    
    def print_contract(self):
        """In hợp đồng ra PDF"""
        if not self.current_rental_id:
            messagebox.showerror("Lỗi", "Vui lòng chọn hợp đồng cần in!")
            return
        
        try:
            from tkinter import filedialog
            
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT r.*, c.brand, c.model, c.license_plate, c.year, c.price_per_day,
                       cu.name as customer_name, cu.phone as customer_phone, 
                       cu.address as customer_address, cu.identity_number as customer_id_card
                FROM rentals r 
                JOIN cars c ON r.car_id = c.car_id 
                JOIN customers cu ON r.customer_id = cu.customer_id
                WHERE r.rental_id = %s
            """, (self.current_rental_id,))
            
            rental = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if not rental:
                messagebox.showerror("Lỗi", "Không tìm thấy hợp đồng!")
                return
            
            rent_date = self.safe_date_to_obj(rental['rent_date'])
            return_date = self.safe_date_to_obj(rental['return_date'])
            days = (return_date - rent_date).days
            
            contract_data = {
                'rental_id': rental['rental_id'],
                'contract_date': rental['contract_date'].strftime("%d/%m/%Y") if rental['contract_date'] else '',
                'rent_date': rental['rent_date'].strftime("%d/%m/%Y") if rental['rent_date'] else '',
                'return_date': rental['return_date'].strftime("%d/%m/%Y") if rental['return_date'] else '',
                'days': days,
                'customer_name': rental['customer_name'],
                'customer_phone': rental.get('customer_phone', ''),
                'customer_address': rental.get('customer_address', ''),
                'customer_id_card': rental.get('customer_id_card', ''),
                'car_id': rental['car_id'],
                'brand': rental['brand'],
                'model': rental['model'],
                'license_plate': rental.get('license_plate', ''),
                'year': rental.get('year', ''),
                'rental_cost': days * float(rental['price_per_day']),
                'deposit': float(rental.get('deposit_amount', 0)),
                'total_paid': float(rental.get('total_paid', 0)),
            }
            
            default_filename = f"HopDong_{contract_data['rental_id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                initialfile=default_filename,
                title="Chọn nơi lưu hợp đồng PDF"
            )
            
            if not file_path:
                return
            
            from utils.contract_pdf import generate_contract_pdf
            pdf_file = generate_contract_pdf(contract_data, file_path)
            
            import os
            os.startfile(pdf_file)
            
            messagebox.showinfo("Thành công", f"✅ Đã tạo hợp đồng PDF!\n📄 File: {pdf_file}")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi tạo hợp đồng: {e}")
            import traceback
            traceback.print_exc()
    
    def return_car(self):
        if not self.current_rental_id:
            messagebox.showerror("Lỗi", "Vui lòng chọn hợp đồng cần trả xe!")
            return
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT r.*, c.brand, c.model, c.price_per_day
            FROM rentals r 
            JOIN cars c ON r.car_id = c.car_id 
            WHERE r.rental_id = %s
        """, (self.current_rental_id,))
        rental = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not rental:
            messagebox.showerror("Lỗi", "Không tìm thấy hợp đồng!")
            return
        
        self.open_return_dialog(rental)
    
    def open_return_dialog(self, rental):
        dialog = tk.Toplevel(self.parent)
        dialog.title("🔄 TRẢ XE")
        dialog.geometry("520x680")
        dialog.configure(bg='white')
        dialog.resizable(False, False)
        dialog.transient(self.parent)
        dialog.grab_set()
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (520 // 2)
        y = (dialog.winfo_screenheight() // 2) - (680 // 2)
        dialog.geometry(f'+{x}+{y}')
        
        canvas = tk.Canvas(dialog, bg='white', highlightthickness=0)
        scrollbar = tk.Scrollbar(dialog, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        tk.Label(scrollable_frame, text="🔄 TRẢ XE", 
                font=('Arial', 18, 'bold'), bg='white', fg='#2c3e50').pack(pady=(20, 15))
        
        info_frame = tk.Frame(scrollable_frame, bg='#f0f0f0', relief='solid', bd=1)
        info_frame.pack(fill='x', padx=20, pady=10)
        
        rent_date_display = self.safe_date_to_obj(rental['rent_date']).strftime("%Y-%m-%d")
        return_date_display = self.safe_date_to_obj(rental['return_date']).strftime("%Y-%m-%d")
        
        tk.Label(info_frame, text=f"📄 Mã HĐ: {rental['rental_id']}", 
                font=('Arial', 12), bg='#f0f0f0', fg='#2c3e50').pack(pady=3)
        tk.Label(info_frame, text=f"🚗 Xe: {rental['brand']} {rental['model']}", 
                font=('Arial', 12), bg='#f0f0f0', fg='#2c3e50').pack(pady=3)
        tk.Label(info_frame, text=f"📅 Ngày thuê: {rent_date_display} → {return_date_display}", 
                font=('Arial', 12), bg='#f0f0f0', fg='#2c3e50').pack(pady=3)
        
        form_frame = tk.Frame(scrollable_frame, bg='white')
        form_frame.pack(fill='x', padx=20, pady=15)
        
        deposit_amount = float(rental.get('deposit_amount', 0)) if rental.get('deposit_amount') else 0
        
        tk.Label(form_frame, text=f"💰 Tiền cọc: {format_currency(deposit_amount)} đ", 
                font=('Arial', 12, 'bold'), bg='white', fg='#3498db').pack(anchor='w', pady=5)
        
        tk.Label(form_frame, text="Tình trạng xe:", 
                font=('Arial', 11, 'bold'), bg='white').pack(anchor='w', pady=(10, 5))
        
        car_status_var = tk.StringVar(value="good")
        status_frame = tk.Frame(form_frame, bg='white')
        status_frame.pack(fill='x', pady=5)
        
        tk.Radiobutton(status_frame, text="✅ Xe nguyên vẹn", variable=car_status_var, 
                      value="good", bg='white', font=('Arial', 10)).pack(side='left', padx=10)
        tk.Radiobutton(status_frame, text="⚠️ Hư hỏng nhẹ", variable=car_status_var, 
                      value="minor", bg='white', font=('Arial', 10)).pack(side='left', padx=10)
        tk.Radiobutton(status_frame, text="❌ Hư hỏng nặng", variable=car_status_var, 
                      value="major", bg='white', font=('Arial', 10)).pack(side='left', padx=10)
        
        tk.Label(form_frame, text="Mô tả hư hỏng (nếu có):", 
                font=('Arial', 11, 'bold'), bg='white').pack(anchor='w', pady=(10, 5))
        damage_desc_entry = tk.Text(form_frame, font=('Arial', 10), height=3, width=50)
        damage_desc_entry.pack(fill='x', pady=5)
        
        tk.Label(form_frame, text="Số ngày trả trễ:", 
                font=('Arial', 11, 'bold'), bg='white').pack(anchor='w', pady=(10, 5))
        late_days_entry = tk.Entry(form_frame, font=('Arial', 11), width=10)
        late_days_entry.pack(fill='x', pady=5)
        late_days_entry.insert(0, "0")
        
        tk.Label(form_frame, text="Chi phí sửa chữa (nếu có):", 
                font=('Arial', 11, 'bold'), bg='white').pack(anchor='w', pady=(10, 5))
        repair_cost_entry = tk.Entry(form_frame, font=('Arial', 11), width=15)
        repair_cost_entry.pack(fill='x', pady=5)
        repair_cost_entry.insert(0, "0")
        
        result_frame = tk.Frame(scrollable_frame, bg='white')
        result_frame.pack(fill='x', padx=20, pady=15)
        
        deduction_label = tk.Label(result_frame, text="💰 Số tiền khấu trừ: 0 đ", 
                                  font=('Arial', 12, 'bold'), bg='white', fg='#e74c3c')
        deduction_label.pack(anchor='w', pady=5)
        
        return_label = tk.Label(result_frame, text="💰 Số tiền hoàn lại: 0 đ", 
                               font=('Arial', 12, 'bold'), bg='white', fg='#27ae60')
        return_label.pack(anchor='w', pady=5)
        
        def update_deduction(*args):
            try:
                late_days = int(late_days_entry.get()) if late_days_entry.get() else 0
                repair_cost = float(repair_cost_entry.get().replace(',', '')) if repair_cost_entry.get() else 0
                price_per_day = float(rental['price_per_day']) if rental['price_per_day'] else 0
                late_fee = late_days * (price_per_day * 1.5)
                total_deducted = repair_cost + late_fee
                return_amount = max(0, deposit_amount - total_deducted)
                
                deduction_label.config(text=f"💰 Số tiền khấu trừ: {format_currency(total_deducted)} đ")
                return_label.config(text=f"💰 Số tiền hoàn lại: {format_currency(return_amount)} đ")
                
                self._total_deducted = total_deducted
                self._return_amount = return_amount
            except:
                deduction_label.config(text="💰 Số tiền khấu trừ: 0 đ")
                return_label.config(text="💰 Số tiền hoàn lại: 0 đ")
        
        late_days_entry.bind('<KeyRelease>', update_deduction)
        repair_cost_entry.bind('<KeyRelease>', update_deduction)
        update_deduction()
        
        btn_frame = tk.Frame(scrollable_frame, bg='white')
        btn_frame.pack(pady=20, fill='x', padx=20)
        
        def process_return():
            status = car_status_var.get()
            damage_desc = damage_desc_entry.get("1.0", tk.END).strip()
            total_deducted = self._total_deducted
            return_amount = self._return_amount
            
            msg = f"Xác nhận trả xe?\n\n"
            msg += f"🚗 Xe: {rental['brand']} {rental['model']}\n"
            msg += f"💰 Tiền cọc: {format_currency(deposit_amount)} đ\n"
            msg += f"📉 Khấu trừ: {format_currency(total_deducted)} đ\n"
            msg += f"💰 Hoàn lại: {format_currency(return_amount)} đ\n"
            
            if status != 'good':
                msg += f"\n⚠️ Tình trạng: {'Hư hỏng nhẹ' if status == 'minor' else 'Hư hỏng nặng'}\n"
                if damage_desc:
                    msg += f"📝 Mô tả: {damage_desc}\n"
            
            if not messagebox.askyesno("Xác nhận trả xe", msg):
                return
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute("UPDATE cars SET is_available = TRUE WHERE car_id = %s", (rental['car_id'],))
                
                deposit_status = 'returned' if return_amount >= deposit_amount else 'deducted'
                
                cursor.execute("SELECT total_cost, deposit_amount, total_paid FROM rentals WHERE rental_id = %s", (rental['rental_id'],))
                result = cursor.fetchone()
                
                if result:
                    total_cost = float(result[0]) if result[0] else 0
                    deposit_amt = float(result[1]) if result[1] else 0
                    total_paid = float(result[2]) if result[2] else 0
                    remaining_balance = (total_cost + deposit_amt) - total_paid
                
                repair_cost = float(repair_cost_entry.get().replace(',', '')) if repair_cost_entry.get() else 0
                late_days = int(late_days_entry.get()) if late_days_entry.get() else 0
                late_fee = late_days * (float(rental['price_per_day']) * 1.5)
                
                cursor.execute("""
                    UPDATE rentals 
                    SET 
                        deposit_status = %s,
                        deposit_return_date = CURDATE(),
                        deposit_return_amount = %s,
                        deposit_deducted_amount = %s,
                        damage_cost = %s,
                        damage_description = %s,
                        late_fee = %s,
                        remaining_balance = %s
                    WHERE rental_id = %s
                """, (
                    deposit_status,
                    return_amount,
                    total_deducted,
                    repair_cost,
                    damage_desc if damage_desc else None,
                    late_fee,
                    remaining_balance,
                    rental['rental_id']
                ))
                
                if return_amount > 0:
                    cursor.execute("""
                        INSERT INTO payments (rental_id, amount, payment_method, payment_date, notes, status)
                        VALUES (%s, %s, 'cash', CURDATE(), %s, 'completed')
                    """, (rental['rental_id'], return_amount, f"Hoàn trả tiền cọc - {rental['rental_id']}"))
                
                conn.commit()
                
                messagebox.showinfo("Thành công", 
                    f"✅ TRẢ XE THÀNH CÔNG!\n\n"
                    f"🚗 Xe: {rental['brand']} {rental['model']}\n"
                    f"💰 Tiền cọc: {format_currency(deposit_amount)} đ\n"
                    f"📉 Khấu trừ: {format_currency(total_deducted)} đ\n"
                    f"💰 Hoàn lại: {format_currency(return_amount)} đ"
                )
                
                dialog.destroy()
                self.refresh_table()
                if self.on_data_changed:
                    self.on_data_changed()
                    
            except Exception as err:
                messagebox.showerror("Lỗi", f"Lỗi: {err}")
                conn.rollback()
            finally:
                cursor.close()
                conn.close()
        
        tk.Button(btn_frame, text="✅ XÁC NHẬN TRẢ XE", bg='#27ae60', fg='white', 
                 font=('Arial', 12, 'bold'), padx=20, pady=10, cursor='hand2',
                 command=process_return).pack(fill='x', pady=5)
        
        tk.Button(btn_frame, text="❌ HỦY", bg='#e74c3c', fg='white', 
                 font=('Arial', 12, 'bold'), padx=20, pady=10, cursor='hand2',
                 command=dialog.destroy).pack(fill='x', pady=5)
        
        canvas.yview_moveto(0)
    
    def open_payment(self):
        if not self.current_rental_id:
            messagebox.showerror("Lỗi", "Vui lòng chọn hợp đồng cần thanh toán!")
            return
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT r.*, c.brand, c.model, c.price_per_day,
                       cu.name as customer_name
                FROM rentals r 
                JOIN cars c ON r.car_id = c.car_id 
                JOIN customers cu ON r.customer_id = cu.customer_id
                WHERE r.rental_id = %s
            """, (self.current_rental_id,))
            rental = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if not rental:
                messagebox.showerror("Lỗi", "Không tìm thấy hợp đồng!")
                return
            
            rent_date = self.safe_date_to_obj(rental['rent_date'])
            return_date = self.safe_date_to_obj(rental['return_date'])
            
            days = (return_date - rent_date).days
            rental_cost = days * float(rental['price_per_day'])
            
            total_paid = float(rental.get('total_paid', 0)) if rental.get('total_paid') else 0
            
            rental_data = {
                'rental_id': rental['rental_id'],
                'brand': rental['brand'],
                'model': rental['model'],
                'customer_name': rental['customer_name'],
                'rental_cost': rental_cost,
                'deposit': float(rental.get('deposit_amount', 0)) if rental.get('deposit_amount') else 0,
                'total_paid': total_paid
            }
            
            from views.payment_view import PaymentView
            PaymentView(self.parent, rental_data, self.refresh_table)
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi: {e}")
            import traceback
            traceback.print_exc()
    
    def create_search(self):
        search_frame = tk.Frame(self.parent, bg='white', relief='solid', bd=1)
        search_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(search_frame, text="Tìm kiếm:", font=('Arial', 10), bg='white').pack(side='left', padx=10, pady=8)
        self.search_entry = tk.Entry(search_frame, font=('Arial', 10), width=30)
        self.search_entry.pack(side='left', padx=5, pady=8)
        tk.Button(search_frame, text="🔍 TÌM", bg='#3498db', fg='white', font=('Arial', 9, 'bold'), 
                 command=self.search_rental).pack(side='left', padx=5, pady=8)
        tk.Button(search_frame, text="🔄 TẤT CẢ", bg='#95a5a6', fg='white', font=('Arial', 9, 'bold'), 
                 command=self.refresh_table).pack(side='left', padx=5, pady=8)
    
    def create_treeview(self):
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill='both', expand=True)
        
        # ✅ THÊM CỘT MỚI
        columns = ('ID HĐ', 'Ngày HĐ', 'ID Xe', 'ID KH', 'Ngày Thuê', 'Ngày Trả', 
                   'Tổng Tiền', 'Đã TT', 'Còn lại', 'Trạng thái cọc', 'Phí hỏng', 'Phí trễ')
        self.rentals_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        self.rentals_tree.heading('ID HĐ', text='Mã Hợp Đồng')
        self.rentals_tree.heading('Ngày HĐ', text='Ngày Hợp Đồng')
        self.rentals_tree.heading('ID Xe', text='Mã Xe')
        self.rentals_tree.heading('ID KH', text='Mã Khách Hàng')
        self.rentals_tree.heading('Ngày Thuê', text='Ngày Thuê')
        self.rentals_tree.heading('Ngày Trả', text='Ngày Trả')
        self.rentals_tree.heading('Tổng Tiền', text='Tổng Tiền (VNĐ)')
        self.rentals_tree.heading('Đã TT', text='Đã TT (VNĐ)')
        self.rentals_tree.heading('Còn lại', text='Còn lại (VNĐ)')
        self.rentals_tree.heading('Trạng thái cọc', text='Trạng thái cọc')
        self.rentals_tree.heading('Phí hỏng', text='Phí hỏng (VNĐ)')
        self.rentals_tree.heading('Phí trễ', text='Phí trễ (VNĐ)')
        
        self.rentals_tree.column('ID HĐ', width=120)
        self.rentals_tree.column('Ngày HĐ', width=100)
        self.rentals_tree.column('ID Xe', width=80)
        self.rentals_tree.column('ID KH', width=100)
        self.rentals_tree.column('Ngày Thuê', width=100)
        self.rentals_tree.column('Ngày Trả', width=100)
        self.rentals_tree.column('Tổng Tiền', width=120)
        self.rentals_tree.column('Đã TT', width=120)
        self.rentals_tree.column('Còn lại', width=120)
        self.rentals_tree.column('Trạng thái cọc', width=120)
        self.rentals_tree.column('Phí hỏng', width=100)
        self.rentals_tree.column('Phí trễ', width=100)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.rentals_tree.yview)
        self.rentals_tree.configure(yscrollcommand=scrollbar.set)
        self.rentals_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.rentals_tree.bind('<<TreeviewSelect>>', self.on_select)
    
    def on_select(self, event):
        selected = self.rentals_tree.selection()
        if selected:
            values = self.rentals_tree.item(selected[0])['values']
            self.current_rental_id = values[0]
            self.current_car_id = values[2]
            
            self.rental_id_entry.config(state='normal')
            self.rental_id_entry.delete(0, tk.END)
            self.rental_id_entry.insert(0, values[0])
            self.rental_id_entry.config(state='readonly')
            
            self.contract_date_entry.config(state='normal')
            self.contract_date_entry.delete(0, tk.END)
            self.contract_date_entry.insert(0, values[1] if values[1] else datetime.now().strftime("%Y-%m-%d"))
            self.contract_date_entry.config(state='readonly')
            
            car_id = values[2]
            if self.car_combo:
                for item in self.car_combo['values']:
                    if item.startswith(car_id):
                        self.car_combo.set(item)
                        break
            
            customer_code = values[3]
            if self.customer_combo:
                for item in self.customer_combo['values']:
                    if item.startswith(customer_code):
                        self.customer_combo.set(item)
                        break
            
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT deposit_amount, total_paid, total_cost, remaining_balance,
                       deposit_status, damage_cost, late_fee
                FROM rentals WHERE rental_id = %s
            """, (self.current_rental_id,))
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            self.deposit_entry.delete(0, tk.END)
            if result and result[0]:
                self.deposit_entry.insert(0, f"{float(result[0]):,.0f}")
            else:
                self.deposit_entry.insert(0, "0")
            
            if result:
                total_paid = float(result[1]) if result[1] else 0
                remaining = float(result[3]) if result[3] else 0
                
                self.paid_label.config(text=f"{format_currency(total_paid)} đ")
                self.remaining_label.config(text=f"{format_currency(remaining)} đ")
            
            try:
                if values[4] and values[4] != 'None':
                    rent_date = self.safe_date_to_obj(values[4])
                    self.rent_date_picker.set_date(rent_date)
                if values[5] and values[5] != 'None':
                    return_date = self.safe_date_to_obj(values[5])
                    self.return_date_picker.set_date(return_date)
            except Exception as e:
                print(f"Lỗi set date: {e}")
                self.rent_date_picker.set_date(datetime.now())
                self.return_date_picker.set_date(datetime.now())
            
            self.calculate_total()
    
    def add_rental(self):
        car_selected = self.car_combo.get() if self.car_combo else ""
        customer_selected = self.customer_combo.get() if self.customer_combo else ""
        contract_date = datetime.now().strftime("%Y-%m-%d")
        
        try:
            rent_date_obj = self.rent_date_picker.get_date() if self.rent_date_picker else None
            return_date_obj = self.return_date_picker.get_date() if self.return_date_picker else None
            
            if not rent_date_obj or not return_date_obj:
                messagebox.showerror("Lỗi", "Vui lòng chọn ngày thuê và ngày trả!")
                return
            
            rent_date = self.safe_date_to_obj(rent_date_obj)
            return_date = self.safe_date_to_obj(return_date_obj)
            
            if return_date <= rent_date:
                messagebox.showerror("Lỗi", "Ngày trả phải sau ngày thuê!")
                return
            
            days = (return_date - rent_date).days
            rent_date_str = rent_date.strftime("%Y-%m-%d")
            return_date_str = return_date.strftime("%Y-%m-%d")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi xử lý ngày: {e}")
            return
        
        if car_selected == "-- Chọn xe --" or customer_selected == "-- Chọn khách hàng --":
            messagebox.showerror("Lỗi", "Vui lòng chọn xe và khách hàng!")
            return
        
        car_id = car_selected.split(" - ")[0]
        customer_code = customer_selected.split(" - ")[0]
        customer_id = self.get_customer_id_by_code(customer_code)
        
        if not customer_id:
            messagebox.showerror("Lỗi", f"Khách hàng '{customer_code}' không tồn tại!")
            return
        
        deposit_str = self.deposit_entry.get().strip().replace(',', '')
        try:
            deposit_amount = float(deposit_str) if deposit_str else 0
        except:
            deposit_amount = 0
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT price_per_day, is_available FROM cars WHERE car_id = %s", (car_id,))
        car = cursor.fetchone()
        if not car:
            messagebox.showerror("Lỗi", f"Xe '{car_id}' không tồn tại!")
            cursor.close()
            conn.close()
            return
        if not car[1]:
            messagebox.showerror("Lỗi", f"Xe '{car_id}' đã được thuê!")
            cursor.close()
            conn.close()
            return
        
        total = days * float(car[0])
        rental_id = f"HD{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        try:
            cursor.execute("""
                INSERT INTO rentals (rental_id, contract_date, car_id, customer_id, rent_date, return_date, total_cost, deposit_amount, total_paid, remaining_balance)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 0, %s)
            """, (rental_id, contract_date, car_id, customer_id, rent_date_str, return_date_str, total, deposit_amount, total + deposit_amount))
            cursor.execute("UPDATE cars SET is_available = FALSE WHERE car_id = %s", (car_id,))
            conn.commit()
            messagebox.showinfo("Thành công", f"✅ Thêm hợp đồng thành công!\n📄 Mã: {rental_id}\n📅 Ngày HĐ: {contract_date}\n💰 Tiền: {total:,.0f} đ\n💰 Cọc: {deposit_amount:,.0f} đ")
            self.refresh_table()
            self.clear_entries()
            if self.on_data_changed:
                self.on_data_changed()
        except Exception as err:
            messagebox.showerror("Lỗi", f"Lỗi: {err}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()
    
    def update_rental(self):
        if not self.current_rental_id:
            messagebox.showerror("Lỗi", "Vui lòng chọn hợp đồng cần cập nhật!")
            return
        
        car_selected = self.car_combo.get() if self.car_combo else ""
        customer_selected = self.customer_combo.get() if self.customer_combo else ""
        
        try:
            rent_date_obj = self.rent_date_picker.get_date() if self.rent_date_picker else None
            return_date_obj = self.return_date_picker.get_date() if self.return_date_picker else None
            
            if not rent_date_obj or not return_date_obj:
                messagebox.showerror("Lỗi", "Vui lòng chọn ngày thuê và ngày trả!")
                return
            
            rent_date = self.safe_date_to_obj(rent_date_obj)
            return_date = self.safe_date_to_obj(return_date_obj)
            
            if return_date <= rent_date:
                messagebox.showerror("Lỗi", "Ngày trả phải sau ngày thuê!")
                return
            
            days = (return_date - rent_date).days
            rent_date_str = rent_date.strftime("%Y-%m-%d")
            return_date_str = return_date.strftime("%Y-%m-%d")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi xử lý ngày: {e}")
            return
        
        if car_selected == "-- Chọn xe --" or customer_selected == "-- Chọn khách hàng --":
            messagebox.showerror("Lỗi", "Vui lòng chọn xe và khách hàng!")
            return
        
        car_id = car_selected.split(" - ")[0]
        customer_code = customer_selected.split(" - ")[0]
        customer_id = self.get_customer_id_by_code(customer_code)
        
        if not customer_id:
            messagebox.showerror("Lỗi", f"Khách hàng '{customer_code}' không tồn tại!")
            return
        
        deposit_str = self.deposit_entry.get().strip().replace(',', '')
        try:
            new_deposit = float(deposit_str) if deposit_str else 0
        except:
            new_deposit = 0
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT price_per_day FROM cars WHERE car_id = %s", (car_id,))
        car = cursor.fetchone()
        if not car:
            messagebox.showerror("Lỗi", f"Xe '{car_id}' không tồn tại!")
            cursor.close()
            conn.close()
            return
        
        total = days * float(car[0])
        
        cursor.execute("SELECT total_paid FROM rentals WHERE rental_id = %s", (self.current_rental_id,))
        current = cursor.fetchone()
        total_paid = float(current[0]) if current and current[0] else 0
        
        remaining = total + new_deposit - total_paid
        
        try:
            cursor.execute("""
                UPDATE rentals 
                SET car_id=%s, customer_id=%s, rent_date=%s, return_date=%s, 
                    total_cost=%s, deposit_amount=%s, remaining_balance=%s
                WHERE rental_id=%s
            """, (car_id, customer_id, rent_date_str, return_date_str, total, new_deposit, remaining, self.current_rental_id))
            conn.commit()
            messagebox.showinfo("Thành công", "Cập nhật hợp đồng thành công!")
            self.refresh_table()
            self.clear_entries()
            if self.on_data_changed:
                self.on_data_changed()
        except Exception as err:
            messagebox.showerror("Lỗi", f"Lỗi: {err}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()
    
    def delete_rental(self):
        if not self.current_rental_id:
            messagebox.showerror("Lỗi", "Vui lòng chọn hợp đồng cần xóa!")
            return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT car_id FROM rentals WHERE rental_id = %s", (self.current_rental_id,))
        result = cursor.fetchone()
        car_id = result[0] if result else None
        cursor.close()
        conn.close()
        
        if not car_id:
            messagebox.showerror("Lỗi", "Không tìm thấy hợp đồng!")
            return
        
        if messagebox.askyesno("Xác nhận", f"Xóa hợp đồng {self.current_rental_id}?\nXe sẽ được trả lại trạng thái 'Có sẵn'"):
            conn = get_db_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("DELETE FROM payments WHERE rental_id = %s", (self.current_rental_id,))
                cursor.execute("DELETE FROM rentals WHERE rental_id = %s", (self.current_rental_id,))
                cursor.execute("UPDATE cars SET is_available = TRUE WHERE car_id = %s", (car_id,))
                conn.commit()
                messagebox.showinfo("Thành công", "✅ Đã xóa hợp đồng và trả xe về trạng thái 'Có sẵn'!")
                self.refresh_table()
                self.clear_entries()
                if self.on_data_changed:
                    self.on_data_changed()
            except Exception as err:
                messagebox.showerror("Lỗi", f"Không thể xóa hợp đồng: {err}")
                conn.rollback()
            finally:
                cursor.close()
                conn.close()
    
    def search_rental(self):
        keyword = self.search_entry.get().strip()
        if not keyword:
            self.refresh_table()
            return
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT r.*, c.brand, c.model, cu.name as customer_name
            FROM rentals r 
            JOIN cars c ON r.car_id = c.car_id 
            JOIN customers cu ON r.customer_id = cu.customer_id
            WHERE r.rental_id LIKE %s OR r.car_id LIKE %s OR r.customer_id LIKE %s
            ORDER BY r.rent_date DESC
        """, (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
        rentals = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for row in self.rentals_tree.get_children():
            self.rentals_tree.delete(row)
        
        for rental in rentals:
            customer_code = self.get_customer_code_by_id(rental['customer_id'])
            contract_date = rental.get('contract_date', rental.get('rent_date'))
            
            total_cost = float(rental['total_cost']) if rental['total_cost'] else 0
            total_paid = float(rental.get('total_paid', 0)) if rental.get('total_paid') else 0
            deposit = float(rental.get('deposit_amount', 0)) if rental.get('deposit_amount') else 0
            remaining = float(rental.get('remaining_balance', total_cost + deposit - total_paid)) if rental.get('remaining_balance') else (total_cost + deposit - total_paid)
            
            deposit_status = rental.get('deposit_status')
            if deposit_status == 'returned':
                status_text = "✅ Đã hoàn trả"
            elif deposit_status == 'deducted':
                status_text = "⚠️ Đã khấu trừ"
            else:
                status_text = "⏳ Chưa xử lý"
            
            damage_cost = float(rental.get('damage_cost', 0)) if rental.get('damage_cost') else 0
            late_fee = float(rental.get('late_fee', 0)) if rental.get('late_fee') else 0
            
            self.rentals_tree.insert('', 'end', values=(
                rental['rental_id'],
                contract_date,
                rental['car_id'],
                customer_code if customer_code else rental['customer_id'],
                rental['rent_date'],
                rental['return_date'],
                format_currency(total_cost),
                format_currency(total_paid),
                format_currency(remaining),
                status_text,
                format_currency(damage_cost),
                format_currency(late_fee)
            ))
    
    def refresh_table(self):
        for row in self.rentals_tree.get_children():
            self.rentals_tree.delete(row)
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT r.*, 
                   c.brand, c.model,
                   cu.name as customer_name
            FROM rentals r 
            JOIN cars c ON r.car_id = c.car_id 
            JOIN customers cu ON r.customer_id = cu.customer_id
            ORDER BY r.rent_date DESC
        """)
        rentals = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for rental in rentals:
            customer_code = self.get_customer_code_by_id(rental['customer_id'])
            contract_date = rental.get('contract_date', rental.get('rent_date'))
            
            total_cost = float(rental['total_cost']) if rental['total_cost'] else 0
            total_paid = float(rental.get('total_paid', 0)) if rental.get('total_paid') else 0
            deposit = float(rental.get('deposit_amount', 0)) if rental.get('deposit_amount') else 0
            remaining = float(rental.get('remaining_balance', total_cost + deposit - total_paid)) if rental.get('remaining_balance') else (total_cost + deposit - total_paid)
            
            deposit_status = rental.get('deposit_status')
            if deposit_status == 'returned':
                status_text = "✅ Đã hoàn trả"
            elif deposit_status == 'deducted':
                status_text = "⚠️ Đã khấu trừ"
            else:
                status_text = "⏳ Chưa xử lý"
            
            damage_cost = float(rental.get('damage_cost', 0)) if rental.get('damage_cost') else 0
            late_fee = float(rental.get('late_fee', 0)) if rental.get('late_fee') else 0
            
            self.rentals_tree.insert('', 'end', values=(
                rental['rental_id'],
                contract_date,
                rental['car_id'],
                customer_code if customer_code else rental['customer_id'],
                rental['rent_date'],
                rental['return_date'],
                format_currency(total_cost),
                format_currency(total_paid),
                format_currency(remaining),
                status_text,
                format_currency(damage_cost),
                format_currency(late_fee)
            ))
    
    def clear_entries(self):
        self.current_rental_id = None
        self.current_car_id = None
        
        self.rental_id_entry.config(state='normal')
        self.rental_id_entry.delete(0, tk.END)
        self.rental_id_entry.config(state='readonly')
        
        self.contract_date_entry.config(state='normal')
        self.contract_date_entry.delete(0, tk.END)
        self.contract_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.contract_date_entry.config(state='readonly')
        
        if self.car_combo:
            self.car_combo.set("-- Chọn xe --")
        if self.customer_combo:
            self.customer_combo.set("-- Chọn khách hàng --")
        
        if self.rent_date_picker:
            self.rent_date_picker.set_date(datetime.now())
        if self.return_date_picker:
            self.return_date_picker.set_date(datetime.now())
        
        self.total_label.config(text="0 đ")
        self.paid_label.config(text="0 đ")
        self.remaining_label.config(text="0 đ")
        self.deposit_entry.delete(0, tk.END)
        self.deposit_entry.insert(0, "0")