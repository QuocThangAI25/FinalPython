# models/rental.py
class RentalContract:
    def __init__(self, rental_id, car_id, customer_id, rent_date, return_date, total_cost):
        self.rental_id = rental_id
        self.car_id = car_id
        self.customer_id = customer_id
        self.rent_date = rent_date
        self.return_date = return_date
        self.total_cost = total_cost
    
    def to_dict(self):
        return {
            'rental_id': self.rental_id,
            'car_id': self.car_id,
            'customer_id': self.customer_id,
            'rent_date': self.rent_date,
            'return_date': self.return_date,
            'total_cost': self.total_cost
        }
    
    @staticmethod
    def from_dict(data):
        return RentalContract(
            data['rental_id'],
            data['car_id'],
            data['customer_id'],
            data['rent_date'],
            data['return_date'],
            data['total_cost']
        )