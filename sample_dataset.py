"""
Sample dataset seeder for HarvestHub / AGMS.

Usage:
    python sample_dataset.py
"""

from datetime import datetime, timedelta

from app import create_app, db
from app.models import User, Crop, Order, OrderItem


def seed_sample_data():
    app = create_app()

    with app.app_context():
        print("Clearing existing Orders and OrderItems ...")
        OrderItem.query.delete()
        Order.query.delete()
        # Comment these two lines if you DON'T want to wipe existing users/crops
        Crop.query.delete()
        User.query.delete()
        db.session.commit()

        # ---------- USERS ----------
        print("Creating users ...")

        admin = User(
            username="admin",
            email="admin@harvesthub.test",
            role="admin",
            location="Bengaluru, Karnataka",
            contact_info="+91-90000-00001"
        )
        admin.set_password("admin123")

        farmer1 = User(
            username="greenfields_farm",
            email="contact@greenfields.test",
            role="farmer",
            location="Mandya, Karnataka",
            contact_info="+91-90000-00002"
        )
        farmer1.set_password("farmer123")

        farmer2 = User(
            username="sunnyvale_farm",
            email="info@sunnyvale.test",
            role="farmer",
            location="Hosur, Tamil Nadu",
            contact_info="+91-90000-00003"
        )
        farmer2.set_password("farmer123")

        restaurant1 = User(
            username="tasty_bites",
            email="contact@tastybites.test",
            role="restaurant",
            location="Koramangala, Bengaluru",
            contact_info="+91-90000-00004"
        )
        restaurant1.set_password("restaurant123")

        restaurant2 = User(
            username="green_kitchen",
            email="info@greenkitchen.test",
            role="restaurant",
            location="Indiranagar, Bengaluru",
            contact_info="+91-90000-00005"
        )
        restaurant2.set_password("restaurant123")

        restaurant3 = User(
            username="spice_route",
            email="hello@spiceroute.test",
            role="restaurant",
            location="Whitefield, Bengaluru",
            contact_info="+91-90000-00006"
        )
        restaurant3.set_password("restaurant123")

        db.session.add_all([
            admin,
            farmer1, farmer2,
            restaurant1, restaurant2, restaurant3
        ])
        db.session.commit()

        print(f"Users created: {User.query.count()}")

        # ---------- CROPS ----------
        print("Creating crops ...")

        crops = [
            # Farmer 1 crops
            Crop(
                farmer_id=farmer1.id,
                name="Tomatoes",
                category="Vegetables",
                price=40.0,
                quantity=300.0,
                description="Fresh red tomatoes suitable for salads and sauces.",
                image_url="https://images.unsplash.com/photo-1607305387299-a3d9611cd469?w=400"
            ),
            Crop(
                farmer_id=farmer1.id,
                name="Carrots",
                category="Vegetables",
                price=35.0,
                quantity=250.0,
                description="Crunchy orange carrots, perfect for juices and curries.",
                image_url="https://images.unsplash.com/photo-1546548970-146fdb0116b9?w=400"
            ),
            Crop(
                farmer_id=farmer1.id,
                name="Wheat",
                category="Grains",
                price=55.0,
                quantity=800.0,
                description="Premium quality wheat grains.",
                image_url="https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?w=400"
            ),
            # Farmer 2 crops
            Crop(
                farmer_id=farmer2.id,
                name="Organic Spinach",
                category="Vegetables",
                price=80.0,
                quantity=200.0,
                description="100% organic spinach, pesticide-free.",
                image_url="https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=400"
            ),
            Crop(
                farmer_id=farmer2.id,
                name="Mangoes (Alphonso)",
                category="Fruits",
                price=120.0,
                quantity=300.0,
                description="Sweet Alphonso mangoes from Karnataka.",
                image_url="https://images.unsplash.com/photo-1601493700631-2b16ec4b4716?w=400"
            ),
            Crop(
                farmer_id=farmer2.id,
                name="Turmeric",
                category="Spices",
                price=200.0,
                quantity=150.0,
                description="Naturally dried turmeric roots.",
                image_url="https://images.unsplash.com/photo-1615485500834-bc10199bc727?w=400"
            ),
            Crop(
                farmer_id=farmer2.id,
                name="Red Chilies",
                category="Spices",
                price=180.0,
                quantity=120.0,
                description="Sun-dried, medium-spicy red chilies.",
                image_url="https://images.unsplash.com/photo-1583454122186-0af89fbd0e33?w=400"
            ),
            Crop(
                farmer_id=farmer2.id,
                name="Basmati Rice",
                category="Grains",
                price=95.0,
                quantity=500.0,
                description="Long grain basmati rice with rich aroma.",
                image_url="https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400"
            ),
        ]

        db.session.add_all(crops)
        db.session.commit()

        # Reload crops with IDs
        crops = Crop.query.all()
        print(f"Crops created: {len(crops)}")

        # Quick helpers to pick crops by name
        def get_crop(name: str) -> Crop:
            return Crop.query.filter_by(name=name).first()

        # ---------- ORDERS + ORDER ITEMS ----------
        print("Creating orders and order items ...")

        def create_order(restaurant, farmer, items, status="Delivered", days_ago=0):
            """
            items: list of tuples -> (crop_name, quantity, price_at_time)
            """
            created_at = datetime.utcnow() - timedelta(days=days_ago)
            total_price = sum(qty * price for _, qty, price in items)

            order = Order(
                restaurant_id=restaurant.id,
                farmer_id=farmer.id,
                status=status,
                total_price=total_price,
                created_at=created_at
            )
            db.session.add(order)
            db.session.flush()  # get order.id

            for crop_name, qty, price in items:
                crop = get_crop(crop_name)
                if not crop:
                    continue
                db.session.add(OrderItem(
                    order_id=order.id,
                    crop_id=crop.id,
                    quantity=qty,
                    price_at_time=price
                ))

            return order

        orders = [
            # Recent delivered orders (good for revenue trend)
            create_order(
                restaurant=restaurant1,
                farmer=farmer1,
                items=[
                    ("Tomatoes", 50, 42.0),
                    ("Carrots", 30, 36.0),
                ],
                status="Delivered",
                days_ago=3
            ),
            create_order(
                restaurant=restaurant2,
                farmer=farmer2,
                items=[
                    ("Organic Spinach", 25, 82.0),
                    ("Basmati Rice", 40, 97.0),
                ],
                status="Delivered",
                days_ago=10
            ),
            create_order(
                restaurant=restaurant3,
                farmer=farmer2,
                items=[
                    ("Mangoes (Alphonso)", 60, 125.0),
                ],
                status="Delivered",
                days_ago=20
            ),

            # Mixed statuses for pipeline charts / cards
            create_order(
                restaurant=restaurant1,
                farmer=farmer2,
                items=[
                    ("Turmeric", 15, 205.0),
                    ("Red Chilies", 10, 185.0),
                ],
                status="Accepted",
                days_ago=5
            ),
            create_order(
                restaurant=restaurant2,
                farmer=farmer1,
                items=[
                    ("Tomatoes", 80, 41.0),
                ],
                status="Out for delivery",
                days_ago=1
            ),
            create_order(
                restaurant=restaurant3,
                farmer=farmer1,
                items=[
                    ("Wheat", 100, 57.0),
                ],
                status="Pending",
                days_ago=0
            ),
            create_order(
                restaurant=restaurant1,
                farmer=farmer2,
                items=[
                    ("Mangoes (Alphonso)", 20, 122.0),
                ],
                status="Rejected",
                days_ago=15
            ),

            # Older orders (for 12-month admin analytics)
            create_order(
                restaurant=restaurant2,
                farmer=farmer2,
                items=[
                    ("Basmati Rice", 60, 96.0),
                    ("Turmeric", 10, 198.0),
                ],
                status="Delivered",
                days_ago=90
            ),
        ]

        db.session.commit()
        print(f"Orders created: {Order.query.count()}")
        print(f"Order items created: {OrderItem.query.count()}")

        print("\n=== SAMPLE DATA SEEDED SUCCESSFULLY ===")
        print("Admin login:")
        print("  Email: admin@harvesthub.test")
        print("  Password: admin123")
        print("\nFarmers:")
        print("  Email: contact@greenfields.test | Password: farmer123")
        print("  Email: info@sunnyvale.test    | Password: farmer123")
        print("\nRestaurants:")
        print("  contact@tastybites.test  | restaurant123")
        print("  info@greenkitchen.test   | restaurant123")
        print("  hello@spiceroute.test    | restaurant123")
        print("=======================================")


if __name__ == "__main__":
    seed_sample_data()
