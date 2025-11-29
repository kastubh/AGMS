from flask import Blueprint, request, jsonify
from app import db
from app.models import Crop, Order, OrderItem, User
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from datetime import datetime

restaurant_bp = Blueprint('restaurant', __name__)

@restaurant_bp.route('/api/crops', methods=['GET'])
def get_all_crops():
    """
    Browse all available crops with filters.
    Query Params: category, min_price, max_price, search (name)
    """
    # No JWT required for browsing? Or maybe yes. Let's require it for consistency or make it public.
    # Requirement says "Register and login... Browse crops". So maybe login required.
    # But for a better UX, browsing could be public. Let's stick to requirement: "Restaurant... Browse crops".
    # We'll make it public for now to allow easier testing, or just require auth. Let's require auth.
    
    query = Crop.query.filter(Crop.quantity > 0) # Only show available crops
    
    category = request.args.get('category')
    min_price = request.args.get('min_price')
    max_price = request.args.get('max_price')
    search = request.args.get('search')
    
    if category:
        query = query.filter(Crop.category == category)
    if min_price:
        query = query.filter(Crop.price >= float(min_price))
    if max_price:
        query = query.filter(Crop.price <= float(max_price))
    if search:
        query = query.filter(Crop.name.ilike(f'%{search}%'))
        
    crops = query.all()
    return jsonify([crop.to_dict() for crop in crops]), 200

@restaurant_bp.route('/api/crops/<int:id>', methods=['GET'])
def get_crop_details(id):
    """
    Get details of a specific crop.
    """
    crop = Crop.query.get_or_404(id)
    return jsonify(crop.to_dict()), 200

@restaurant_bp.route('/api/orders', methods=['POST'])
@jwt_required()
def place_order():
    """
    Place an order.
    Expects JSON: { "items": [ { "crop_id": 1, "quantity": 5 }, ... ] }
    """
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('role') != 'restaurant':
        return jsonify({"msg": "Access forbidden: Restaurants only"}), 403
        
    data = request.get_json()
    if not data or not data.get('items'):
        return jsonify({"msg": "No items in order"}), 400
        
    items = data['items']
    
    # Group items by farmer to create separate orders per farmer
    # Structure: { farmer_id: [ { crop, quantity } ] }
    orders_by_farmer = {}
    
    for item in items:
        crop_id = item.get('crop_id')
        quantity = float(item.get('quantity', 0))
        
        if quantity <= 0:
            return jsonify({"msg": f"Invalid quantity for crop {crop_id}"}), 400
            
        crop = Crop.query.get(crop_id)
        if not crop:
            return jsonify({"msg": f"Crop {crop_id} not found"}), 404
            
        if crop.quantity < quantity:
            return jsonify({"msg": f"Insufficient stock for {crop.name}. Available: {crop.quantity}"}), 400
            
        if crop.farmer_id not in orders_by_farmer:
            orders_by_farmer[crop.farmer_id] = []
        
        orders_by_farmer[crop.farmer_id].append({
            "crop": crop,
            "quantity": quantity
        })
        
    created_orders = []
    
    try:
        for farmer_id, order_items in orders_by_farmer.items():
            total_price = sum(item['crop'].price * item['quantity'] for item in order_items)
            
            new_order = Order(
                restaurant_id=current_user_id,
                farmer_id=farmer_id,
                total_price=total_price,
                status='Pending'
            )
            db.session.add(new_order)
            db.session.flush() # Get ID
            
            for item in order_items:
                crop = item['crop']
                qty = item['quantity']
                
                # Deduct stock
                crop.quantity -= qty
                
                order_item = OrderItem(
                    order_id=new_order.id,
                    crop_id=crop.id,
                    quantity=qty,
                    price_at_time=crop.price
                )
                db.session.add(order_item)
            
            created_orders.append(new_order)
            
        db.session.commit()
        return jsonify({"msg": "Orders placed successfully", "order_ids": [o.id for o in created_orders]}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Error placing order: {str(e)}"}), 500

@restaurant_bp.route('/api/my-orders', methods=['GET'])
@jwt_required()
def get_my_orders():
    """
    Get order history for the restaurant.
    """
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('role') != 'restaurant':
        return jsonify({"msg": "Access forbidden: Restaurants only"}), 403
        
    orders = Order.query.filter_by(restaurant_id=current_user_id).order_by(Order.created_at.desc()).all()
    return jsonify([order.to_dict() for order in orders]), 200

@restaurant_bp.route('/api/restaurants/analytics', methods=['GET'])
@jwt_required()
def get_restaurant_analytics():
    """
    Get analytics data for restaurant dashboard charts.
    Returns order history timeline, spending by category, top suppliers, and delivery metrics.
    """
    from sqlalchemy import func, extract
    from datetime import datetime, timedelta
    
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('role') != 'restaurant':
        return jsonify({"msg": "Access forbidden: Restaurants only"}), 403
    
    # Get last 30 days order history  
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    daily_orders = db.session.query(
        func.date(Order.created_at).label('date'),
        func.count(Order.id).label('count'),
        func.sum(Order.total_price).label('total')
    ).filter(
        Order.restaurant_id == current_user_id,
        Order.created_at >= thirty_days_ago
    ).group_by(func.date(Order.created_at)
    ).order_by(func.date(Order.created_at)).all()
    
    order_timeline = [
        {
            "date": row.date.strftime('%Y-%m-%d') if row.date else '',
            "count": row.count,
            "total": float(row.total) if row.total else 0
        }
        for row in daily_orders
    ]
    
    # Get spending breakdown by crop category
    spending_by_category = db.session.query(
        Crop.category,
        func.sum(OrderItem.price_at_time * OrderItem.quantity).label('total_spent')
    ).join(OrderItem, Crop.id == OrderItem.crop_id
    ).join(Order, OrderItem.order_id == Order.id
    ).filter(Order.restaurant_id == current_user_id
    ).group_by(Crop.category).all()
    
    category_spending = [
        {"category": row.category, "amount": float(row.total_spent)}
        for row in spending_by_category
    ]
    
    # Get top 5 suppliers (farmers) by order count
    top_suppliers = db.session.query(
        User.username,
        func.count(Order.id).label('order_count'),
        func.sum(Order.total_price).label('total_spent')
    ).join(Order, User.id == Order.farmer_id
    ).filter(Order.restaurant_id == current_user_id
    ).group_by(User.id, User.username
    ).order_by(func.count(Order.id).desc()
    ).limit(5).all()
    
    supplier_ranking = [
        {
            "supplier": row.username,
            "orders": row.order_count,
            "total": float(row.total_spent)
        }
        for row in top_suppliers
    ]
    
    # Get delivery success rate
    total_orders = Order.query.filter_by(restaurant_id=current_user_id).count()
    delivered_orders = Order.query.filter_by(
        restaurant_id=current_user_id,
        status='Delivered'
    ).count()
    
    success_rate = (delivered_orders / total_orders * 100) if total_orders > 0 else 0
    
    return jsonify({
        "order_timeline": order_timeline,
        "spending_by_category": category_spending,
        "top_suppliers": supplier_ranking,
        "delivery_success_rate": round(success_rate, 2),
        "total_orders": total_orders,
        "delivered_orders": delivered_orders
    }), 200
