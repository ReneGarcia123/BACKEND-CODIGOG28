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
    
#cambiar contraseña
@auth_bp.route("/cambiar-password", methods=['POST'])
@jwt_required()
def cambiar_password():
    try:
        usuario_id=int(get_jwt_identity())
        payload=request.get_json()

        if not payload.get('password_actual'):
            return jsonify({'ok':False, 'message':'El campo password_actual es requerido'}),400
        
        if not payload.get('password_nuevo'):
            return jsonify({'ok':False, 'message':'El campo password_nuevo es requerido'}),400

        if not payload .get('password_confirmacion'):
            return jsonify({'ok':False, 'message':'El campo password_confirmacion es requerido'}),400
        
        #validar mínimo 6 caracteres para la nueva contraseña
        if len(payload.get('password_nuevo'))<6:
            return jsonify({'ok':False, 'message':'La nueva contraseña debe tener al menos 6 caracteres'}),400

        #validar que la contraseña nueva sea diferente a la actual
        if payload.get('password_nuevo')==payload.get('password_actual'):
            return jsonify({'ok':False, 'message':'La nueva contraseña debe ser diferente a la actual'}),400
        
        #validar que la contraseña de confirmación coincida con la nueva contraseña
        if payload.get('password_nuevo')!=payload.get('password_confirmacion'):
            return jsonify({'ok':False, 'message':'La contraseña de confirmación no coincide con la nueva contraseña'}),400
        
        usuario=Usuario.query.get(usuario_id)
        if not usuario:
            return jsonify({'ok':False, 'message':'Usuario no encontrado'}),404
        
        if not check_password_hash(usuario.password, payload.get('password_actual')):
            return jsonify({'ok':False, 'message':'La contraseña actual es incorrecta'}),401
        
        usuario.password=generate_password_hash(payload.get('password_nuevo'))
        db.session.commit()

        return jsonify({'ok':True, 'message':'Contraseña cambiada exitosamente'})

    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500