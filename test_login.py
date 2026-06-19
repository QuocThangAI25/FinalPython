# test_login.py
import mysql.connector
import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Kết nối database
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="car_rental_db"
)

cursor = conn.cursor()

# Kiểm tra tài khoản
username = "quocthang"
password = "123123"

hashed = hash_password(password)

print("=" * 50)
print("KIỂM TRA ĐĂNG NHẬP")
print("=" * 50)
print(f"Tên đăng nhập: {username}")
print(f"Mật khẩu nhập: {password}")
print(f"Mật khẩu đã mã hóa: {hashed}")
print("")

# Tìm trong database
cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
user = cursor.fetchone()

if user:
    print("✅ Tìm thấy tài khoản trong database:")
    print(f"   Username: {user[1]}")
    print(f"   Password trong DB: {user[2]}")
    print(f"   Độ dài password: {len(user[2])} ký tự")
    
    if user[2] == hashed:
        print("\n🎉 MẬT KHẨU ĐÚNG! Đăng nhập được!")
    else:
        print("\n❌ MẬT KHẨU SAI! Cần cập nhật lại.")
        print(f"\n   Password đúng phải là: {hashed}")
        
        # Hỏi cập nhật
        fix = input("\nCập nhật lại mật khẩu? (y/n): ")
        if fix.lower() == 'y':
            cursor.execute("UPDATE users SET password = %s WHERE username = %s", (hashed, username))
            conn.commit()
            print("✅ Đã cập nhật mật khẩu!")
else:
    print("❌ Không tìm thấy tài khoản!")
    print(f"\nTạo tài khoản mới...")
    cursor.execute("""
        INSERT INTO users (username, password, full_name, email, role) 
        VALUES (%s, %s, %s, %s, %s)
    """, (username, hashed, "Quản trị viên", "admin@carrental.com", "admin"))
    conn.commit()
    print("✅ Đã tạo tài khoản mới!")

cursor.close()
conn.close()

print("\n" + "=" * 50)
print("Thử đăng nhập lại với python main.py")
print("Username: quocthang")
print("Password: 123123")
print("=" * 50)

input("\nNhấn Enter để thoát...")