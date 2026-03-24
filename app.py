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
    app.config['APP_VERSION'] = os.getenv('APP_VERSION', '1.0.0-BETA')
    app.config['APP_ENV'] = os.getenv('APP_ENV', 'Development')
    app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', '/storage/documents/')
    
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize Application Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    # Register blueprints when created (e.g. routes/facilities.py)
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.facilities import facilities_bp
    from routes.reservations import reservations_bp
    from routes.carpool import carpool_bp
    from routes.incidents import incidents_bp
    from routes.auditing import auditing_bp
    from routes.admin import admin_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(facilities_bp)
    app.register_blueprint(reservations_bp)
    app.register_blueprint(carpool_bp)
    app.register_blueprint(incidents_bp)
    app.register_blueprint(auditing_bp)
    app.register_blueprint(admin_bp)

    @app.route('/')
    def index():
        from flask import redirect, url_for
        return redirect(url_for('auth.login'))

    @app.context_processor
    def inject_globals():
        return {
            'APP_VERSION': app.config['APP_VERSION'],
            'APP_ENV': app.config['APP_ENV']
        }

    # Initialize Background Scheduler
    from utils.scheduler import init_scheduler
    if os.environ.get('WERKZEUG_RUN_MAIN') != 'true': # Prevent double startup in reloader
        init_scheduler(app)

    # Register CLI Commands
    @app.cli.command("bootstrap")
    def bootstrap_command():
        """Inicializa a primeira Unidade e o usuário de Administração global."""
        from models import Unit, User, UserRole, DriverStatus
        
        unit = Unit.query.filter_by(name="Matriz (São Paulo)").first()
        if not unit:
            unit = Unit(name="Matriz (São Paulo)")
            db.session.add(unit)
            db.session.commit()
            
        from werkzeug.security import generate_password_hash
        admin = User.query.filter_by(username="admin").first()
        if not admin:
            admin = User(
                full_name="Aero Administrator",
                username="admin",
                email="admin@aerocorp.mock",
                password_hash=generate_password_hash("admin123"),
                role=UserRole.ADMIN_L5,
                driver_status=DriverStatus.NONE,
                unit_id=unit.id
            )
            db.session.add(admin)
            db.session.commit()
            print("🚀 Sistema inicializado com sucesso! Acesse com user: 'admin' e senha: 'admin123'")
        else:
            print("⚠️ Sistema já estava inicializado. Nenhum dado foi duplicado.")

    @app.route('/test_routes')
    def test_routes():
        return [str(rule) for rule in app.url_map.iter_rules()]

    @app.route('/health')
    def health_check():
        return {"status": "ok", "module": "AeroCar API"}, 200

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000)
