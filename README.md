# EduPIAR Móvil API

API en **Python con FastAPI** y **PostgreSQL (Neon)** para la app móvil EduPIAR (Kotlin).
Tiene los 8 módulos de la propuesta y los permisos de la tabla de roles, guardados en la base de datos (`role_modules`).

## Arquitectura

Arquitectura por capas: cada petición pasa por **controller → service → repository → model**.

```
edupiar-api/
├── main.py                  # arranque: registra los controladores, CORS y los manejadores de errores
├── schema.sql               # tablas, tipos, trigger, roles, módulos, permisos y tipos de discapacidad
├── datos_prueba.py          # carga un colegio de ejemplo
├── requirements.txt
├── .env.example
├── pruebas/probar_api.py    # prueba todos los servicios y permisos
└── app/
    ├── config/              # configuración
    │   ├── settings.py              variables del .env
    │   ├── database.py              conexión a PostgreSQL
    │   ├── security_config.py       contraseñas (bcrypt), esquema Bearer y CORS
    │   ├── jwt_authentication.py    usuario actual, require_role y require_permission
    │   ├── access.py                usuario + alcance (ALL / ASSIGNED / OWN)
    │   ├── grade_scale.py           escala de notas y nota mínima (6,5)
    │   ├── openapi_config.py        crea la aplicación FastAPI
    │   └── data_initializer.py      crea el primer administrador
    ├── controller/          # rutas HTTP (una por módulo); solo reciben, validan permisos y responden
    ├── service/             # reglas del negocio
    ├── repository/          # consultas a la base de datos (BaseRepository + uno por tabla)
    ├── model/               # tablas (SQLAlchemy) y enumeraciones, un archivo por clase
    │                        #   (users + perfiles students, teachers, coordinators, rectors)
    ├── dto/
    │   ├── camel_model.py           base de los DTO: el JSON viaja en camelCase
    │   ├── validators.py            validaciones reutilizables
    │   ├── request/<módulo>/        datos que llegan
    │   └── response/<módulo>/       datos que salen (y api_response.py)
    └── exception/           # excepciones propias y manejador global de errores
```

### Usuarios y perfiles

Como en el proyecto original, cada persona tiene una **cuenta** en `users` (correo, contraseña, rol) y un **perfil** con los datos propios de su rol:

| Tabla | Rol | Datos propios |
|---|---|---|
| `students` | Estudiante | acudiente (nombre y teléfono) |
| `teachers` | Docente | — |
| `coordinators` | Coordinador | — |
| `rectors` | Rector | — |

El perfil se crea solo, junto con la cuenta (`POST /users`). El administrador no tiene perfil. Las notas, la asistencia, las entregas, las matrículas y el PIAR apuntan a `students`, y las clases a `teachers`; así la base de datos no permite, por ejemplo, ponerle una nota a un docente.

Por eso hay dos ids: el `id` del usuario (para editarlo, desactivarlo o restablecer su contraseña) y el `studentId` o `teacherId` de su perfil (para matricular, asignar clases, crear el PIAR...). `GET /users` devuelve los dos.

### Permisos

Los permisos están en la tabla `role_modules`: para cada rol y módulo se guarda si puede **ver, crear, editar y eliminar**, y el **alcance** de los datos:

- `ALL`: todos los datos (administrador, rector, coordinador).
- `ASSIGNED`: solo sus cursos (docente).
- `OWN`: solo lo propio (estudiante y "Mi perfil").

Cada ruta se protege con `require_permission("Módulo", "acción")` y el servicio filtra los datos según el alcance. Para cambiar un permiso basta con modificar `role_modules`, sin tocar el código.

### Seguridad y reglas del colegio

- **Cambio de contraseña obligatorio:** mientras `mustChangePassword` sea `true`, la API solo permite `PUT /auth/change-password`. Cualquier otro servicio responde 403 con `"error": "Password Change Required"`, y la app debe llevar al usuario a la pantalla de cambio.
- **Sesiones que se cierran solas:** al cambiar o restablecer la contraseña, los tokens anteriores dejan de servir (401). `PUT /auth/change-password` devuelve un token nuevo para seguir en la app. Desactivar una cuenta también corta su sesión de inmediato.
- **Clave secreta obligatoria:** la API no arranca si `JWT_SECRET` falta, es la de ejemplo o tiene menos de 32 caracteres.
- **Límite de intentos:** después de 5 intentos fallidos seguidos, ese correo queda bloqueado 5 minutos (429). Se configura con `LOGIN_MAX_ATTEMPTS` y `LOGIN_LOCK_MINUTES`.
- **Entregas:** después de la fecha límite de una actividad ya no se puede entregar, corregir ni desactivar la entrega. Las actividades no se pueden crear con una fecha límite pasada.
- **Asistencia:** solo se toma en los días en que la clase tiene horario (ni fines de semana ni días sin esa materia) y nunca en fechas futuras.
- **Notas:** el docente puede registrarlas y corregirlas en cualquier periodo (no hay cierre de periodos).

