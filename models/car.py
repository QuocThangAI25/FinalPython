# models/car.py
class Car:
    def __init__(self, car_id, brand, model, year, price_per_day, is_available=True):
        self.car_id = car_id
        self.brand = brand
        self.model = model
        self.year = year
        self.price_per_day = price_per_day
        self.is_available = is_available
    
    def to_dict(self):
        return {
            'car_id': self.car_id,
            'brand': self.brand,
            'model': self.model,
            'year': self.year,
            'price_per_day': self.price_per_day,
            'is_available': self.is_available
        }
    
    @staticmethod
    def from_dict(data):
        return Car(
            data['car_id'],
            data['brand'],
            data['model'],
            data['year'],
            data['price_per_day'],
            data['is_available']
        )
    
    def __str__(self):
        status = "Có sẵn" if self.is_available else "Đã thuê"
        return f"{self.brand} {self.model} - {self.price_per_day:,.0f}đ/ngày - {status}"