from flask import Blueprint, request, jsonify
from app import db
from app.models import Crop, Order, User
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

farmer_bp = Blueprint('farmer', __name__)

@farmer_bp.route('/api/farmers/crops', methods=['POST'])
@jwt_required()
def add_crop():
    """
    Add a new crop listing.
    Expects JSON: { "name": "...", "category": "...", "price": 10.0, "quantity": 100, "description": "...", "image_url": "..." }
    """
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('role') != 'farmer':
        return jsonify({"msg": "Access forbidden: Farmers only"}), 403
        
    data = request.get_json()
    
    # Validation
    if not data or not data.get('name') or not data.get('price') or not data.get('quantity'):
        return jsonify({"msg": "Missing required fields"}), 400
        
    if float(data['price']) < 0 or float(data['quantity']) < 0:
        return jsonify({"msg": "Price and quantity must be non-negative"}), 400
        
    new_crop = Crop(
        farmer_id=current_user_id,
        name=data['name'],
        category=data.get('category', 'General'),
        price=float(data['price']),
        quantity=float(data['quantity']),
        description=data.get('description', ''),
        image_url=data.get('image_url', '')
    )
    
    try:
        db.session.add(new_crop)
        db.session.commit()
        return jsonify({"msg": "Crop added successfully", "crop": new_crop.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Error adding crop: {str(e)}"}), 500

@farmer_bp.route('/api/farmers/crops', methods=['GET'])
@jwt_required()
def get_my_crops():
    """
    Get all crops listed by the logged-in farmer.
    """
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('role') != 'farmer':
        return jsonify({"msg": "Access forbidden: Farmers only"}), 403
        
    crops = Crop.query.filter_by(farmer_id=current_user_id).all()
    return jsonify([crop.to_dict() for crop in crops]), 200

@farmer_bp.route('/api/farmers/crops/<int:id>', methods=['PUT', 'DELETE'])
@jwt_required()
def manage_crop(id):
    """
    Update or Delete a crop.
    """
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('role') != 'farmer':
        return jsonify({"msg": "Access forbidden: Farmers only"}), 403
        
    crop = Crop.query.get_or_404(id)
    
    if str(crop.farmer_id) != str(current_user_id):
        return jsonify({"msg": "You do not own this crop"}), 403
        
    if request.method == 'DELETE':
        try:
            db.session.delete(crop)
            db.session.commit()
            return jsonify({"msg": "Crop deleted successfully"}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({"msg": f"Error deleting crop: {str(e)}"}), 500
            
    elif request.method == 'PUT':
        data = request.get_json()
        if not data:
             return jsonify({"msg": "No data provided"}), 400
             
        if 'name' in data: crop.name = data['name']
        if 'category' in data: crop.category = data['category']
        if 'price' in data: crop.price = float(data['price'])
        if 'quantity' in data: crop.quantity = float(data['quantity'])
        if 'description' in data: crop.description = data['description']
        if 'image_url' in data: crop.image_url = data['image_url']
        
        try:
            db.session.commit()
            return jsonify({"msg": "Crop updated successfully", "crop": crop.to_dict()}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({"msg": f"Error updating crop: {str(e)}"}), 500

@farmer_bp.route('/api/farmers/orders', methods=['GET'])
@jwt_required()
def get_incoming_orders():
    """
    Get orders placed for this farmer's crops.
    """
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('role') != 'farmer':
        return jsonify({"msg": "Access forbidden: Farmers only"}), 403
        
    orders = Order.query.filter_by(farmer_id=current_user_id).order_by(Order.created_at.desc()).all()
    return jsonify([order.to_dict() for order in orders]), 200

@farmer_bp.route('/api/farmers/orders/<int:id>/status', methods=['PUT'])
@jwt_required()
def update_order_status(id):
    """
    Update order status (e.g., Pending -> Accepted -> Out for delivery -> Delivered).
    Expects JSON: { "status": "..." }
    """
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('role') != 'farmer':
        return jsonify({"msg": "Access forbidden: Farmers only"}), 403
        
    order = Order.query.get_or_404(id)
    
    if str(order.farmer_id) != str(current_user_id):
        return jsonify({"msg": "You do not own this order"}), 403
        
    data = request.get_json()
    new_status = data.get('status')
    
    valid_statuses = ['Pending', 'Accepted', 'Out for delivery', 'Delivered', 'Rejected']
    if new_status not in valid_statuses:
        return jsonify({"msg": "Invalid status"}), 400
        
    order.status = new_status
    
    try:
        db.session.commit()
        return jsonify({"msg": "Order status updated", "order": order.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Error updating order: {str(e)}"}), 500

@farmer_bp.route('/api/farmers/analytics', methods=['GET'])
@jwt_required()
def get_farmer_analytics():
    """
    Get analytics data for farmer dashboard charts.
    Returns revenue trends, top crops, order status breakdown, and stock levels.
    """
    from sqlalchemy import func, extract
    from datetime import datetime, timedelta
    
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('role') != 'farmer':
        return jsonify({"msg": "Access forbidden: Farmers only"}), 403
    
    # Get last 6 months revenue trend
    six_months_ago = datetime.utcnow() - timedelta(days=180)
    monthly_revenue = db.session.query(
        extract('month', Order.created_at).label('month'),
        extract('year', Order.created_at).label('year'),
        func.sum(Order.total_price).label('revenue')
    ).filter(
        Order.farmer_id == current_user_id,
        Order.created_at >= six_months_ago,
        Order.status.in_(['Accepted', 'Out for delivery', 'Delivered'])
    ).group_by(
        extract('year', Order.created_at),
        extract('month', Order.created_at)
    ).order_by(
        extract('year', Order.created_at),
        extract('month', Order.created_at)
    ).all()
    
    revenue_trend = [
        {"month": int(row.month), "year": int(row.year), "revenue": float(row.revenue)}
        for row in monthly_revenue
    ]
    
    # Get top 5 selling crops
    from app.models import OrderItem
    top_crops = db.session.query(
        Crop.name,
        func.sum(OrderItem.quantity).label('total_sold')
    ).join(OrderItem, Crop.id == OrderItem.crop_id
    ).filter(Crop.farmer_id == current_user_id
    ).group_by(Crop.name
    ).order_by(func.sum(OrderItem.quantity).desc()
    ).limit(5).all()
    
    top_selling = [
        {"name": row.name, "quantity": float(row.total_sold)}
        for row in top_crops
    ]
    
    # Get order status breakdown
    order_status = db.session.query(
        Order.status,
        func.count(Order.id).label('count')
    ).filter(Order.farmer_id == current_user_id
    ).group_by(Order.status).all()
    
    status_breakdown = [
        {"status": row.status, "count": row.count}
        for row in order_status
    ]
    
    # Get stock levels by category
    stock_by_category = db.session.query(
        Crop.category,
        func.sum(Crop.quantity).label('total_stock')
    ).filter(Crop.farmer_id == current_user_id
    ).group_by(Crop.category).all()
    
    stock_levels = [
        {"category": row.category, "stock": float(row.total_stock)}
        for row in stock_by_category
    ]
    
    return jsonify({
        "revenue_trend": revenue_trend,
        "top_selling_crops": top_selling,
        "order_status_breakdown": status_breakdown,
        "stock_levels": stock_levels
    }), 200
