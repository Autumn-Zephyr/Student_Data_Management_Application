from flask import Flask, session
from flask_session import Session  # Add this import
from flask_login import LoginManager
from backend.models import db, User
from backend.routes import auth_bp
from backend.administrator import admin_bp
from backend.teachers import teacher_bp

app = Flask(__name__, 
    template_folder='templates',
    static_folder='static')

app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)  # Initialize Flask-Session
app.config['PERMANENT_SESSION_LIFETIME'] = 1800  # 30 minutes session timeout

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Register blueprints directly
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(teacher_bp, url_prefix='/teacher')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        if not User.query.first():
            from werkzeug.security import generate_password_hash
            default_admin = User(
                email='administrator@xyzschool.com',
                password=generate_password_hash('admin@xyz', method='pbkdf2:sha256'),
                user_type='admin'
            )
            db.session.add(default_admin)
            db.session.commit()
            print('Default admin user created!')

    app.run(debug=True)
