from . import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    """
    User model for storing farmer, restaurant, and admin details.
    """
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), nullable=False) # 'farmer', 'restaurant', 'admin'
    
    # JSON field to store extra details like location, contact, etc.
    # For SQLite, we can store this as a Text field and parse it, or use a separate table.
    # For simplicity in this mini-project, we'll use specific columns for common fields
    # and a text field for description/address.
    location = db.Column(db.String(200))
    contact_info = db.Column(db.String(100))
    
    # Relationships
    # Specify foreign_keys to resolve ambiguity since Order has two FKs to User
    crops = db.relationship('Crop', backref='farmer', lazy='dynamic')
    orders_placed = db.relationship('Order', foreign_keys='Order.restaurant_id', backref='restaurant', lazy='dynamic')
    orders_received = db.relationship('Order', foreign_keys='Order.farmer_id', backref='farmer', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'location': self.location,
            'contact_info': self.contact_info
        }

class Crop(db.Model):
    """
    Crop model for farmers to list their produce.
    """
    __tablename__ = 'crops'
    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Float, nullable=False) # Available quantity
    description = db.Column(db.Text)
    image_url = db.Column(db.String(200)) # URL to image
    
    def to_dict(self):
        return {
            'id': self.id,
            'farmer_id': self.farmer_id,
            'farmer_name': self.farmer.username,
            'name': self.name,
            'category': self.category,
            'price': self.price,
            'quantity': self.quantity,
            'description': self.description,
            'image_url': self.image_url
        }

class Order(db.Model):
    """
    Order model for tracking purchases.
    """
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    farmer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False) # Denormalized for easy querying
    status = db.Column(db.String(20), default='Pending') # Pending, Accepted, Out for delivery, Delivered, Rejected
    total_price = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    items = db.relationship('OrderItem', backref='order', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'restaurant_id': self.restaurant_id,
            'restaurant_name': self.restaurant.username,
            'farmer_id': self.farmer_id,
            'status': self.status,
            'total_price': self.total_price,
            'created_at': self.created_at.isoformat(),
            'items': [item.to_dict() for item in self.items]
        }

class OrderItem(db.Model):
    """
    Individual items in an order.
    """
    __tablename__ = 'order_items'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    crop_id = db.Column(db.Integer, db.ForeignKey('crops.id'), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    price_at_time = db.Column(db.Float, nullable=False) # Price when ordered
    
    crop = db.relationship('Crop')

    def to_dict(self):
        return {
            'id': self.id,
            'crop_id': self.crop_id,
            'crop_name': self.crop.name if self.crop else "Unknown",
            'quantity': self.quantity,
            'price_at_time': self.price_at_time
        }