## Formato de las respuestas

Todas las respuestas correctas tienen esta forma:

```json
{ "success": true, "message": "Asistencia consultada", "data": { ... } }
```

Los errores tienen esta otra (la app muestra `message`):

```json
{ "timestamp": "...", "status": 403, "error": "Forbidden", "message": "No tiene permisos suficientes", "path": "/grades/bulk" }
```

El JSON viaja en **camelCase** (`accessToken`, `courseSubjectId`, `mustChangePassword`...). Los filtros que van en la URL se escriben en snake_case (`?course_subject_id=3&period=PERIOD_1`).

| Código | Significado |
|---|---|
| 200 / 201 | Todo bien / creado |
| 400 | Datos inválidos o regla del negocio (por ejemplo, la entrega ya fue calificada) |
| 401 | Falta iniciar sesión, token vencido o correo/contraseña incorrectos |
| 403 | El rol no tiene permiso o la cuenta está desactivada |
| 404 | No existe |
| 429 | Demasiados intentos fallidos de inicio de sesión (el correo queda bloqueado unos minutos) |
| 409 | Dato repetido (correo, documento, materia, matrícula, horario que se cruza, PIAR del mismo año) |

## Cómo ponerlo a funcionar

1. **Crear la base en Neon:** en https://neon.tech crea un proyecto `edupiar`. Abre el *SQL Editor*, pega **todo** `schema.sql` y ejecútalo. Crea las tablas, los roles, los módulos, los permisos y los tipos de discapacidad.
2. **Instalar** (Python 3.11 o superior):
   ```bash
   python -m venv env
   env\Scripts\activate          # Windows   (Mac/Linux: source env/bin/activate)
   pip install -r requirements.txt
   ```
3. **Configurar:** copia `.env.example` como `.env`. Pega la cadena de conexión de Neon en `DATABASE_URL` y escribe en `JWT_SECRET` una clave de al menos 32 caracteres. Puedes generarla con:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
4. **Encender:**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0
   ```
   La primera vez se crea el administrador con `ADMIN_EMAIL` y `ADMIN_PASSWORD` del `.env` (se le pedirá cambiar la contraseña).
5. **Datos de prueba (opcional, una sola vez):**
   ```bash
   python datos_prueba.py
   ```
   Crea 2 cursos, 3 materias, rector, coordinador, 3 docentes, 7 estudiantes, horarios, notas, asistencia, actividades, un PIAR y comunicados. **La contraseña de cada usuario de prueba es su número de documento.**

   | Rol | Correo | Contraseña |
   |---|---|---|
   | Administrador | admin@edupiar.com | la del `.env` |
   | Rector | rector@edupiar.com | 52100001 |
   | Coordinador | coordinador@edupiar.com | 52100002 |
   | Docente | laura.gomez@edupiar.com | 52100003 |
   | Estudiante (con PIAR) | santiago.gomez@edupiar.com | 1100200071 |

6. **Probar:** abre http://localhost:8000/docs. Llama a `POST /auth/login`, copia el `accessToken`, pulsa **Authorize** y pégalo.
   Para revisar todo de una vez (con la API encendida y la base recién creada con `schema.sql` y `datos_prueba.py`; la prueba le cambia la contraseña al administrador a `AdminNuevo2026*`):
   ```bash
   python pruebas/probar_api.py http://localhost:8000 "<ADMIN_PASSWORD>"
   ```

## Cómo se conecta la app de Kotlin

- **Dirección:** desde el emulador de Android, la API del computador está en `http://10.0.2.2:8000/`. Desde un celular real, usa la IP del computador en la misma red WiFi, por ejemplo `http://192.168.1.10:8000/` (enciende la API con `--host 0.0.0.0`). Para usar `http://` en Android agrega `android:usesCleartextTraffic="true"` en el `AndroidManifest.xml`.
- **Ids:** en las listas de asistencia y notas, `studentId` es el id del perfil de estudiante; es el mismo que se envía al guardar. Para matricular o asignar clases se usan el `studentId` y el `teacherId` que devuelve `GET /users`.
- **Iniciar sesión:** `POST /auth/login` con `{"email": "...", "password": "..."}`. En `data` llegan `accessToken`, `mustChangePassword`, `role`, `userId` y `fullName`.
- **En cada petición:** encabezado `Authorization: Bearer <accessToken>`.
- **Primer ingreso:** si `mustChangePassword` es `true`, la app muestra Cambiar contraseña (`PUT /auth/change-password`) y guarda el token nuevo que devuelve.
- **Sesión vencida o cerrada:** ante cualquier 401, la app borra el token y vuelve a la pantalla de inicio de sesión.
- **Menú:** `GET /auth/me/permissions` devuelve los módulos del usuario con su `ruta` (por ejemplo `mis-notas`) y lo que puede hacer en cada uno. La app arma el menú con esa lista.
- **Cerrar sesión:** se borra el token guardado en el celular.

