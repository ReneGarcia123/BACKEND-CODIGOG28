# API de Gestión de Tareas

Una API RESTful construida con Flask para la gestión de tareas con autenticación de usuarios.

## 📋 Descripción

Esta API permite a los usuarios crear cuentas, iniciar sesión y gestionar sus tareas personales. Cada usuario puede crear, leer, actualizar y eliminar sus propias tareas.

## 🛠️ Tecnologías

- **Framework**: Flask (Python)
- **Base de Datos**: PostgreSQL (Neon Database)
- **ORM**: SQLAlchemy
- **Migraciones**: Flask-Migrate (Alembic)
- **Autenticación**: Sesiones de Flask + Werkzeug (hash de contraseñas)
- **Gestión de Entornos**: python-dotenv

## 📁 Estructura del Proyecto

```
mi-primera-api/
├── venv/                    # Entorno virtual
├── migrations/              # Migraciones de base de datos
├── app.py                   # Aplicación principal y endpoints
├── models.py               # Modelos de base de datos
├── extensions.py           # Extensiones de Flask
├── config.py               # Configuración (vacío)
├── .env                    # Variables de entorno
└── .gitignore              # Archivos ignorados por Git
```

## 🚀 Endpoints de la API

### Autenticación

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/auth/registro` | Registrar nuevo usuario |
| POST | `/api/auth/login` | Iniciar sesión |

### Tareas

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/tareas` | Obtener todas las tareas del usuario |
| GET | `/api/tareas/<id>` | Obtener una tarea específica |
| POST | `/api/tareas` | Crear nueva tarea |
| PUT | `/api/tareas/<id>` | Actualizar una tarea |
| DELETE | `/api/tareas/<id>` | Eliminar una tarea |

## 📝 Formato de Datos

### Usuario

```json
{
  "id": 1,
  "nombre": "Juan Pérez",
  "email": "juan@ejemplo.com",
  "fecha_creacion": "2024-01-01T00:00:00"
}
```

### Tarea

```json
{
  "id": 1,
  "usuario_id": 1,
  "titulo": "Comprar materiales",
  "descripcion": "Comprar materiales de oficina",
  "categoria": "trabajo",
  "completo": false,
  "fecha_creacion": "2024-01-01T00:00:00"
}
```

## ⚙️ Configuración

### Variables de Entorno (.env)

```env
DATABASE_URL=postgresql://usuario:password@host/database
SECRET_KEY=tu_clave_secreta
```

### Instalación

1. Crear y activar el entorno virtual:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

2. Instalar dependencias:
```bash
pip install flask flask-sqlalchemy flask-migrate psycopg2-binary python-dotenv werkzeug
```

3. Configurar variables de entorno en `.env`

4. Ejecutar migraciones:
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

5. Ejecutar la aplicación:
```bash
python app.py
```

La API estará disponible en: `http://localhost:5000`

## 🔐 Autenticación

- Las contraseñas se almacenan hasheadas usando Werkzeug
- El login crea una sesión con el ID del usuario
- Las tareas se filtran por el usuario autenticado

## 📦 Modelos de Base de Datos

### Tabla: usuarios
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | Primary Key |
| nombre | String(100) | Nombre del usuario |
| email | String(100) | Email único |
| password | String(200) | Contraseña hasheada |
| fecha_creacion | DateTime | Fecha de registro |

### Tabla: tareas
| Campo | Tipo | Descripción |
|-------|------|-------------|
| id | Integer | Primary Key |
| titulo | String(100) | Título de la tarea |
| descripcion | Text | Descripción opcional |
| categoria | String(100) | Categoría de la tarea |
| completo | Boolean | Estado de la tarea |
| fecha_creacion | DateTime | Fecha de creación |
| usuario_id | Integer | Foreign Key a usuarios |

## 🧪 Pruebas

Puedes probar los endpoints usando curl o herramientas como Postman:

```bash
# Registro de usuario
curl -X POST http://localhost:5000/api/auth/registro \
  -H "Content-Type: application/json" \
  -d '{"nombre":"Juan","email":"juan@ejemplo.com","password":"123456"}'

# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"juan@ejemplo.com","password":"123456"}'

# Crear tarea
curl -X POST http://localhost:5000/api/tareas \
  -H "Content-Type: application/json" \
  -d '{"titulo":"Mi tarea","descripcion":"Descripción","categoria":"trabajo","usuario_id":1}'

# Obtener tareas
curl -X GET http://localhost:5000/api/tareas
```

## 📄 Licencia

Este proyecto es de uso educativo.
