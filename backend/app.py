from flask import Flask
from config import Config
from extensions import db, jwt, cors, celery

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app)
    
    # Initialize Celery configuration to the celery instance
    celery.conf.update(app.config)
    
    from routes_auth import auth_bp
    from routes_admin import admin_bp
    from routes_company import company_bp
    from routes_student import student_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(company_bp)
    app.register_blueprint(student_bp)
    
    @app.route('/health')
    def health():
        return {'status': 'OK', 'message': 'PPA API is running'}

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