## Servicios por módulo

| Módulo | Servicios |
|---|---|
| **1. Autenticación** | `POST /auth/login` · `PUT /auth/change-password` · `GET /auth/me/permissions` |
| **2. Perfil y horario** | `GET /profile` · `PUT /profile` (teléfono) · `GET /schedules/me?day_of_week=MONDAY` |
| **Clases** | `GET /course-subjects/classes`: clases del docente (o todas, para directivos). Su `id` es el `courseSubjectId` que usan Asistencia, Notas y Actividades |
| **3. Asistencia** | `GET /attendances/sheet?course_subject_id=&day=` · `POST /attendances/bulk` · `GET /attendances/me` |
| **4. Calificaciones** | `GET /grades/sheet?course_subject_id=&period=PERIOD_1` · `POST /grades/bulk` · `GET /grades/me` · `GET /report-cards/me` · `GET /report-cards/student/{id}` |
| **5. Actividades y entregas** | `GET/POST /assignments` · `PUT /assignments/{id}` · `PUT /assignments/{id}/deactivate` · `GET /assignments/me` · `GET /submissions/assignment/{id}` · `PUT /submissions/{id}/grade` · `GET /submissions/me` · `POST /submissions` · `PUT /submissions/{id}` · `PUT /submissions/{id}/deactivate` |
| **6. PIAR** | `GET/POST /piars` · `GET/PUT /piars/{id}` · `PUT /piars/{id}/deactivate` · `GET /piars/me` · `POST /piars/goals` · `PUT /piars/goals/{id}/deactivate` · `POST /piars/adjustments` · `PUT /piars/adjustments/{id}/deactivate` · `PUT /piars/progress` |
| **7. Comunicados** | `GET/POST /announcements` · `GET/PUT /announcements/{id}` · `PUT /announcements/{id}/deactivate` |
| **8. Administración** | `/users` (más `/{id}/activate`, `/{id}/deactivate`, `/{id}/reset-password`) · `/courses` · `/subjects` · `/course-subjects` · `/enrollments` (`/{id}/cancel`) · `/schedules` · `/special-needs` |

Ejemplos de cuerpos:

```json
POST /attendances/bulk   {"courseSubjectId": 1, "date": "2026-12-05", "items": [{"studentId": 7, "status": "PRESENT"}]}
POST /grades/bulk        {"courseSubjectId": 1, "period": "PERIOD_1", "items": [{"studentId": 7, "value": 8.5}]}
POST /users              {"document": "1100200099", "email": "pedro@edupiar.com", "fullName": "Pedro Pérez", "role": "STUDENT",
                          "guardianName": "Rosa Pérez", "guardianPhone": "3201112233"}
POST /enrollments        {"studentId": 8, "courseId": 1}          (studentId del perfil, no el id del usuario)
POST /submissions        {"assignmentId": 3, "contenido": "Mi respuesta..."}
PUT  /piars/progress     {"piarGoalId": 2, "period": "PERIOD_1", "nivel": "IN_PROGRESS", "observaciones": "..."}
```

Valores fijos: estados de asistencia `PRESENT`, `ABSENT`, `LATE`; periodos `PERIOD_1` a `PERIOD_4`; avance del PIAR `NOT_STARTED`, `IN_PROGRESS`, `ACHIEVED`; días `MONDAY` a `FRIDAY`; roles `ADMIN`, `RECTOR`, `COORDINATOR`, `TEACHER`, `STUDENT`.

## Publicar en internet (opcional)

En **Render** crea un *Web Service* desde el repositorio:
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Variables de entorno: las mismas del `.env`.

En el plan gratuito el servicio se apaga si nadie lo usa, así que la primera petición después de un rato puede tardar cerca de un minuto.
