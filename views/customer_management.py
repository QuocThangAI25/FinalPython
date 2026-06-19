# views/customer_management.py
import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from database import get_db_connection
from config import COLORS

class CustomerManagementView:
    def __init__(self, parent, on_data_changed):
        self.parent = parent
        self.on_data_changed = on_data_changed
        self.customers_tree = None
        self.current_customer_id = None
        self.setup_ui()
    
    def setup_ui(self):
        tk.Label(
            self.parent,
            text="👤 QUẢN LÝ KHÁCH HÀNG",
            font=('Arial', 24, 'bold'),
            bg=COLORS['bg'],
            fg=COLORS['primary']
        ).pack(anchor='w', pady=(0, 20))
        
        self.create_form()
        self.create_treeview()
        self.refresh_table()
    
    def create_form(self):
        form_frame = tk.LabelFrame(self.parent, text="THÔNG TIN KHÁCH HÀNG", font=('Arial', 12, 'bold'), bg='white', padx=20, pady=15)
        form_frame.pack(fill='x', pady=(0, 15))
        
        # Row 1 - Mã KH và CCCD
        row1 = tk.Frame(form_frame, bg='white')
        row1.pack(fill='x', pady=5)
        
        # Mã KH (tự động, không cho nhập)
        tk.Label(row1, text="Mã KH:", font=('Arial', 10, 'bold'), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.cust_code_entry = tk.Entry(row1, font=('Arial', 10, 'bold'), width=15, state='readonly', fg='#3498db')
        self.cust_code_entry.pack(side='left', padx=5)
        tk.Label(row1, text="(Tự động)", font=('Arial', 8), bg='white', fg='gray').pack(side='left', padx=2)
        
        # CCCD
        tk.Label(row1, text="CCCD/CMND:", font=('Arial', 10, 'bold'), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.identity_entry = tk.Entry(row1, font=('Arial', 10), width=20)
        self.identity_entry.pack(side='left', padx=5)
        tk.Label(row1, text="(12 số)", font=('Arial', 8), bg='white', fg='gray').pack(side='left', padx=2)
        
        # Row 2 - Tên KH
        row2 = tk.Frame(form_frame, bg='white')
        row2.pack(fill='x', pady=5)
        
        tk.Label(row2, text="Tên KH:", font=('Arial', 10, 'bold'), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.cust_name_entry = tk.Entry(row2, font=('Arial', 10), width=40)
        self.cust_name_entry.pack(side='left', padx=5)
        
        # Row 3 - SĐT và Email
        row3 = tk.Frame(form_frame, bg='white')
        row3.pack(fill='x', pady=5)
        
        tk.Label(row3, text="SĐT:", font=('Arial', 10, 'bold'), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.cust_phone_entry = tk.Entry(row3, font=('Arial', 10), width=15)
        self.cust_phone_entry.pack(side='left', padx=5)
        
        tk.Label(row3, text="Email:", font=('Arial', 10, 'bold'), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.cust_email_entry = tk.Entry(row3, font=('Arial', 10), width=35)
        self.cust_email_entry.pack(side='left', padx=5)
        
        # Row 4 - Địa chỉ
        row4 = tk.Frame(form_frame, bg='white')
        row4.pack(fill='x', pady=5)
        
        tk.Label(row4, text="Địa chỉ:", font=('Arial', 10, 'bold'), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.cust_address_entry = tk.Entry(row4, font=('Arial', 10), width=60)
        self.cust_address_entry.pack(side='left', padx=5)
        
        # Row 5 - Bằng lái xe
        row5 = tk.Frame(form_frame, bg='white')
        row5.pack(fill='x', pady=5)
        
        tk.Label(row5, text="Bằng lái:", font=('Arial', 10, 'bold'), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.driver_license_entry = tk.Entry(row5, font=('Arial', 10), width=20)
        self.driver_license_entry.pack(side='left', padx=5)
        tk.Label(row5, text="(Số bằng lái xe)", font=('Arial', 8), bg='white', fg='gray').pack(side='left', padx=5)
        
        # Buttons & Search Row
        btn_frame = tk.Frame(form_frame, bg='white')
        btn_frame.pack(fill='x', pady=(15, 0))
        
        tk.Button(btn_frame, text="➕ THÊM KHÁCH HÀNG", bg='#27ae60', fg='white', font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.add_customer).pack(side='left', padx=5)
        tk.Button(btn_frame, text="✏️ CẬP NHẬT", bg='#f39c12', fg='white', font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.update_customer).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🗑️ XÓA", bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.delete_customer).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🔄 LÀM MỚI", bg='#95a5a6', fg='white', font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.refresh_table).pack(side='left', padx=5)
        
        # --- THÊM Ô TÌM KIẾM RIÊNG BIỆT Ở ĐÂY ---
        tk.Label(btn_frame, text=" |  Tìm kiếm:", font=('Arial', 10, 'bold'), bg='white', fg='#34495e').pack(side='left', padx=(10, 2))
        self.search_entry = tk.Entry(btn_frame, font=('Arial', 10), width=20, bg='#f8f9fa')
        self.search_entry.pack(side='left', padx=5, ipady=3)
        self.search_entry.bind("<Return>", lambda event: self.search_customer()) # Nhấn Enter để tìm luôn
        
        tk.Button(btn_frame, text="🔍 TÌM KIẾM", bg='#3498db', fg='white', font=('Arial', 10, 'bold'), padx=15, pady=5, command=self.search_customer).pack(side='left', padx=5)
    
    def create_treeview(self):
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill='both', expand=True)
        
        container = tk.Frame(tree_frame)
        container.pack(fill='both', expand=True)
        
        columns = ('Mã KH', 'CCCD', 'Tên', 'SĐT', 'Email', 'Địa chỉ', 'Bằng lái')
        self.customers_tree = ttk.Treeview(container, columns=columns, show='headings', height=18)
        
        self.customers_tree.heading('Mã KH', text='Mã KH')
        self.customers_tree.heading('CCCD', text='CCCD/CMND')
        self.customers_tree.heading('Tên', text='Tên Khách Hàng')
        self.customers_tree.heading('SĐT', text='SĐT')
        self.customers_tree.heading('Email', text='Email')
        self.customers_tree.heading('Địa chỉ', text='Địa chỉ')
        self.customers_tree.heading('Bằng lái', text='Bằng lái')
        
        self.customers_tree.column('Mã KH', width=80, anchor='center')
        self.customers_tree.column('CCCD', width=120, anchor='center')
        self.customers_tree.column('Tên', width=160)
        self.customers_tree.column('SĐT', width=100, anchor='center')
        self.customers_tree.column('Email', width=180)
        self.customers_tree.column('Địa chỉ', width=200)
        self.customers_tree.column('Bằng lái', width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=self.customers_tree.yview)
        self.customers_tree.configure(yscrollcommand=scrollbar.set)
        
        self.customers_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.customers_tree.bind('<<TreeviewSelect>>', self.on_select)
    
    def add_customer(self):
        identity = self.identity_entry.get().strip()
        name = self.cust_name_entry.get().strip()
        phone = self.cust_phone_entry.get().strip()
        email = self.cust_email_entry.get().strip()
        address = self.cust_address_entry.get().strip()
        driver_license = self.driver_license_entry.get().strip()
        
        if not name:
            messagebox.showerror("Lỗi", "Vui lòng nhập Tên khách hàng!")
            return
        if not phone:
            messagebox.showerror("Lỗi", "Vui lòng nhập Số điện thoại!")
            return
        
        if identity:
            if not identity.isdigit():
                messagebox.showerror("Lỗi", "CCCD chỉ được chứa số!")
                return
            if len(identity) not in [9, 12]:
                messagebox.showerror("Lỗi", "CCCD phải có 9 hoặc 12 số!")
                return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO customers (identity_number, name, phone, email, address, driver_license) 
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (identity if identity else None, name, phone, email if email else None, 
                  address if address else None, driver_license if driver_license else None))
            conn.commit()
            
            messagebox.showinfo("Thành công", f"✅ Thêm khách hàng thành công!\n\n👤 {name}\n📞 SĐT: {phone}")
            self.refresh_table()
            self.on_data_changed()
            self.clear_entries()
            
        except mysql.connector.Error as err:
            if err.errno == 1062:
                if 'identity_number' in str(err):
                    messagebox.showerror("Lỗi", f"CCCD '{identity}' đã tồn tại trong hệ thống!")
                else:
                    messagebox.showerror("Lỗi", "Dữ liệu bị trùng lặp!")
            else:
                messagebox.showerror("Lỗi", f"Lỗi: {err}")
        finally:
            cursor.close()
            conn.close()
    
    def update_customer(self):
        if not self.current_customer_id:
            messagebox.showerror("Lỗi", "Vui lòng chọn khách hàng cần cập nhật!")
            return
        
        identity = self.identity_entry.get().strip()
        name = self.cust_name_entry.get().strip()
        phone = self.cust_phone_entry.get().strip()
        email = self.cust_email_entry.get().strip()
        address = self.cust_address_entry.get().strip()
        driver_license = self.driver_license_entry.get().strip()
        
        if not name:
            messagebox.showerror("Lỗi", "Vui lòng nhập Tên khách hàng!")
            return
        if not phone:
            messagebox.showerror("Lỗi", "Vui lòng nhập Số điện thoại!")
            return
        
        if identity:
            if not identity.isdigit():
                messagebox.showerror("Lỗi", "CCCD chỉ được chứa số!")
                return
            if len(identity) not in [9, 12]:
                messagebox.showerror("Lỗi", "CCCD phải có 9 hoặc 12 số!")
                return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE customers 
                SET identity_number=%s, name=%s, phone=%s, email=%s, address=%s, driver_license=%s 
                WHERE customer_id=%s
            """, (identity if identity else None, name, phone, email if email else None, 
                  address if address else None, driver_license if driver_license else None, 
                  self.current_customer_id))
            conn.commit()
            messagebox.showinfo("Thành công", "Cập nhật khách hàng thành công!")
            self.refresh_table()
            self.on_data_changed()
            self.clear_entries()
        except mysql.connector.Error as err:
            if err.errno == 1062:
                messagebox.showerror("Lỗi", f"CCCD '{identity}' đã tồn tại trong hệ thống!")
            else:
                messagebox.showerror("Lỗi", f"Lỗi: {err}")
        finally:
            cursor.close()
            conn.close()
    
    def delete_customer(self):
        if not self.current_customer_id:
            messagebox.showerror("Lỗi", "Vui lòng chọn khách hàng cần xóa!")
            return
        
        customer_code = self.cust_code_entry.get()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM rentals WHERE customer_id=%s", (self.current_customer_id,))
        count = cursor.fetchone()[0]
        cursor.close()
        
        if count > 0:
            messagebox.showerror("Lỗi", f"Khách hàng '{customer_code}' đang có hợp đồng thuê, không thể xóa!")
            conn.close()
            return
        
        if messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa khách hàng {customer_code}?"):
            try:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM customers WHERE customer_id=%s", (self.current_customer_id,))
                conn.commit()
                messagebox.showinfo("Thành công", "Xóa khách hàng thành công!")
                self.refresh_table()
                self.on_data_changed()
                self.clear_entries()
            except Exception as err:
                messagebox.showerror("Lỗi", f"Lỗi: {err}")
            finally:
                cursor.close()
                conn.close()
    
    # --- TỐI ƯU HÀM TÌM KIẾM THEO Ô NHẬP MỚI ---
    def search_customer(self):
        keyword = self.search_entry.get().strip()
        if not keyword:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập từ khóa tìm kiếm!")
            return
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM customers 
            WHERE name LIKE %s 
               OR identity_number LIKE %s 
               OR phone LIKE %s 
               OR email LIKE %s
               OR customer_code LIKE %s
            ORDER BY customer_id
        """, (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
        customers = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for row in self.customers_tree.get_children():
            self.customers_tree.delete(row)
        
        if not customers:
            messagebox.showinfo("Thông báo", "Không tìm thấy khách hàng nào khớp với từ khóa!")
            return
            
        for cust in customers:
            self.customers_tree.insert('', 'end', values=(
                cust['customer_code'],
                cust['identity_number'] if cust['identity_number'] else 'Chưa có',
                cust['name'],
                cust['phone'],
                cust['email'] if cust['email'] else 'Chưa có',
                cust['address'] if cust['address'] else 'Chưa có',
                cust['driver_license'] if cust['driver_license'] else 'Chưa có'
            ))
    
    def refresh_table(self):
        for row in self.customers_tree.get_children():
            self.customers_tree.delete(row)
            
        # Xóa luôn từ khóa trong ô tìm kiếm khi làm mới
        if hasattr(self, 'search_entry'):
            self.search_entry.delete(0, tk.END)
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers ORDER BY customer_id")
        customers = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for cust in customers:
            self.customers_tree.insert('', 'end', values=(
                cust['customer_code'],
                cust['identity_number'] if cust['identity_number'] else 'Chưa có',
                cust['name'],
                cust['phone'],
                cust['email'] if cust['email'] else 'Chưa có',
                cust['address'] if cust['address'] else 'Chưa có',
                cust['driver_license'] if cust['driver_license'] else 'Chưa có'
            ))
    
    def on_select(self, event):
        selected = self.customers_tree.selection()
        if selected:
            values = self.customers_tree.item(selected[0])['values']
            
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT customer_id FROM customers WHERE customer_code=%s", (values[0],))
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if result:
                self.current_customer_id = result[0]
            
            self.cust_code_entry.config(state='normal')
            self.cust_code_entry.delete(0, tk.END)
            self.cust_code_entry.insert(0, values[0])
            self.cust_code_entry.config(state='readonly')
            
            self.identity_entry.delete(0, tk.END)
            if values[1] != 'Chưa có':
                self.identity_entry.insert(0, values[1])
            
            self.cust_name_entry.delete(0, tk.END)
            self.cust_name_entry.insert(0, values[2])
            
            self.cust_phone_entry.delete(0, tk.END)
            self.cust_phone_entry.insert(0, values[3])
            
            self.cust_email_entry.delete(0, tk.END)
            if values[4] != 'Chưa có':
                self.cust_email_entry.insert(0, values[4])
            
            self.cust_address_entry.delete(0, tk.END)
            if values[5] != 'Chưa có':
                self.cust_address_entry.insert(0, values[5])
            
            self.driver_license_entry.delete(0, tk.END)
            if values[6] != 'Chưa có':
                self.driver_license_entry.insert(0, values[6])
    
    def clear_entries(self):
        self.current_customer_id = None
        self.cust_code_entry.config(state='normal')
        self.cust_code_entry.delete(0, tk.END)
        self.cust_code_entry.config(state='readonly')
        self.identity_entry.delete(0, tk.END)
        self.cust_name_entry.delete(0, tk.END)
        self.cust_phone_entry.delete(0, tk.END)
        self.cust_email_entry.delete(0, tk.END)
        self.cust_address_entry.delete(0, tk.END)
        self.driver_license_entry.delete(0, tk.END)