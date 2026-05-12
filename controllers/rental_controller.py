# controllers/rental_controller.py
from database import get_db_connection
from datetime import datetime

class RentalController:
    @staticmethod
    def get_all_rentals():
        """Lấy tất cả hợp đồng"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM rentals ORDER BY rent_date DESC")
        rentals = cursor.fetchall()
        cursor.close()
        conn.close()
        return rentals
    
    @staticmethod
    def create_rental(rental_id, car_id, customer_id, rent_date, return_date, total_cost):
        """Tạo hợp đồng thuê mới"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Thêm hợp đồng
            cursor.execute(
                "INSERT INTO rentals VALUES (%s, %s, %s, %s, %s, %s)",
                (rental_id, car_id, customer_id, rent_date, return_date, total_cost)
            )
            # Cập nhật trạng thái xe
            cursor.execute("UPDATE cars SET is_available=FALSE WHERE car_id=%s", (car_id,))
            conn.commit()
            return True, rental_id
        except Exception as e:
            conn.rollback()
            return False, str(e)
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def delete_rental(rental_id, car_id):
        """Xóa hợp đồng và trả xe"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM rentals WHERE rental_id=%s", (rental_id,))
            cursor.execute("UPDATE cars SET is_available=TRUE WHERE car_id=%s", (car_id,))
            conn.commit()
            return True, "Xóa hợp đồng thành công!"
        except Exception as e:
            return False, str(e)
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def search_rentals(keyword):
        """Tìm kiếm hợp đồng"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM rentals WHERE rental_id LIKE %s OR car_id LIKE %s OR customer_id LIKE %s",
            (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')
        )
        rentals = cursor.fetchall()
        cursor.close()
        conn.close()
        return rentals
    
    @staticmethod
    def get_revenue_stats():
        """Lấy thống kê doanh thu"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT SUM(total_cost) FROM rentals")
        total_revenue = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM rentals")
        total_contracts = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        return total_revenue, total_contracts
    
    @staticmethod
    def get_top_cars(limit=5):
        """Lấy top xe được thuê nhiều nhất"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.brand, c.model, COUNT(r.rental_id) as count 
            FROM rentals r 
            JOIN cars c ON r.car_id = c.car_id 
            GROUP BY r.car_id 
            ORDER BY count DESC 
            LIMIT %s
        """, (limit,))
        top_cars = cursor.fetchall()
        cursor.close()
        conn.close()
        return top_cars
    
    @staticmethod
    def calculate_total(car_price, rent_date, return_date):
        """Tính tổng tiền thuê"""
        try:
            d1 = datetime.strptime(rent_date, "%Y-%m-%d")
            d2 = datetime.strptime(return_date, "%Y-%m-%d")
            days = (d2 - d1).days
            if days > 0:
                return days * car_price, days
            return 0, 0
        except:
            return 0, 0