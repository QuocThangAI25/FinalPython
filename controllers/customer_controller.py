# controllers/customer_controller.py
from database import get_db_connection

class CustomerController:
    @staticmethod
    def get_all_customers():
        """Lấy tất cả khách hàng"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers ORDER BY customer_id")
        customers = cursor.fetchall()
        cursor.close()
        conn.close()
        return customers
    
    @staticmethod
    def add_customer(customer_id, name, phone, email):
        """Thêm khách hàng mới"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO customers VALUES (%s, %s, %s, %s)",
                (customer_id, name, phone, email)
            )
            conn.commit()
            return True, "Thêm khách hàng thành công!"
        except Exception as e:
            return False, str(e)
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def update_customer(customer_id, name, phone, email):
        """Cập nhật khách hàng"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE customers SET name=%s, phone=%s, email=%s WHERE customer_id=%s",
                (name, phone, email, customer_id)
            )
            conn.commit()
            return True, "Cập nhật khách hàng thành công!"
        except Exception as e:
            return False, str(e)
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def delete_customer(customer_id):
        """Xóa khách hàng"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM customers WHERE customer_id=%s", (customer_id,))
            conn.commit()
            return True, "Xóa khách hàng thành công!"
        except Exception as e:
            return False, str(e)
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def search_customers(keyword):
        """Tìm kiếm khách hàng"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM customers WHERE customer_id LIKE %s OR name LIKE %s OR phone LIKE %s",
            (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')
        )
        customers = cursor.fetchall()
        cursor.close()
        conn.close()
        return customers
    
    @staticmethod
    def get_total_count():
        """Lấy tổng số khách hàng"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM customers")
        total = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        return total