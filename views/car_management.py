import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import mysql.connector
import re
import os
from datetime import datetime
from database import get_db_connection
from utils.helpers import validate_car_data, format_currency, clear_image_cache
from config import COLORS
from PIL import Image, ImageTk


class CarManagementView:
    def __init__(self, parent, on_data_changed):
        self.parent = parent
        self.on_data_changed = on_data_changed
        self.cars_tree = None
        self.image_preview_label = None
        self.setup_ui()
        self.refresh_table()
        self.generate_car_id()
    
    def setup_ui(self):
        tk.Label(
            self.parent,
            text="🚗 QUẢN LÝ XE",
            font=('Arial', 24, 'bold'),
            bg=COLORS['bg'],
            fg=COLORS['primary']
        ).pack(anchor='w', pady=(0, 20))
        
        self.create_form()
        self.create_search()
        self.create_treeview()
        self.refresh_table()
        self.generate_car_id()
    
    def generate_car_id(self):
        """Tạo ID xe tự động: XE001, XE002, XE003, ..."""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # ✅ LẤY ID LỚN NHẤT THEO SỐ
        cursor.execute("SELECT car_id FROM cars ORDER BY CAST(SUBSTRING(car_id, 3) AS UNSIGNED) DESC LIMIT 1")
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if result and result[0]:
            last_id = result[0]
            match = re.search(r'\d+', last_id)
            if match:
                num = int(match.group())
                new_num = num + 1
                new_id = f"XE{new_num:03d}"
            else:
                new_id = "XE001"
        else:
            new_id = "XE001"
        
        self.car_id_entry.config(state='normal')
        self.car_id_entry.delete(0, tk.END)
        self.car_id_entry.insert(0, new_id)
        self.car_id_entry.config(state='readonly')
        
        print(f"✅ ID mới: {new_id}")
        return new_id
    
    def create_form(self):
        form_frame = tk.LabelFrame(self.parent, text="THÔNG TIN XE", font=('Arial', 12, 'bold'), bg='white', padx=15, pady=15)
        form_frame.pack(fill='x', pady=(0, 15))
        
        # Row 1
        row1 = tk.Frame(form_frame, bg='white')
        row1.pack(fill='x', pady=5)
        
        tk.Label(row1, text="ID Xe:", font=('Arial', 10, 'bold'), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.car_id_entry = tk.Entry(row1, font=('Arial', 10), width=15, state='readonly')
        self.car_id_entry.pack(side='left', padx=5)
        tk.Label(row1, text="(Tự động)", font=('Arial', 8), bg='white', fg='gray').pack(side='left', padx=2)
        
        tk.Label(row1, text="Biển số:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.license_plate_entry = tk.Entry(row1, font=('Arial', 10), width=15)
        self.license_plate_entry.pack(side='left', padx=5)
        
        tk.Label(row1, text="Hãng Xe:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.car_brand_entry = tk.Entry(row1, font=('Arial', 10), width=20)
        self.car_brand_entry.pack(side='left', padx=5)
        
        # Row 2
        row2 = tk.Frame(form_frame, bg='white')
        row2.pack(fill='x', pady=5)
        
        tk.Label(row2, text="Model:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.car_model_entry = tk.Entry(row2, font=('Arial', 10), width=20)
        self.car_model_entry.pack(side='left', padx=5)
        
        tk.Label(row2, text="Năm SX:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.car_year_entry = tk.Entry(row2, font=('Arial', 10), width=10)
        self.car_year_entry.pack(side='left', padx=5)
        
        tk.Label(row2, text="Giá/Ngày:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.car_price_entry = tk.Entry(row2, font=('Arial', 10), width=15)
        self.car_price_entry.pack(side='left', padx=5)
        
        # Row 3 - URL Ảnh
        row3 = tk.Frame(form_frame, bg='white')
        row3.pack(fill='x', pady=5)
        
        tk.Label(row3, text="URL Ảnh:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.car_image_url_entry = tk.Entry(row3, font=('Arial', 10), width=30)
        self.car_image_url_entry.pack(side='left', padx=5)
        
        tk.Button(row3, text="📁 Chọn ảnh", bg='#3498db', fg='white', 
                  font=('Arial', 9, 'bold'), cursor='hand2',
                  command=self.choose_image).pack(side='left', padx=2)
        
        tk.Label(row3, text="(URL hoặc chọn ảnh từ máy)", font=('Arial', 8), bg='white', fg='gray').pack(side='left', padx=5)
        
        # Row 4 - Preview ảnh
        row4 = tk.Frame(form_frame, bg='white')
        row4.pack(fill='x', pady=5)
        
        tk.Label(row4, text="Xem trước:", font=('Arial', 10), bg='white', width=10, anchor='e').pack(side='left', padx=5)
        self.preview_frame = tk.Frame(row4, bg='#f0f0f0', relief='solid', bd=1, width=150, height=100)
        self.preview_frame.pack(side='left', padx=5)
        self.preview_frame.pack_propagate(False)
        
        self.preview_label = tk.Label(self.preview_frame, text="Chưa có ảnh", bg='#f0f0f0', fg='#999', font=('Arial', 9))
        self.preview_label.pack(expand=True, fill='both')
        
        # Buttons
        btn_frame = tk.Frame(form_frame, bg='white')
        btn_frame.pack(fill='x', pady=(10, 0))
        
        tk.Button(btn_frame, text="➕ THÊM XE", bg='#27ae60', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.add_car).pack(side='left', padx=5)
        tk.Button(btn_frame, text="✏️ CẬP NHẬT", bg='#f39c12', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.update_car).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🗑️ XÓA XE", bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.delete_car).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🔄 LÀM MỚI", bg='#95a5a6', fg='white', font=('Arial', 10, 'bold'), padx=15, command=self.clear_entries).pack(side='left', padx=5)
    
    def choose_image(self):
        """Chọn ảnh từ máy tính"""
        file_path = filedialog.askopenfilename(
            title="Chọn ảnh xe",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.webp"),
                ("PNG files", "*.png"),
                ("JPG files", "*.jpg *.jpeg"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.car_image_url_entry.delete(0, tk.END)
            self.car_image_url_entry.insert(0, file_path)
            self.show_image_preview(file_path)
    
    def show_image_preview(self, image_path):
        """Hiển thị ảnh preview"""
        try:
            img = Image.open(image_path)
            img.thumbnail((150, 100), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            self.preview_label.config(image=photo, text='')
            self.preview_label.image = photo
        except Exception as e:
            self.preview_label.config(text="❌ Không thể tải ảnh", image='')
            print(f"Lỗi preview ảnh: {e}")
    
    def clear_preview(self):
        """Xóa ảnh preview"""
        self.preview_label.config(text="Chưa có ảnh", image='')
        self.preview_label.image = None
    
    def create_search(self):
        """Tạo thanh tìm kiếm"""
        search_frame = tk.Frame(self.parent, bg='white', relief='solid', bd=1)
        search_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(search_frame, text="🔍 Tìm kiếm:", font=('Arial', 10, 'bold'), bg='white').pack(side='left', padx=10, pady=8)
        
        self.search_entry = tk.Entry(search_frame, font=('Arial', 10), width=30)
        self.search_entry.pack(side='left', padx=5, pady=8)
        
        tk.Button(search_frame, text="🔍 TÌM", bg='#3498db', fg='white', font=('Arial', 9, 'bold'), 
                 padx=15, command=self.search_car).pack(side='left', padx=5, pady=8)
        
        tk.Button(search_frame, text="🔄 HIỂN THỊ TẤT CẢ", bg='#95a5a6', fg='white', font=('Arial', 9, 'bold'), 
                 padx=15, command=self.refresh_table).pack(side='left', padx=5, pady=8)
        
        self.search_entry.bind('<Return>', lambda event: self.search_car())
    
    def create_treeview(self):
        tree_frame = tk.Frame(self.parent)
        tree_frame.pack(fill='both', expand=True)
        
        columns = ('ID', 'Biển số', 'Hãng', 'Model', 'Năm', 'Giá/Ngày', 'Trạng Thái')
        self.cars_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=18)
        
        self.cars_tree.heading('ID', text='ID Xe')
        self.cars_tree.heading('Biển số', text='Biển số')
        self.cars_tree.heading('Hãng', text='Hãng Xe')
        self.cars_tree.heading('Model', text='Model')
        self.cars_tree.heading('Năm', text='Năm SX')
        self.cars_tree.heading('Giá/Ngày', text='Giá/Ngày')
        self.cars_tree.heading('Trạng Thái', text='Trạng Thái')
        
        self.cars_tree.column('ID', width=80)
        self.cars_tree.column('Biển số', width=120)
        self.cars_tree.column('Hãng', width=100)
        self.cars_tree.column('Model', width=120)
        self.cars_tree.column('Năm', width=70)
        self.cars_tree.column('Giá/Ngày', width=120)
        self.cars_tree.column('Trạng Thái', width=100)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.cars_tree.yview)
        self.cars_tree.configure(yscrollcommand=scrollbar.set)
        self.cars_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.cars_tree.bind('<<TreeviewSelect>>', self.on_select)
    
    def add_car(self):
        car_id = self.car_id_entry.get().strip()
        license_plate = self.license_plate_entry.get().strip()
        brand = self.car_brand_entry.get().strip()
        model = self.car_model_entry.get().strip()
        year = self.car_year_entry.get().strip()
        price = self.car_price_entry.get().strip().replace(',', '')
        image_url = self.car_image_url_entry.get().strip()
        
        # ✅ NẾU KHÔNG CÓ ID, TỰ TẠO
        if not car_id:
            car_id = self.generate_car_id()
        
        if not all([brand, model, year, price]):
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin (Hãng, Model, Năm, Giá)!")
            return
        
        try:
            year_int = int(year)
            price_float = float(price)
            if price_float <= 0:
                messagebox.showerror("Lỗi", "Giá thuê phải lớn hơn 0!")
                return
        except ValueError:
            messagebox.showerror("Lỗi", "Năm phải là số, giá phải là số!")
            return
        
        url_to_save = image_url if image_url else None
        license_to_save = license_plate if license_plate else None
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO cars (car_id, license_plate, brand, model, year, price_per_day, is_available, image_url) VALUES (%s, %s, %s, %s, %s, %s, TRUE, %s)",
                (car_id, license_to_save, brand, model, year_int, price_float, url_to_save)
            )
            conn.commit()
            
            # ✅ XÓA CACHE
            clear_image_cache(car_id)
            
            messagebox.showinfo("Thành công", f"✅ Thêm xe thành công!\n\n🚗 {brand} {model}\n🔢 ID: {car_id}\n🔢 Biển số: {license_to_save if license_to_save else 'Chưa nhập'}\n📅 Năm: {year_int}\n💰 Giá: {price_float:,.0f} đ/ngày")
            self.refresh_table()
            self.on_data_changed()
            self.clear_entries()
            self.generate_car_id()
        except mysql.connector.Error as err:
            if err.errno == 1062:
                messagebox.showerror("Lỗi", f"ID xe '{car_id}' đã tồn tại! Đang tạo ID mới...")
                self.generate_car_id()
            else:
                messagebox.showerror("Lỗi", f"Lỗi: {err}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()
    
    def update_car(self):
        selected = self.cars_tree.selection()
        if not selected:
            messagebox.showerror("Lỗi", "Vui lòng chọn xe cần cập nhật!")
            return
        
        car_id = self.car_id_entry.get().strip()
        license_plate = self.license_plate_entry.get().strip()
        brand = self.car_brand_entry.get().strip()
        model = self.car_model_entry.get().strip()
        year = self.car_year_entry.get().strip()
        price = self.car_price_entry.get().strip().replace(',', '')
        image_url = self.car_image_url_entry.get().strip()
        
        if not all([brand, model, year, price]):
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ thông tin (Hãng, Model, Năm, Giá)!")
            return
        
        try:
            year_int = int(year)
            price_float = float(price)
            if price_float <= 0:
                messagebox.showerror("Lỗi", "Giá thuê phải lớn hơn 0!")
                return
        except ValueError:
            messagebox.showerror("Lỗi", "Năm phải là số, giá phải là số!")
            return
        
        # ✅ XÓA CACHE CŨ
        clear_image_cache(car_id)
        
        url_to_save = image_url if image_url else None
        license_to_save = license_plate if license_plate else None
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE cars SET license_plate=%s, brand=%s, model=%s, year=%s, price_per_day=%s, image_url=%s WHERE car_id=%s",
                (license_to_save, brand, model, year_int, price_float, url_to_save, car_id)
            )
            conn.commit()
            messagebox.showinfo("Thành công", f"✅ Cập nhật xe thành công!\n\n🚗 {brand} {model}\n🔢 Biển số: {license_to_save if license_to_save else 'Chưa nhập'}")
            self.refresh_table()
            self.on_data_changed()
            self.clear_entries()
            self.generate_car_id()
        except Exception as err:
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
        
        if count > 0:
            messagebox.showerror("Lỗi", f"Xe '{car_id}' đang có hợp đồng, không thể xóa!")
            conn.close()
            return
        
        if messagebox.askyesno("Xác nhận", f"Xóa xe {car_id}?"):
            clear_image_cache(car_id)
            try:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM cars WHERE car_id=%s", (car_id,))
                conn.commit()
                messagebox.showinfo("Thành công", "Xóa xe thành công!")
                self.refresh_table()
                self.on_data_changed()
                self.clear_entries()
                self.generate_car_id()
            except Exception as err:
                messagebox.showerror("Lỗi", f"Lỗi: {err}")
            finally:
                cursor.close()
                conn.close()
    
    def search_car(self):
        """Tìm kiếm xe theo từ khóa"""
        keyword = self.search_entry.get().strip()
        if not keyword:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập từ khóa tìm kiếm!")
            return
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """SELECT * FROM cars 
               WHERE car_id LIKE %s 
               OR license_plate LIKE %s 
               OR brand LIKE %s 
               OR model LIKE %s
               ORDER BY car_id""",
            (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')
        )
        cars = cursor.fetchall()
        cursor.close()
        conn.close()
        
        for row in self.cars_tree.get_children():
            self.cars_tree.delete(row)
        
        if not cars:
            messagebox.showinfo("Thông báo", f"Không tìm thấy xe nào với từ khóa '{keyword}'!")
            return
        
        for car in cars:
            status = "Có sẵn" if car['is_available'] else "Đã thuê"
            license_text = car['license_plate'] if car['license_plate'] else 'Chưa có'
            self.cars_tree.insert('', 'end', values=(
                car['car_id'], license_text, car['brand'], car['model'],
                car['year'], format_currency(car['price_per_day']), status
            ))
        
        messagebox.showinfo("Kết quả", f"🔍 Tìm thấy {len(cars)} xe với từ khóa '{keyword}'!")
    
    def refresh_table(self):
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
            license_text = car['license_plate'] if car['license_plate'] else 'Chưa có'
            self.cars_tree.insert('', 'end', values=(
                car['car_id'], license_text, car['brand'], car['model'],
                car['year'], format_currency(car['price_per_day']), status
            ))
        
        self.search_entry.delete(0, tk.END)
    
    def on_select(self, event):
        selected = self.cars_tree.selection()
        if selected:
            values = self.cars_tree.item(selected[0])['values']
            self.car_id_entry.config(state='normal')
            self.car_id_entry.delete(0, tk.END)
            self.car_id_entry.insert(0, values[0])
            self.car_id_entry.config(state='readonly')
            
            self.license_plate_entry.delete(0, tk.END)
            if values[1] != 'Chưa có':
                self.license_plate_entry.insert(0, values[1])
            
            self.car_brand_entry.delete(0, tk.END)
            self.car_brand_entry.insert(0, values[2])
            
            self.car_model_entry.delete(0, tk.END)
            self.car_model_entry.insert(0, values[3])
            
            self.car_year_entry.delete(0, tk.END)
            self.car_year_entry.insert(0, values[4])
            
            price = values[5].replace(',', '')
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
                self.show_image_preview(result[0])
            else:
                self.clear_preview()
    
    def clear_entries(self):
        self.car_id_entry.config(state='normal')
        self.car_id_entry.delete(0, tk.END)
        self.car_id_entry.config(state='readonly')
        self.generate_car_id()
        
        self.license_plate_entry.delete(0, tk.END)
        self.car_brand_entry.delete(0, tk.END)
        self.car_model_entry.delete(0, tk.END)
        self.car_year_entry.delete(0, tk.END)
        self.car_price_entry.delete(0, tk.END)
        self.car_image_url_entry.delete(0, tk.END)
        self.search_entry.delete(0, tk.END)
        self.clear_preview()
        self.refresh_table()