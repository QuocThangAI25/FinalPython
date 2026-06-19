# views/payment_view.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import os
import urllib.request
import urllib.parse
from io import BytesIO
from PIL import Image, ImageTk
from database import get_db_connection
from utils.helpers import format_currency
from utils.invoice_pdf import generate_invoice_pdf


class PaymentView:
    def __init__(self, parent, rental_data, on_payment_success=None):
        self.parent = parent
        self.rental_data = rental_data
        self.on_payment_success = on_payment_success
        self.dialog = None
        self.qr_image_tk = None
        self.setup_ui()
    
    def setup_ui(self):
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("📜 HÓA ĐƠN THANH TOÁN CHI TIẾT & QR CODE")
        self.dialog.geometry("540x760")
        self.dialog.configure(bg='#f4f6f9')
        self.dialog.resizable(False, False)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (540 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (760 // 2)
        self.dialog.geometry(f'+{x}+{y}')
        
        # --- TIÊU ĐỀ HÓA ĐƠN ---
        header_frame = tk.Frame(self.dialog, bg='#2c3e50', pady=12)
        header_frame.pack(fill='x')
        tk.Label(header_frame, text="PHIẾU THU KIÊM HÓA ĐƠN", 
                 font=('Arial', 15, 'bold'), bg='#2c3e50', fg='white').pack()
        
        current_date = datetime.now().strftime('%d/%m/%Y')
        tk.Label(header_frame, text=f"Ngày lập: {current_date}", 
                 font=('Arial', 9, 'italic'), bg='#2c3e50', fg='#bdc3c7').pack()

        # --- 1. THÔNG TIN ĐỐI TÁC & HỢP ĐỒNG ---
        info_frame = tk.LabelFrame(self.dialog, text="THÔNG TIN KHÁCH HÀNG & HỢP ĐỒNG", 
                                   font=('Arial', 10, 'bold'), bg='white', padx=15, pady=6)
        info_frame.pack(fill='x', padx=20, pady=8)
        
        self.create_info_row(info_frame, "📄 Mã hợp đồng:", self.rental_data['rental_id'])
        self.create_info_row(info_frame, "👤 Khách hàng:", self.rental_data['customer_name'])
        self.create_info_row(info_frame, "🚗 Phương tiện:", f"{self.rental_data['brand']} {self.rental_data['model']}")
        
        # --- 2. CHI TIẾT CÁC KHOẢN CHI PHÍ ---
        detail_frame = tk.LabelFrame(self.dialog, text="CHI TIẾT DỊCH VỤ", 
                                    font=('Arial', 10, 'bold'), bg='white', padx=15, pady=6)
        detail_frame.pack(fill='x', padx=20, pady=5)
        
        # Lấy số tiền đã thanh toán từ database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT total_paid FROM rentals WHERE rental_id = %s", (self.rental_data['rental_id'],))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        total_paid = float(result[0]) if result and result[0] else 0
        
        rental_cost = float(self.rental_data['rental_cost']) if self.rental_data['rental_cost'] else 0
        deposit = float(self.rental_data['deposit']) if self.rental_data['deposit'] else 0
        
        total_amount = rental_cost + deposit
        remaining_amount = total_amount - total_paid
        
        self.total_amount = remaining_amount
        self.invoice_data = {
            'rental_id': self.rental_data['rental_id'],
            'customer_name': self.rental_data['customer_name'],
            'brand': self.rental_data['brand'],
            'model': self.rental_data['model'],
            'rental_cost': rental_cost,
            'deposit': deposit,
            'total_paid': total_paid,
            'remaining_amount': remaining_amount,
            'total_amount': total_amount
        }
        
        self.create_info_row(detail_frame, "💰 Tiền thuê xe:", f"{format_currency(rental_cost)} đ")
        self.create_info_row(detail_frame, "🔒 Tiền đặt cọc:", f"{format_currency(deposit)} đ")
        self.create_info_row(detail_frame, "💵 Đã thanh toán:", f"{format_currency(total_paid)} đ")
        
        div = tk.Frame(detail_frame, bg='#bdc3c7', height=1)
        div.pack(fill='x', pady=6)
        
        total_row = tk.Frame(detail_frame, bg='white')
        total_row.pack(fill='x', pady=2)
        tk.Label(total_row, text="💵 SỐ TIỀN CÒN LẠI:", font=('Arial', 10, 'bold'), bg='white', fg='#e74c3c').pack(side='left')
        tk.Label(total_row, text=f"{format_currency(self.total_amount)} đ", font=('Arial', 12, 'bold'), bg='white', fg='#e74c3c').pack(side='right')

        # --- 3. PHƯƠNG THỨC THANH TOÁN ---
        method_frame = tk.LabelFrame(self.dialog, text="HÌNH THỨC THANH TOÁN", font=('Arial', 10, 'bold'), bg='white', padx=15, pady=5)
        method_frame.pack(fill='x', padx=20, pady=5)
        
        self.payment_method_var = tk.StringVar(value="cash")
        
        radio_frame = tk.Frame(method_frame, bg='white')
        radio_frame.pack(pady=2)
        
        tk.Radiobutton(radio_frame, text="💵 Tiền mặt", variable=self.payment_method_var, 
                       value="cash", bg='white', font=('Arial', 10, 'bold'), 
                       command=self.update_dynamic_inputs).pack(side='left', padx=30)
                       
        tk.Radiobutton(radio_frame, text="🏦 Chuyển khoản QR", variable=self.payment_method_var, 
                       value="transfer", bg='white', font=('Arial', 10, 'bold'), 
                       command=self.update_dynamic_inputs).pack(side='left', padx=30)

        # --- 4. VÙNG HIỂN THỊ ĐỘNG ---
        self.dynamic_frame = tk.Frame(self.dialog, bg='#f4f6f9')
        self.dynamic_frame.pack(fill='both', expand=True, padx=20, pady=5)
        
        self.qr_label_title = tk.Label(self.dynamic_frame, text="📸 Quét mã QR dưới đây để chuyển khoản nhanh:", font=('Arial', 9, 'bold'), bg='#f4f6f9', fg='#2980b9')
        self.qr_canvas = tk.Label(self.dynamic_frame, bg='white', relief='solid', bd=1)
        
        self.ref_label = tk.Label(self.dynamic_frame, text="📌 Mã giao dịch ngân hàng (Sau khi quét thành công):", font=('Arial', 9, 'bold'), bg='#f4f6f9')
        self.reference_entry = tk.Entry(self.dynamic_frame, font=('Arial', 10), relief='solid', bd=1)
        
        self.notes_label = tk.Label(self.dynamic_frame, text="📝 Ghi chú hóa đơn:", font=('Arial', 9, 'bold'), bg='#f4f6f9')
        self.notes_entry = tk.Entry(self.dynamic_frame, font=('Arial', 10), relief='solid', bd=1)
        
        self.update_dynamic_inputs()

        # --- 5. NÚT ĐIỀU KHIỂN CỐ ĐỊNH Ở ĐÁY ---
        btn_frame = tk.Frame(self.dialog, bg='#f4f6f9')
        btn_frame.pack(side='bottom', fill='x', padx=20, pady=10)
        
        tk.Button(btn_frame, text="✅ XÁC NHẬN HOÀN THÀNH", bg='#27ae60', fg='white', 
                 font=('Arial', 11, 'bold'), pady=8, cursor='hand2', relief='flat',
                 command=self.process_payment).pack(fill='x', pady=2)
        
        tk.Button(btn_frame, text="🖨️ XUẤT & IN HÓA ĐƠN ĐÍNH KÈM", bg='#2980b9', fg='white', 
                 font=('Arial', 11, 'bold'), pady=6, cursor='hand2', relief='flat',
                 command=self.print_invoice_file).pack(fill='x', pady=2)
        
        tk.Button(btn_frame, text="❌ ĐÓNG", bg='#95a5a6', fg='white', 
                 font=('Arial', 10, 'bold'), pady=4, cursor='hand2', relief='flat',
                 command=self.dialog.destroy).pack(fill='x', pady=2)

    def create_info_row(self, frame, label_text, value_text):
        row = tk.Frame(frame, bg='white')
        row.pack(fill='x', pady=2)
        tk.Label(row, text=label_text, font=('Arial', 10), bg='white', fg='#7f8c8d').pack(side='left')
        tk.Label(row, text=value_text, font=('Arial', 10, 'bold'), bg='white', fg='#2c3e50').pack(side='right')

    def update_dynamic_inputs(self):
        method = self.payment_method_var.get()
        
        for widget in self.dynamic_frame.winfo_children():
            widget.pack_forget()
            
        if method == "transfer":
            self.qr_label_title.pack(anchor='w', pady=(2, 2))
            self.qr_canvas.pack(pady=2)
            
            bank_id = "MB"            
            account_no = "123456789"  
            template = "compact"      
            description = f"Thanh toan HD {self.rental_data['rental_id']}"
            description_encoded = urllib.parse.quote(description)
            
            qr_url = f"https://img.vietqr.io/image/{bank_id}-{account_no}-{template}.png?amount={self.total_amount}&addInfo={description_encoded}"
            
            try:
                req = urllib.request.Request(
                    qr_url, 
                    headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
                )
                with urllib.request.urlopen(req) as response:
                    qr_data = response.read()
                
                img = Image.open(BytesIO(qr_data))
                img = img.resize((150, 150), Image.Resampling.LANCZOS)
                self.qr_image_tk = ImageTk.PhotoImage(img)
                self.qr_canvas.config(image=self.qr_image_tk, text="")
            except Exception as e:
                self.qr_canvas.config(text="⚠️ Không thể tải mã QR (Kiểm tra kết nối mạng)", font=('Arial', 9), fg='red', image='')
            
            self.ref_label.pack(anchor='w', pady=(4, 2))
            self.reference_entry.pack(fill='x', pady=2)
            
        self.notes_label.pack(anchor='w', pady=(4, 2))
        self.notes_entry.pack(fill='x', pady=2)

    def print_invoice_file(self):
        """Xuất hóa đơn PDF"""
        try:
            method = self.payment_method_var.get()
            method_str = "Chuyển khoản mã QR (VietQR)" if method == "transfer" else "Tiền mặt (Cash)"
            ref_num = self.reference_entry.get().strip() if method == 'transfer' else "N/A"
            notes = self.notes_entry.get().strip() or "Không có"
            
            # Mở hộp thoại chọn nơi lưu
            default_filename = f"HoaDon_{self.rental_data['rental_id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                initialfile=default_filename,
                title="Chọn nơi lưu hóa đơn PDF"
            )
            
            if not file_path:
                return
            
            # Dữ liệu hóa đơn
            invoice_data = {
                'rental_id': self.invoice_data['rental_id'],
                'customer_name': self.invoice_data['customer_name'],
                'brand': self.invoice_data['brand'],
                'model': self.invoice_data['model'],
                'rental_cost': self.invoice_data['rental_cost'],
                'deposit': self.invoice_data['deposit'],
                'total_paid': self.invoice_data['total_paid'],
                'remaining_amount': self.invoice_data['remaining_amount'],
                'total_amount': self.invoice_data['total_amount'],
                'payment_method': method_str,
                'reference_number': ref_num,
                'notes': notes,
                'payment_date': datetime.now().strftime('%d/%m/%Y')
            }
            
            # Tạo PDF
            pdf_file = generate_invoice_pdf(invoice_data, file_path)
            
            # Mở file
            os.startfile(pdf_file)
            
            messagebox.showinfo("Thành công", f"✅ Đã xuất hóa đơn PDF!\n📄 File: {pdf_file}")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi xuất hóa đơn: {e}")
            import traceback
            traceback.print_exc()

    def process_payment(self):
        method = self.payment_method_var.get()
        reference = self.reference_entry.get().strip() if method == 'transfer' else ""
        notes = self.notes_entry.get().strip()
        
        if method == 'transfer' and not reference:
            if not messagebox.askyesno("Xác nhận", "Chưa nhập mã đối chiếu giao dịch ngân hàng. Vẫn lưu?"):
                return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Thêm bản ghi thanh toán
            cursor.execute("""
                INSERT INTO payments (rental_id, amount, payment_method, payment_date, 
                                     reference_number, notes, status)
                VALUES (%s, %s, %s, CURDATE(), %s, %s, 'completed')
            """, (self.rental_data['rental_id'], self.total_amount, method, reference, notes))
            
            # Lấy thông tin hiện tại
            cursor.execute("SELECT total_paid, total_cost, deposit_amount FROM rentals WHERE rental_id = %s", 
                          (self.rental_data['rental_id'],))
            result = cursor.fetchone()
            
            current_paid = float(result[0]) if result and result[0] else 0
            total_cost = float(result[1]) if result and result[1] else 0
            deposit_amount = float(result[2]) if result and result[2] else 0
            
            new_total_paid = current_paid + self.total_amount
            remaining = (total_cost + deposit_amount) - new_total_paid
            
            cursor.execute("""
                UPDATE rentals 
                SET total_paid = %s,
                    remaining_balance = %s
                WHERE rental_id = %s
            """, (new_total_paid, remaining, self.rental_data['rental_id']))
            
            conn.commit()
            
            # Cập nhật lại invoice_data
            self.invoice_data['total_paid'] = new_total_paid
            self.invoice_data['remaining_amount'] = remaining
            
            # Hỏi có muốn xuất hóa đơn không
            if messagebox.askyesno("Xuất hóa đơn", "Thanh toán thành công!\nBạn có muốn xuất hóa đơn PDF không?"):
                method_str = "Chuyển khoản mã QR" if method == "transfer" else "Tiền mặt"
                ref_num = reference if method == 'transfer' else "N/A"
                notes_text = notes or "Không có"
                
                self.invoice_data['payment_method'] = method_str
                self.invoice_data['reference_number'] = ref_num
                self.invoice_data['notes'] = notes_text
                self.invoice_data['payment_date'] = datetime.now().strftime('%d/%m/%Y')
                
                default_filename = f"HoaDon_{self.rental_data['rental_id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".pdf",
                    filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                    initialfile=default_filename,
                    title="Chọn nơi lưu hóa đơn PDF"
                )
                
                if file_path:
                    pdf_file = generate_invoice_pdf(self.invoice_data, file_path)
                    os.startfile(pdf_file)
                    messagebox.showinfo("Thành công", f"✅ Đã xuất hóa đơn PDF!\n📄 File: {pdf_file}")
                else:
                    messagebox.showinfo("Thành công", "✅ Thanh toán thành công! Bạn có thể xuất hóa đơn sau bằng nút 'XUẤT & IN HÓA ĐƠN'")
            
            self.dialog.destroy()
            if self.on_payment_success:
                self.on_payment_success()
                
        except Exception as err:
            messagebox.showerror("Lỗi hệ thống", f"Không thể xử lý: {err}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()