from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from .config import Config
from .database.connection import connect_to_mongodb, test_connection


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    jwt = JWTManager(app)
    
    # Initialize MongoDB connection
    with app.app_context():
        connect_to_mongodb()
        test_connection()

    CORS(app,
         origins="*",
         supports_credentials=True,
         allow_headers=["Content-Type", "Authorization"],
         methods=["GET", "POST", "OPTIONS", "PUT", "DELETE", "PATCH"],
         max_age=3600
         )

    # Create upload directory if it doesn't exist
    import os
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Register blueprints from single routes file
    from .routes.routes import auth_bp, colleges_bp, uploads_bp, compare_bp, reviews_bp, admin_bp, dashboard_bp
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(colleges_bp, url_prefix='/api/colleges')
    app.register_blueprint(uploads_bp, url_prefix='/api/uploads')
    app.register_blueprint(compare_bp, url_prefix='/api/compare')
    app.register_blueprint(reviews_bp, url_prefix='/api/reviews')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    
    # Additional blueprints (will be added in later stages)
    # from .routes import reviews_bp
    # app.register_blueprint(reviews_bp, url_prefix='/api/reviews')

    return app
