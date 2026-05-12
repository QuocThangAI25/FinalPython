# database.py
import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG

def get_db_connection():
    """Tạo và trả về kết nối database"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"Lỗi kết nối database: {e}")
        return None

def init_database():
    """Khởi tạo database và các bảng nếu chưa có"""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        
        # Tạo bảng cars
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cars (
                car_id VARCHAR(20) PRIMARY KEY,
                brand VARCHAR(50) NOT NULL,
                model VARCHAR(50) NOT NULL,
                year INT NOT NULL,
                price_per_day DECIMAL(10,2) NOT NULL,
                is_available BOOLEAN DEFAULT TRUE
            )
        """)
        
        # Tạo bảng customers
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id VARCHAR(20) PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                phone VARCHAR(20) NOT NULL,
                email VARCHAR(100) NOT NULL
            )
        """)
        
        # Tạo bảng rentals
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rentals (
                rental_id VARCHAR(20) PRIMARY KEY,
                car_id VARCHAR(20) NOT NULL,
                customer_id VARCHAR(20) NOT NULL,
                rent_date DATE NOT NULL,
                return_date DATE NOT NULL,
                total_cost DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (car_id) REFERENCES cars(car_id),
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            )
        """)
        
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Database initialized successfully!")
    else:
        print("❌ Cannot connect to database!")