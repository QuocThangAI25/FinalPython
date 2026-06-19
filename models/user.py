# models/user.py
class User:
    def __init__(self, user_id, username, full_name, email, role):
        self.user_id = user_id
        self.username = username
        self.full_name = full_name
        self.email = email
        self.role = role
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_staff(self):
        return self.role == 'staff'
    
    def __str__(self):
        return f"{self.username} - {self.full_name} ({self.role})"