from flask import Flask,jsonify, request,session
import os 
from dotenv import load_dotenv

#encriptar contraseñas
from werkzeug.security import generate_password_hash, check_password_hash

#importar db y tablas
from models import db, Tarea, Usuario

#importar FLASK-MIGRATE
from flask_migrate import Migrate

#cargar variables de entorno
load_dotenv()

#__name__= clase principal __main__
app=Flask(__name__)

#configurar la base de datos
app.config['SQLALCHEMY_DATABASE_URI']=os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False
app.config['SECRET_KEY']=os.getenv('SECRET_KEY')
db.init_app(app)

#instanciar migrate
migrate=Migrate(app, db)

#ver tareas
@app.route("/api/tareas")
def obtener_tareas():
    try:
        #obtener el id de usuario en session
        usuario_id=session.get('usuario_id')
        
        #listar todas las tareas:
        #tareas=Tarea.query.all()

        #listar solo las tareas del usuario logueado
        tareas=Tarea.query.filter_by(usuario_id=usuario_id).all()

        return jsonify({
            'ok':True,
            'data':[tarea.to_dict(True) for tarea in tareas]
        })

    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500

#ver una tarea
@app.route("/api/tareas/<int:id>")
def obtener_tarea(id):
    try:
        tarea=Tarea.query.get(id)
        if tarea:
            return jsonify({'ok':True, 'data':tarea.to_dict()})
        else:
            return jsonify({'ok':False, 'message':'Tarea no encontrada'}),404

    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500

#crear una tarea
@app.route("/api/tareas", methods=['POST'])
def crear_tarea():
    try:
        payload=request.get_json()

        #validar que el campo titulo este presente
        if not payload.get('titulo'):
            return jsonify({'ok':False, 'message':'El campo titulo es requerido'}),400
        
        #si no hay un id de usuario
        if not payload.get('usuario_id'):
            return jsonify({'ok':False, 'message':'La tarea debe estar asociada a un usuario'}),400
        
        nueva_tarea=Tarea(
            titulo=payload['titulo'],
            descripcion=payload.get('descripcion'),
            categoria=payload.get('categoria',''),
            usuario_id=payload['usuario_id']
            )

        db.session.add(nueva_tarea)
        db.session.commit()
        return jsonify({'ok':True, 'message':'Tarea creada','data':nueva_tarea.to_dict()}),201

    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500
    
#actualizar una tarea
@app.route("/api/tareas/<int:id>", methods=['PUT'])
def actualizar_tarea(id):
    try:
        payload=request.get_json()
        tarea=Tarea.query.get(id)

        #tarea no encontrada
        if tarea is None:
            return jsonify({'ok':False, 'message':'Tarea no encontrada'}),404
        
        #tarea encontrada, actualizar campos
        if tarea:
            tarea.titulo=payload.get('titulo', tarea.titulo)
            tarea.completo=payload.get('completo', tarea.completo)
            db.session.commit()
            return jsonify({'ok':True, 'message':'Tarea actualizada','data':tarea.to_dict()})
        else:
            return jsonify({'ok':False, 'message':'Tarea no encontrada'}),404

    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500
    
#eliminar una tarea
@app.route("/api/tareas/<int:id>", methods=['DELETE'])
def eliminar_tarea(id):
    try:
        tarea=Tarea.query.get(id)

        #tarea no encontrada
        if tarea is None:
            return jsonify({'ok':False, 'message':'Tarea no encontrada'}),404
        
        #tarea encontrada, eliminar
        db.session.delete(tarea)
        db.session.commit()
        return jsonify({'ok':True, 'message':'Tarea eliminada'})

    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500

#creacion de usuarios
@app.route("/api/auth/registro", methods=['POST'])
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
        return jsonify({'ok':True, 'message':'Usuario registrado','data':nuevo_usuario.to_dict()}),201
        
    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500


#login de usuarios
@app.route("/api/auth/login", methods=['POST'])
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
        
        #guardar el id del usuario en la sesión
        session['usuario_id']=usuario.id
        session['usuario_email']=usuario.email
        
        #si no llego a los if anteriores, login exitoso
        return jsonify({'ok':True, 'message':'Login exitoso','data':usuario.to_dict(True)})

    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500

"""
@app.route("/")
#Crear ENDPOINTS
def hello():
    return {
        'message':'hola mundo'
    }

#simulacion_bd
tareas=[
    {'id':1,'titulo':'Comprar mouse','completo':False, },
    {'id':2,'titulo':'Facturar mouse','completo':True}
]

#ver tareas
@app.route("/api/tareas")
def tareas_hechas():
    return jsonify({'data':tareas, 'ok':True})

#ver una tarea
@app.route("/api/tareas/<int:id>")
def ver_tarea(id):
    for tarea in tareas:
        if tarea['id']==id:
            return jsonify({'ok':True, 'data':tarea})
        
    return jsonify({'message':'Tarea no encontrada'}),404

#crear una tarea
@app.route("/api/tareas", methods=['POST'])
def crear_tarea():
    payload=request.get_json()
    nueva_tarea={
        'id':len(tareas)+1,
        'titulo':payload['titulo'],
        'completo':False
    }
    tareas.append(nueva_tarea)
    return jsonify({'ok':True, 'message':'Tarea creada','data':nueva_tarea}),201

#actualizar una tarea
@app.route("/api/tareas/<int:id>", methods=['PUT'])
def actualizar_tarea(id):
    payload=request.get_json()
    for tarea in tareas:
        if tarea['id']==id:
            tarea['titulo']=payload.get('titulo', tarea['titulo'])
            tarea['completo']=payload.get('completo', tarea['completo'])
            return jsonify({'ok':True, 'message':'Tarea actualizada','data':tarea})
        
    return jsonify({'ok':False, 'message':'Tarea no encontrada'}),404


#eliminar una tarea
@app.route("/api/tareas/<int:id>", methods=['DELETE'])
def eliminar_tarea(id):
    for tarea in tareas:
        if tarea['id']==id:
            tareas.remove(tarea)
            return jsonify({'ok':True, 'message':'Tarea eliminada'})
        
    return jsonify({'message':'Tarea no encontrada'}),404

#iniciar un servidor
#debug=True es modo desarrollo
"""

if __name__=="__main__":


    """
    Esta sección queda comentada porque ahora usamos FLASK-MIGRATE para manejar las migraciones de la base de datos, lo que nos permite crear y actualizar las tablas sin necesidad de hacerlo manualmente cada vez que cambiamos el modelo.
    #crear tablas
    with app.app_context():
        db.create_all()
        print("Base de datos creada")
        print("Tablas creadas")
    """
    app.run(debug=True)
