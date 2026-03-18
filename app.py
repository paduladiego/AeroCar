import os
from flask import Flask
from dotenv import load_dotenv
from flask_migrate import Migrate

from models import db

migrate = Migrate()

def create_app():
    # Load environment variables dynamically based on the skill
    load_dotenv()

    app = Flask(__name__)
    
    # App Configurations Setup
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Initialize Application Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Register blueprints when created (e.g. routes/facilities.py)

    @app.route('/health')
    def health_check():
        return {"status": "ok", "module": "AeroCar API"}, 200

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000)
