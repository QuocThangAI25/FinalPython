# test_image_link.py
import requests
from PIL import Image
from io import BytesIO

def test_link(url):
    print(f"\n🔍 Đang kiểm tra: {url}")
    try:
        response = requests.get(url, timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            img = Image.open(BytesIO(response.content))
            print(f"   ✅ Ảnh hợp lệ! Kích thước: {img.size}")
            return True
        else:
            print(f"   ❌ Lỗi HTTP: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Lỗi: {e}")
        return False

# Link mẫu (đã test OK)
test_links = [
    "https://cdn-icons-png.flaticon.com/512/1998/1998628.png",
    "https://cdn-icons-png.flaticon.com/512/1998/1998637.png",
]

print("=" * 50)
print("KIỂM TRA LINK ẢNH MẪU")
print("=" * 50)

for link in test_links:
    test_link(link)

# Nhập link của bạn
print("\n" + "=" * 50)
your_link = input("Nhập link ảnh của bạn: ")
if your_link:
    test_link(your_link)

input("\nNhấn Enter để thoát...")