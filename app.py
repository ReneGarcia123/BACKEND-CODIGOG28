from flask import Flask
from config import config
from extensions import db, migrate, jwt
from routes import auth_bp, tareas_bp


def create_app(config_name="default"):
    #__name__= clase principal __main__
    app=Flask(__name__)

    #cargar la configuración
    app.config.from_object(config[config_name])
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    
    #importar rutas
    app.register_blueprint(auth_bp)
    app.register_blueprint(tareas_bp)

    return app

if __name__=="__main__":
    app=create_app("development")
    app.run(debug=True)
