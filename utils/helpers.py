import requests
from PIL import Image, ImageTk, ImageDraw
from io import BytesIO
import threading
import os
from config import CAR_IMAGES, BRAND_IMAGES, DEFAULT_CAR_IMAGE, IMAGE_SIZE

# Cache ảnh toàn cục
image_cache = {}
# Lưu URL ảnh của từng xe để kiểm tra thay đổi
image_url_cache = {}


def get_car_image_url(brand, model):
    """Lấy URL ảnh mặc định theo hãng xe"""
    if not brand or not model:
        return DEFAULT_CAR_IMAGE
    model_key = model.lower().replace(' ', '_')
    for key, url in CAR_IMAGES.items():
        if key in model_key:
            return url
    return BRAND_IMAGES.get(brand, DEFAULT_CAR_IMAGE)


def download_image(url):
    """Tải ảnh từ URL"""
    if not url:
        return None
    try:
        # Kiểm tra nếu là đường dẫn local
        if url.startswith(('C:/', 'D:/', 'E:/', 'file://', '/', '\\')):
            if url.startswith('file://'):
                url = url[7:]
            if os.path.exists(url):
                img = Image.open(url)
                img.thumbnail(IMAGE_SIZE, Image.Resampling.LANCZOS)
                
                final_img = Image.new('RGBA', IMAGE_SIZE, (245, 245, 245, 255))
                x = (IMAGE_SIZE[0] - img.width) // 2
                y = (IMAGE_SIZE[1] - img.height) // 2
                final_img.paste(img, (x, y))
                return ImageTk.PhotoImage(final_img)
            else:
                print(f"File không tồn tại: {url}")
                return None
        
        # Tải từ URL
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, timeout=10, headers=headers)
        if response.status_code == 200:
            img = Image.open(BytesIO(response.content))
            img.thumbnail(IMAGE_SIZE, Image.Resampling.LANCZOS)
            
            final_img = Image.new('RGBA', IMAGE_SIZE, (245, 245, 245, 255))
            x = (IMAGE_SIZE[0] - img.width) // 2
            y = (IMAGE_SIZE[1] - img.height) // 2
            final_img.paste(img, (x, y))
            
            return ImageTk.PhotoImage(final_img)
    except Exception as e:
        print(f"Lỗi tải ảnh: {e}")
    return None


def load_car_image_sync(car_id, brand, model, image_url=None):
    """Tải ảnh đồng bộ"""
    # ✅ KIỂM TRA XEM URL CÓ THAY ĐỔI KHÔNG
    current_url = image_url if image_url else get_car_image_url(brand, model)
    
    # Nếu URL thay đổi, xóa cache cũ
    if car_id in image_url_cache and image_url_cache[car_id] != current_url:
        if car_id in image_cache:
            del image_cache[car_id]
            print(f"🔄 URL thay đổi, xóa cache cũ cho xe {car_id}")
    
    # Kiểm tra cache
    if car_id in image_cache:
        return image_cache[car_id]
    
    photo = None
    
    # Nếu có URL do người dùng nhập
    if image_url and image_url.strip():
        photo = download_image(image_url.strip())
    
    # Nếu không có hoặc tải lỗi, dùng ảnh mặc định theo hãng
    if not photo:
        default_url = get_car_image_url(brand, model)
        photo = download_image(default_url)
    
    if photo:
        image_cache[car_id] = photo
        image_url_cache[car_id] = current_url
        print(f"✅ Đã tải ảnh cho xe {car_id}")
    
    return photo


def load_car_image_async(car_id, brand, model, image_url=None, callback=None):
    """Tải ảnh bất đồng bộ"""
    def load():
        photo = load_car_image_sync(car_id, brand, model, image_url)
        if callback:
            callback(photo)
    
    threading.Thread(target=load, daemon=True).start()


def load_car_image(car_id, brand, model, image_url=None):
    return load_car_image_sync(car_id, brand, model, image_url)


def clear_image_cache(car_id=None):
    """Xóa cache ảnh"""
    global image_cache, image_url_cache
    if car_id:
        if car_id in image_cache:
            del image_cache[car_id]
            print(f"✅ Đã xóa cache ảnh cho xe {car_id}")
        if car_id in image_url_cache:
            del image_url_cache[car_id]
    else:
        image_cache.clear()
        image_url_cache.clear()
        print("✅ Đã xóa toàn bộ cache ảnh")


def format_currency(amount):
    try:
        return f"{float(amount):,.0f}"
    except:
        return "0"


def validate_car_data(car_id, brand, model, year, price):
    if not all([car_id, brand, model, year, price]):
        return False, "Vui lòng nhập đầy đủ thông tin!"
    try:
        year_int = int(year)
        price_float = float(price.replace(',', ''))
        if year_int < 1900 or year_int > 2030:
            return False, "Năm sản xuất không hợp lệ (1900-2030)!"
        if price_float <= 0:
            return False, "Giá thuê phải lớn hơn 0!"
        return True, (year_int, price_float)
    except ValueError:
        return False, "Năm phải là số, giá phải là số!"


def validate_customer_data(cust_id, name, phone, email):
    if not all([cust_id, name, phone, email]):
        return False, "Vui lòng nhập đầy đủ thông tin!"
    return True, None


def validate_phone(phone):
    """Kiểm tra số điện thoại hợp lệ (10-11 số)"""
    import re
    if not phone:
        return False
    phone = phone.strip()
    pattern = r'^0\d{9,10}$'
    return bool(re.match(pattern, phone))


def validate_email(email):
    """Kiểm tra email hợp lệ"""
    import re
    if not email:
        return True
    email = email.strip()
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def get_current_user():
    """Lấy thông tin người dùng hiện tại"""
    return {
        'username': 'admin',
        'full_name': 'Quản trị viên',
        'role': 'admin'
    }


def format_date(date_obj, format_str="%d/%m/%Y"):
    """Định dạng ngày tháng"""
    from datetime import datetime
    if date_obj is None:
        return ""
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.strptime(date_obj, "%Y-%m-%d")
        except:
            return date_obj
    if isinstance(date_obj, datetime):
        return date_obj.strftime(format_str)
    return str(date_obj)


def create_placeholder_image():
    """Tạo ảnh placeholder"""
    img = Image.new('RGB', IMAGE_SIZE, color='#3498db')
    draw = ImageDraw.Draw(img)
    try:
        draw.text((100, 90), "🚗", fill='white')
    except:
        draw.text((100, 90), "Car", fill='white')
    return ImageTk.PhotoImage(img)