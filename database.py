# database.py
import mysql.connector
from mysql.connector import Error
import hashlib

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'car_rental_db'
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"Lỗi kết nối database: {e}")
        return None

def hash_password(password):
    """Mã hóa mật khẩu"""
    return hashlib.sha256(password.encode()).hexdigest()

def init_database():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        
        # Bảng cars
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cars (
                car_id VARCHAR(20) PRIMARY KEY,
                brand VARCHAR(50) NOT NULL,
                model VARCHAR(50) NOT NULL,
                year INT NOT NULL,
                price_per_day DECIMAL(10,2) NOT NULL,
                is_available BOOLEAN DEFAULT TRUE,
                image_url TEXT DEFAULT NULL
            )
        """)
        
        # Bảng customers
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id VARCHAR(20) PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                phone VARCHAR(20) NOT NULL,
                email VARCHAR(100) NOT NULL
            )
        """)
        
        # Bảng rentals - THÊM CÁC CỘT MỚI
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rentals (
                rental_id VARCHAR(20) PRIMARY KEY,
                car_id VARCHAR(20) NOT NULL,
                customer_id VARCHAR(20) NOT NULL,
                rent_date DATE NOT NULL,
                return_date DATE NOT NULL,
                total_cost DECIMAL(10,2) NOT NULL,
                deposit_amount DECIMAL(10,2) DEFAULT 0,
                deposit_status ENUM('pending', 'returned', 'deducted') DEFAULT 'pending',
                deposit_method ENUM('cash', 'transfer') DEFAULT 'cash',
                deposit_date DATE DEFAULT NULL,
                deposit_return_date DATE DEFAULT NULL,
                deposit_return_amount DECIMAL(10,2) DEFAULT 0,
                deposit_deducted_amount DECIMAL(10,2) DEFAULT 0,
                deposit_deducted_reason TEXT DEFAULT NULL,
                total_paid DECIMAL(10,2) DEFAULT 0,
                remaining_balance DECIMAL(10,2) DEFAULT 0,
                FOREIGN KEY (car_id) REFERENCES cars(car_id),
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            )
        """)
        
        # === BẢNG PAYMENTS (THÊM MỚI) ===
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                payment_id INT AUTO_INCREMENT PRIMARY KEY,
                rental_id VARCHAR(20) NOT NULL,
                amount DECIMAL(10,2) NOT NULL,
                payment_type ENUM('rental', 'deposit', 'damage', 'late_fee', 'refund') DEFAULT 'rental',
                payment_method ENUM('cash', 'transfer') DEFAULT 'cash',
                payment_date DATE NOT NULL,
                reference_number VARCHAR(50),
                notes TEXT,
                status ENUM('pending', 'completed', 'failed') DEFAULT 'completed',
                FOREIGN KEY (rental_id) REFERENCES rentals(rental_id)
            )
        """)
        
        # === BẢNG USERS ===
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(100),
                role VARCHAR(20) DEFAULT 'staff',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Kiểm tra và thêm tài khoản admin mặc định
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            admin_pass = hash_password("admin123")
            cursor.execute("""
                INSERT INTO users (username, password, full_name, email, role) 
                VALUES (%s, %s, %s, %s, %s)
            """, ("admin", admin_pass, "Quản trị viên", "admin@carrental.com", "admin"))
            conn.commit()
            print("✅ Đã tạo tài khoản admin mặc định: admin / admin123")
        
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Database initialized!")
        return True
    return False

def login(username, password):
    """Kiểm tra đăng nhập"""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        hashed_pw = hash_password(password)
        cursor.execute(
            "SELECT * FROM users WHERE username = %s AND password = %s",
            (username, hashed_pw)
        )
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user
    return None

def get_statistics():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM cars")
        total_cars = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM cars WHERE is_available=TRUE")
        available_cars = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM cars WHERE is_available=FALSE")
        rented_cars = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM customers")
        total_customers = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        return total_cars, available_cars, rented_cars, total_customers
    return 0, 0, 0, 0