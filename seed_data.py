"""
Seed script to populate the database with sample data for testing.
Run this after starting the app for the first time to create test users and crops.
"""

from app import create_app, db
from app.models import User, Crop

def seed_database():
    """
    Populate the database with sample users and crops.
    """
    app = create_app()
    
    with app.app_context():
        # Clear existing data (optional - comment out if you want to keep existing data)
        print("Clearing existing data...")
        db.drop_all()
        db.create_all()
        
        # Create Admin User
        print("Creating admin user...")
        admin = User(
            username='admin',
            email='admin@agms.com',
            role='admin',
            location='System',
            contact_info='admin@agms.com'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        # Create Sample Farmers
        print("Creating farmers...")
        farmer1 = User(
            username='john_farmer',
            email='john@farm.com',
            role='farmer',
            location='Punjab, India',
            contact_info='+91-9876543210'
        )
        farmer1.set_password('farmer123')
        db.session.add(farmer1)
        
        farmer2 = User(
            username='mary_organic',
            email='mary@organic.com',
            role='farmer',
            location='Kerala, India',
            contact_info='+91-9876543211'
        )
        farmer2.set_password('farmer123')
        db.session.add(farmer2)
        
        # Create Sample Restaurants
        print("Creating restaurants...")
        restaurant1 = User(
            username='tasty_bites',
            email='contact@tastybites.com',
            role='restaurant',
            location='Mumbai, India',
            contact_info='+91-9876543220'
        )
        restaurant1.set_password('restaurant123')
        db.session.add(restaurant1)
        
        restaurant2 = User(
            username='green_kitchen',
            email='info@greenkitchen.com',
            role='restaurant',
            location='Bangalore, India',
            contact_info='+91-9876543221'
        )
        restaurant2.set_password('restaurant123')
        db.session.add(restaurant2)
        
        # Commit users first to get their IDs
        db.session.commit()
        
        # Create Sample Crops for Farmer 1
        print("Creating crops...")
        crops_farmer1 = [
            Crop(
                farmer_id=farmer1.id,
                name='Tomatoes',
                category='Vegetables',
                price=50.0,
                quantity=500.0,
                description='Fresh red tomatoes, organically grown',
                image_url='https://images.unsplash.com/photo-1546470427-e26264be0b0d?w=400'
            ),
            Crop(
                farmer_id=farmer1.id,
                name='Potatoes',
                category='Vegetables',
                price=30.0,
                quantity=1000.0,
                description='High-quality potatoes for all cooking needs',
                image_url='https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=400'
            ),
            Crop(
                farmer_id=farmer1.id,
                name='Wheat',
                category='Grains',
                price=25.0,
                quantity=2000.0,
                description='Premium wheat grains',
                image_url='https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?w=400'
            )
        ]
        
        # Create Sample Crops for Farmer 2
        crops_farmer2 = [
            Crop(
                farmer_id=farmer2.id,
                name='Organic Spinach',
                category='Vegetables',
                price=80.0,
                quantity=200.0,
                description='100% organic spinach, pesticide-free',
                image_url='https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=400'
            ),
            Crop(
                farmer_id=farmer2.id,
                name='Mangoes',
                category='Fruits',
                price=120.0,
                quantity=300.0,
                description='Sweet Alphonso mangoes from Kerala',
                image_url='https://images.unsplash.com/photo-1601493700631-2b16ec4b4716?w=400'
            ),
            Crop(
                farmer_id=farmer2.id,
                name='Turmeric',
                category='Spices',
                price=200.0,
                quantity=100.0,
                description='Pure turmeric powder, freshly ground',
                image_url='https://images.unsplash.com/photo-1615485500704-8e990f9900f7?w=400'
            ),
            Crop(
                farmer_id=farmer2.id,
                name='Bananas',
                category='Fruits',
                price=40.0,
                quantity=800.0,
                description='Fresh bananas, perfect for smoothies',
                image_url='https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400'
            )
        ]
        
        # Add all crops
        for crop in crops_farmer1 + crops_farmer2:
            db.session.add(crop)
        
        # Commit all changes
        db.session.commit()
        
        print("\n" + "="*50)
        print("Database seeded successfully!")
        print("="*50)
        print("\nTest Accounts Created:")
        print("\n1. ADMIN:")
        print("   Email: admin@agms.com")
        print("   Password: admin123")
        print("\n2. FARMERS:")
        print("   Email: john@farm.com")
        print("   Password: farmer123")
        print("   ---")
        print("   Email: mary@organic.com")
        print("   Password: farmer123")
        print("\n3. RESTAURANTS:")
        print("   Email: contact@tastybites.com")
        print("   Password: restaurant123")
        print("   ---")
        print("   Email: info@greenkitchen.com")
        print("   Password: restaurant123")
        print("\n" + "="*50)
        print(f"Total Users: {User.query.count()}")
        print(f"Total Crops: {Crop.query.count()}")
        print("="*50)

if __name__ == '__main__':
    seed_database()
