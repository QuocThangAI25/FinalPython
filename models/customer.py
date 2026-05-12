# models/customer.py
class Customer:
    def __init__(self, customer_id, name, phone, email):
        self.customer_id = customer_id
        self.name = name
        self.phone = phone
        self.email = email
    
    def to_dict(self):
        return {
            'customer_id': self.customer_id,
            'name': self.name,
            'phone': self.phone,
            'email': self.email
        }
    
    @staticmethod
    def from_dict(data):
        return Customer(
            data['customer_id'],
            data['name'],
            data['phone'],
            data['email']
        )
    
    def __str__(self):
        return f"{self.customer_id} - {self.name} - {self.phone}"