from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
import os

# Initialize extensions
db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = 'dev-secret-key-change-in-prod'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///agms.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = 'jwt-secret-key-change-in-prod'
    
    # Initialize extensions with app
    db.init_app(app)
    jwt.init_app(app)
    
    # Register Blueprints
    from .auth.routes import auth_bp
    from .farmer.routes import farmer_bp
    from .restaurant.routes import restaurant_bp
    from .admin.routes import admin_bp
    from .chatbot.routes import chatbot_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(farmer_bp)
    app.register_blueprint(restaurant_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(chatbot_bp)
    
    # HTML Routes (serving templates)
    @app.route('/')
    def index():
        return render_template('login.html')
    
    @app.route('/login.html')
    def login_page():
        return render_template('login.html')
    
    @app.route('/register.html')
    def register_page():
        return render_template('register.html')
    
    @app.route('/farmer/dashboard.html')
    def farmer_dashboard():
        return render_template('farmer/dashboard.html')
    
    @app.route('/restaurant/dashboard.html')
    def restaurant_dashboard():
        return render_template('restaurant/dashboard.html')
    
    @app.route('/admin/dashboard.html')
    def admin_dashboard():
        return render_template('admin/dashboard.html')
    
    # Create Database Tables
    with app.app_context():
        db.create_all()
        
    return app
