"""MODELO BASE DE DATOS - TABLA TAREAS"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

#instancia de la base de datos
db=SQLAlchemy()

class Usuario(db.Model):
    #nombrar a la tabla
    __tablename__='usuarios'

    #definir las columnas
    id=db.Column(db.Integer, primary_key=True)
    nombre=db.Column(db.String(100), nullable=False)
    email=db.Column(db.String(100), unique=True, nullable=False)
    password=db.Column(db.String(200), nullable=False)
    fecha_creacion=db.Column(db.DateTime, default=datetime.utcnow)

    #relacion entre Usuario y Tarea
    tareas=db.relationship('Tarea', backref='usuario', lazy=True)

    #convertir a JSON
    def to_dict(self, incluir_tareas=False):
        data = {
            'id':self.id,
            'nombre':self.nombre,
            'email':self.email,
            'fecha_creacion':self.fecha_creacion.isoformat()
        }

        if incluir_tareas:
            data['tareas']=[tarea.to_dict() for tarea in self.tareas]
            data['total_tareas']=len(self.tareas)

        return data

    def __repr__(self):
        return f"<Usuario {self.nombre}>"
    


class Tarea(db.Model):

    #Nombrar a la tabla
    __tablename__='tareas'

    #Definir las columnas
    id=db.Column(db.Integer, primary_key=True)
    titulo=db.Column(db.String(100), nullable=False)
    descripcion=db.Column(db.Text)
    categoria=db.Column(db.String(100))
    completo=db.Column(db.Boolean, default=False)
    fecha_creacion=db.Column(db.DateTime, default=datetime.utcnow)
    #Relación con Usuario
    usuario_id=db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)

    #Convertir a JSON
    def to_dict(self, incluir_usuario=False):

        data ={
            'id':self.id,
            'usuario_id':self.usuario_id,
            'titulo':self.titulo,
            'descripcion':self.descripcion,
            'categoria':self.categoria,
            'completo':self.completo,
            'fecha_creacion':self.fecha_creacion.isoformat()
        }

        if incluir_usuario:
            data['usuario']={
                'id':self.usuario.id,
                'nombre':self.usuario.nombre,
                'email':self.usuario.email
            }

        return data

    def __repr__(self):
        return f"<Tarea {self.titulo}>"
        