from .auth import auth_bp
from .colleges import colleges_bp
from .uploads import uploads_bp
from .compare import compare_bp
from .reviews import reviews_bp
from .admin import admin_bp
from .dashboard import dashboard_bp

__all__ = ['auth_bp', 'colleges_bp', 'uploads_bp', 'compare_bp', 'reviews_bp', 'admin_bp', 'dashboard_bp']