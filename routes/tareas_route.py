from flask import Blueprint, jsonify, request
from models import Tarea
from extensions import db
from flask_jwt_extended import jwt_required, get_jwt_identity

#crear un blueprint para tareas
tareas_bp=Blueprint('tareas', __name__, url_prefix='/api/tareas')


#ver tareas
@tareas_bp.route("/")
@jwt_required()
def obtener_tareas():
    try:
        #obtener el id de usuario en session
        usuario_id=int(get_jwt_identity())
        
        #listar solo las tareas del usuario logueado
        tareas=Tarea.query.filter_by(usuario_id=usuario_id).all()

        return jsonify({
            'ok':True,
            'data':[tarea.to_dict(True) for tarea in tareas]
        })

    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500

#ver una tarea
@tareas_bp.route("/<int:id>")
@jwt_required()
def obtener_tarea(id):
    try:
        usuario_id=int(get_jwt_identity())
        tarea=Tarea.query.get(id)
        
        #tarea no encontrada
        if tarea is None:
            return jsonify({'ok':False, 'message':'Tarea no encontrada'}),404
        
        #validamos si la tarea pertenece al usuario autenticado
        if tarea.usuario_id != usuario_id:
            return jsonify({'ok':False, 'message':'No tienes permiso para ver esta tarea'}),403

        #tarea encontrada y pertenece al usuario autenticado
        return jsonify({'ok':True, 'data':tarea.to_dict()})
    
    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500

#crear una tarea
@tareas_bp.route("/", methods=['POST'])
@jwt_required()
def crear_tarea():
    try:

        payload=request.get_json()
        usuario_id=int(get_jwt_identity())

        #validar que el campo titulo este presente
        if not payload.get('titulo'):
            return jsonify({'ok':False, 'message':'El campo titulo es requerido'}),400
        
        
        
        nueva_tarea=Tarea(
            titulo=payload['titulo'],
            descripcion=payload.get('descripcion'),
            categoria=payload.get('categoria',''),
            usuario_id=usuario_id
            )

        db.session.add(nueva_tarea)
        db.session.commit()
        return jsonify({'ok':True, 'message':'Tarea creada','data':nueva_tarea.to_dict()}),201

    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500
    
    
#actualizar una tarea
@tareas_bp.route("/<int:id>", methods=['PUT'])
@jwt_required()
def actualizar_tarea(id):
    try:
        payload=request.get_json()
        usuario_id=int(get_jwt_identity())
        tarea=Tarea.query.get(id)
        

        #tarea no encontrada
        if tarea is None:
            return jsonify({'ok':False, 'message':'Tarea no encontrada'}),404
        
        #validamos si la tarea pertenece al usuario autenticado
        if tarea.usuario_id != usuario_id:
            return jsonify({'ok':False, 'message':'No tienes permiso para actualizar esta tarea'}),403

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
@tareas_bp.route("/<int:id>", methods=['DELETE'])
@jwt_required()
def eliminar_tarea(id):
    try:
        usuario_id=int(get_jwt_identity())
        tarea=Tarea.query.get(id)

        #tarea no encontrada
        if tarea is None:
            return jsonify({'ok':False, 'message':'Tarea no encontrada'}),404
        
        #validamos si la tarea pertenece al usuario autenticado
        if tarea.usuario_id != usuario_id:
            return jsonify({'ok':False, 'message':'No tienes permiso para eliminar esta tarea'}),403
        
        #tarea encontrada, eliminar
        db.session.delete(tarea)
        db.session.commit()
        return jsonify({'ok':True, 'message':'Tarea eliminada'})

    except Exception as e:
        return jsonify({'ok':False, 'message':str(e)}),500


