from flask import Flask
from app.models.database import init_db
from app.routes.books import books_bp

def create_app():
    import os
    template_dir = os.path.join(os.path.dirname(__file__), 'templates')
    static_dir = os.path.join(os.path.dirname(__file__), 'static')
    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
    app.secret_key = "super_secret_key_for_book_app"
    
    # Initialize database
    with app.app_context():
        init_db()
    
    # Register blueprints
    app.register_blueprint(books_bp)
    
    return app

