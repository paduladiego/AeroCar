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
    
    # Padrão Aero: Injeção de Versão e Ambiente
    base_version = 'v1.0.0'
    app_suffix = os.getenv('APP_SUFFIX', '')
    app.config['APP_VERSION'] = os.getenv('APP_VERSION', f"{base_version}{app_suffix}")
    app.config['APP_ENV'] = os.getenv('APP_ENV', 'DEV')
    app.config['ENABLE_SSO'] = os.getenv('ENABLE_SSO', 'False')
    
    # Padrão Aero: Forçar recarregamento de templates em desenvolvimento
    app.config['TEMPLATES_AUTO_RELOAD'] = True
    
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
        from flask import redirect, url_for, session
        if 'user_id' in session:
            role = session.get('user_role', '')
            if 'MGR' in role or 'ADMIN' in role:
                return redirect(url_for('dashboard.index'))
            return redirect(url_for('carpool.find_rides'))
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
            
        from utils.security import generate_password_hash
        admin = User.query.filter_by(username="admin").first()
        if not admin:
            admin = User(
                full_name="Aero Administrator",
                username="admin",
                email="admin@aerocorp.mock",
                role=UserRole.ADMIN_L5,
                driver_status=DriverStatus.NONE,
                unit_id=unit.id
            )
            db.session.add(admin)
        
        # Sempre atualiza a senha para garantir o uso do novo Argon2 + Pepper
        admin.password_hash = generate_password_hash("admin123")
        db.session.commit()
        print("🚀 Sistema inicializado/atualizado com sucesso! Acesse com user: 'admin' e senha: 'admin123'")

    @app.route('/test_routes')
    def test_routes():
        return [str(rule) for rule in app.url_map.iter_rules()]

    @app.route('/health')
    def health_check():
        return {"status": "ok", "module": "AeroCar API"}, 200

    @app.route('/getAToken')
    def get_a_token():
        from routes.auth import handle_sso_callback
        return handle_sso_callback()

    return app

if __name__ == '__main__':
    app = create_app()
    # Ativando modo debug para auto-reload de código e templates
    app.run(host='0.0.0.0', port=5000, debug=True)
