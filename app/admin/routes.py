from flask import Blueprint, request, jsonify
from app import db
from app.models import User, Crop, Order
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/api/admin/users', methods=['GET'])
@jwt_required()
def get_all_users():
    """
    Get all users.
    """
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({"msg": "Access forbidden: Admins only"}), 403
        
    users = User.query.all()
    return jsonify([user.to_dict() for user in users]), 200

@admin_bp.route('/api/admin/stats', methods=['GET'])
@jwt_required()
def get_stats():
    """
    Get system statistics.
    """
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({"msg": "Access forbidden: Admins only"}), 403
        
    total_users = User.query.count()
    total_farmers = User.query.filter_by(role='farmer').count()
    total_restaurants = User.query.filter_by(role='restaurant').count()
    total_crops = Crop.query.count()
    total_orders = Order.query.count()
    
    # Calculate total revenue (sum of all order totals)
    # In a real app, we might filter by 'Delivered' or 'Accepted' status
    orders = Order.query.all()
    total_revenue = sum(o.total_price for o in orders)
    
    return jsonify({
        "total_users": total_users,
        "total_farmers": total_farmers,
        "total_restaurants": total_restaurants,
        "total_crops": total_crops,
        "total_orders": total_orders,
        "total_revenue": total_revenue
    }), 200

@admin_bp.route('/api/admin/analytics', methods=['GET'])
@jwt_required()
def get_admin_analytics():
    """
    Get comprehensive analytics for admin dashboard.
    Returns platform revenue trend, user growth, orders by category, and crop demand.
    """
    from sqlalchemy import func, extract
    from datetime import datetime, timedelta
    
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({"msg": "Access forbidden: Admins only"}), 403
    
    # Get last 12 months revenue trend
    twelve_months_ago = datetime.utcnow() - timedelta(days=365)
    monthly_revenue = db.session.query(
        extract('month', Order.created_at).label('month'),
        extract('year', Order.created_at).label('year'),
        func.sum(Order.total_price).label('revenue')
    ).filter(
        Order.created_at >= twelve_months_ago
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
    
    # Get user growth over time (farmers + restaurants)
    user_growth = db.session.query(
        extract('month', User.id).label('month'),
        func.count(User.id).label('count')
    ).filter(User.role.in_(['farmer', 'restaurant'])
    ).group_by(extract('month', User.id)).all()
    
    # Get total farmers and restaurants by month for last 12 months
    farmers_by_month = []
    restaurants_by_month = []
    
    for i in range(12):
        month_start = datetime.utcnow() - timedelta(days=30*(11-i))
        farmers_count = User.query.filter(
            User.role == 'farmer',
            User.id <= 1000  # Simplified - in real app use created_at
        ).count()
        restaurants_count = User.query.filter(
            User.role == 'restaurant',
            User.id <= 1000
        ).count()
        
        month_num = month_start.month
        year = month_start.year
        farmers_by_month.append({"month": month_num, "year": year, "count": farmers_count})
        restaurants_by_month.append({"month": month_num, "year": year, "count": restaurants_count})
    
    # Get orders by crop category
    from app.models import OrderItem
    orders_by_category = db.session.query(
        Crop.category,
        func.count(OrderItem.id).label('order_count')
    ).join(OrderItem, Crop.id == OrderItem.crop_id
    ).group_by(Crop.category).all()
    
    category_orders = [
        {"category": row.category, "count": row.order_count}
        for row in orders_by_category
    ]
    
    # Get top 10 most demanded crops
    top_crops = db.session.query(
        Crop.name,
        func.sum(OrderItem.quantity).label('total_demanded')
    ).join(OrderItem, Crop.id == OrderItem.crop_id
    ).group_by(Crop.name
    ).order_by(func.sum(OrderItem.quantity).desc()
    ).limit(10).all()
    
    crop_demand = [
        {"crop": row.name, "quantity": float(row.total_demanded)}
        for row in top_crops
    ]
    
    # Get statistics
    total_farmers = User.query.filter_by(role='farmer').count()
    total_restaurants = User.query.filter_by(role='restaurant').count()
    
    return jsonify({
        "revenue_trend": revenue_trend,
        "user_growth": {
            "farmers": farmers_by_month,
            "restaurants": restaurants_by_month
        },
        "orders_by_category": category_orders,
        "top_demanded_crops": crop_demand,
        "current_stats": {
            "farmers": total_farmers,
            "restaurants": total_restaurants,
            "active_crops": Crop.query.filter(Crop.quantity > 0).count()
        }
    }), 200

@admin_bp.route('/api/admin/crops/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_crop_as_admin(id):
    """
    Admin can delete any crop (moderation).
    """
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({"msg": "Access forbidden: Admins only"}), 403
        
    crop = Crop.query.get_or_404(id)
    try:
        db.session.delete(crop)
        db.session.commit()
        return jsonify({"msg": "Crop deleted by admin"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Error deleting crop: {str(e)}"}), 500
