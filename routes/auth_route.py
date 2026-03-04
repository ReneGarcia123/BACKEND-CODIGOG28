from flask import Blueprint,jsonify,request, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import Usuario
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from extensions import db


#crear un blueprint para auth
auth_bp=Blueprint('auth', __name__, url_prefix='/api/auth')

#creacion de usuarios
@auth_bp.route("/registro", methods=['POST'])
def registro():
    try:
        payload=request.get_json()
        email=payload.get('email')
        password=payload.get('password')

        #validar que el campo nombre este presente
        if not payload.get('nombre'):
            return jsonify({'ok':False, 'message':'El campo nombre es requerido'}),400
        
        #validar que el campo email este presente
        if not payload.get('email'):
            return jsonify({'ok':False, 'message':'El campo email es requerido'}),400
        
        #validar que el campo password este presente
        if not payload.get('password'):
            return jsonify({'ok':False, 'message':'El campo password es requerido'}),400
        
        #validar que el email no esté registrado ya
        usuario_existente=Usuario.query.filter_by(email=payload.get('email')).first()
        if usuario_existente:
            return jsonify({'ok':False, 'message':'El email ya está registrado'}),400   
        
        #encriptar la contraseña antes de guardarla
        password_hash=generate_password_hash(payload.get('password'))

        #si no llego a los if anteriores, crear el usuario
        nuevo_usuario=Usuario(
            nombre=payload.get('nombre'),
            email=payload.get('email'),
            password=password_hash
        )

        db.session.add(nuevo_usuario)
        db.session.commit()

        #crear un token de acceso para el nuevo usuario
        access_token=create_access_token(identity=str(nuevo_usuario.id))


        return jsonify({'ok':True, 
                        'message':'Usuario registrado',
                        'data':nuevo_usuario.to_dict(),
                        'access_token':access_token
                        }),201
        
    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500


#login de usuarios
@auth_bp.route("/login", methods=['POST'])
def login():
    try:
        payload=request.get_json()
        email=payload.get('email')
        password=payload.get('password')

        #validar que el campo email este presente
        if not payload.get('email'):
            return jsonify({'ok':False, 'message':'El campo email es requerido'}),400
        
        #validar que el campo password este presente
        if not payload.get('password'):
            return jsonify({'ok':False, 'message':'El campo password es requerido'}),400
        
        #validar que el email esté registrado
        usuario=Usuario.query.filter_by(email=payload.get('email')).first()
        
        if not usuario or not check_password_hash(usuario.password, payload.get('password')):
            return jsonify({'ok':False, 'message':'Email o contraseña incorrectos'}),401
        
        #crear un token de acceso para el usuario
        access_token=create_access_token(identity=str(usuario.id))

        #si no llego a los if anteriores, login exitoso
        return jsonify({'ok':True, 
                        'message':'Login exitoso',
                        'data':usuario.to_dict(),
                        'access_token':access_token})

    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500