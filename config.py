# config.py
# Cấu hình chung cho toàn bộ hệ thống

# === CẤU HÌNH DATABASE ===
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'car_rental_db'
}

# === MÀU SẮC ===
COLORS = {
    'primary': '#2c3e50',
    'secondary': '#3498db',
    'success': '#27ae60',
    'danger': '#e74c3c',
    'warning': '#f39c12',
    'light': '#ecf0f1',
    'dark': '#2c3e50',
    'white': '#ffffff',
    'bg': '#f0f2f5',
    'sidebar': '#1a252f',
    'sidebar_hover': '#2c3e50',
    'card_hover': '#f8f9fa'
}

# === KÍCH THƯỚC ===
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 850
SIDEBAR_WIDTH = 250
CARD_WIDTH = 280
CARD_HEIGHT = 380
IMAGE_SIZE = (150, 100)

# === DANH SÁCH ===
CAR_BRANDS = ['Tất cả', 'Toyota', 'Honda', 'Hyundai', 'Kia', 'Mazda', 'Mercedes', 'BMW', 'Ford']
SEATS_OPTIONS = ['Tất cả', '4 chỗ', '5 chỗ', '7 chỗ', '16 chỗ']

# === URL ẢNH MẶC ĐỊNH ===
DEFAULT_CAR_IMAGE = 'https://cdn-icons-png.flaticon.com/512/1998/1998628.png'

# === URL ẢNH THEO MODEL ===
CAR_IMAGES = {
    # Toyota
    'vios': 'https://cdn-icons-png.flaticon.com/512/1998/1998629.png',
    'camry': 'https://cdn-icons-png.flaticon.com/512/1998/1998628.png',
    'fortuner': 'https://cdn-icons-png.flaticon.com/512/1998/1998640.png',
    'innova': 'https://cdn-icons-png.flaticon.com/512/1998/1998641.png',
    # Honda
    'city': 'https://cdn-icons-png.flaticon.com/512/1998/1998630.png',
    'civic': 'https://cdn-icons-png.flaticon.com/512/1998/1998631.png',
    'crv': 'https://cdn-icons-png.flaticon.com/512/1998/1998642.png',
    # Hyundai
    'accent': 'https://cdn-icons-png.flaticon.com/512/1998/1998632.png',
    # Kia
    'cerato': 'https://cdn-icons-png.flaticon.com/512/1998/1998633.png',
    # Mazda
    'mazda3': 'https://cdn-icons-png.flaticon.com/512/1998/1998634.png',
    # Mercedes
    'c300': 'https://cdn-icons-png.flaticon.com/512/1998/1998635.png',
    # BMW
    '320i': 'https://cdn-icons-png.flaticon.com/512/1998/1998636.png',
    # Ford
    'ranger': 'https://cdn-icons-png.flaticon.com/512/1998/1998637.png',
}

# === URL ẢNH THEO HÃNG ===
BRAND_IMAGES = {
    'Toyota': 'https://cdn-icons-png.flaticon.com/512/1998/1998628.png',
    'Honda': 'https://cdn-icons-png.flaticon.com/512/1998/1998630.png',
    'Hyundai': 'https://cdn-icons-png.flaticon.com/512/1998/1998632.png',
    'Kia': 'https://cdn-icons-png.flaticon.com/512/1998/1998633.png',
    'Mazda': 'https://cdn-icons-png.flaticon.com/512/1998/1998634.png',
    'Mercedes': 'https://cdn-icons-png.flaticon.com/512/1998/1998635.png',
    'BMW': 'https://cdn-icons-png.flaticon.com/512/1998/1998636.png',
    'Ford': 'https://cdn-icons-png.flaticon.com/512/1998/1998637.png'
}