# config.py
# Cấu hình database và các hằng số

# Database config
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'car_rental_db'
}

# Màu sắc giao diện
COLORS = {
    'primary': '#2c3e50',
    'secondary': '#3498db',
    'success': '#27ae60',
    'danger': '#e74c3c',
    'warning': '#f39c12',
    'light': '#ecf0f1',
    'dark': '#2c3e50',
    'white': '#ffffff',
    'bg': '#f0f2f5'
}

# Kích thước cửa sổ
WINDOW_SIZE = "1400x850"

# Các hãng xe
CAR_BRANDS = ['Toyota', 'Honda', 'Hyundai', 'Kia', 'Mazda', 'Mercedes', 'BMW', 'Ford']

# Số chỗ ngồi
SEATS_OPTIONS = ['Tất cả', '4 chỗ', '5 chỗ', '7 chỗ', '16 chỗ']