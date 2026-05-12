# controllers/car_controller.py
from database import get_db_connection

class CarController:
    @staticmethod
    def get_all_cars():
        """Lấy tất cả xe"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM cars ORDER BY brand, model")
        cars = cursor.fetchall()
        cursor.close()
        conn.close()
        return cars
    
    @staticmethod
    def get_car_by_id(car_id):
        """Lấy xe theo ID"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM cars WHERE car_id = %s", (car_id,))
        car = cursor.fetchone()
        cursor.close()
        conn.close()
        return car
    
    @staticmethod
    def add_car(car_id, brand, model, year, price_per_day):
        """Thêm xe mới"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO cars (car_id, brand, model, year, price_per_day, is_available) VALUES (%s, %s, %s, %s, %s, TRUE)",
                (car_id, brand, model, year, price_per_day)
            )
            conn.commit()
            return True, "Thêm xe thành công!"
        except Exception as e:
            return False, str(e)
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def update_car(car_id, brand, model, year, price_per_day):
        """Cập nhật thông tin xe"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE cars SET brand=%s, model=%s, year=%s, price_per_day=%s WHERE car_id=%s",
                (brand, model, year, price_per_day, car_id)
            )
            conn.commit()
            return True, "Cập nhật xe thành công!"
        except Exception as e:
            return False, str(e)
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def delete_car(car_id):
        """Xóa xe"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM cars WHERE car_id=%s", (car_id,))
            conn.commit()
            return True, "Xóa xe thành công!"
        except Exception as e:
            return False, str(e)
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def search_cars(keyword):
        """Tìm kiếm xe"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM cars WHERE car_id LIKE %s OR brand LIKE %s OR model LIKE %s",
            (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%')
        )
        cars = cursor.fetchall()
        cursor.close()
        conn.close()
        return cars
    
    @staticmethod
    def get_statistics():
        """Lấy thống kê xe"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM cars")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM cars WHERE is_available=TRUE")
        available = cursor.fetchone()[0]
        
        rented = total - available
        
        cursor.close()
        conn.close()
        return total, available, rented