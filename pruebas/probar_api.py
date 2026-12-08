"""Prueba de punta a punta de la API: cada módulo y los permisos de cada rol.

Requisitos: la API encendida y los datos de prueba recién cargados (python datos_prueba.py).
Uso:  python pruebas/probar_api.py [http://localhost:8000]
Solo usa la biblioteca estándar de Python.
"""
import json
import sys
import urllib.error
import urllib.request
from datetime import date, timedelta

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
ADMIN_PASSWORD = sys.argv[2] if len(sys.argv) > 2 else "Admin2026*"
fails = 0


def call(method, path, token=None, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"null")


def check(name, ok, detail=""):
    global fails
    print(("  OK    " if ok else "  FALLA ") + name + ("" if ok else f"  -> {str(detail)[:300]}"))
    fails += 0 if ok else 1


def data(resp):
    return resp[1]["data"]


def login(email, password):
    s, r = call("POST", "/auth/login", body={"email": email, "password": password})
    assert s == 200, (email, s, r)
    return r["data"]["accessToken"]


print("1. Autenticación")
s, r = call("POST", "/auth/login", body={"email": "laura.gomez@edupiar.com", "password": "mala"})
check("contraseña incorrecta -> 401 con mensaje", s == 401 and r["message"] == "Correo o contraseña incorrectos", r)
s, r = call("POST", "/auth/login", body={"email": "no-es-correo", "password": "x"})
check("datos inválidos -> 400", s == 400 and "email" in r["message"], r)
s, r = call("GET", "/profile")
check("sin token -> 401", s == 401, r)
admin = login("admin@edupiar.com", ADMIN_PASSWORD)
s, r = call("GET", "/users", admin)
check("admin sin cambiar la contraseña inicial queda bloqueado", s == 403 and r["error"] == "Password Change Required", r)
s, r = call("PUT", "/auth/change-password", admin, {"currentPassword": ADMIN_PASSWORD, "newPassword": "AdminNuevo2026*"})
check("admin cambia la contraseña y recibe un token nuevo", s == 200 and r["data"]["accessToken"], r)
old_admin, admin = admin, r["data"]["accessToken"]
s, r = call("GET", "/users", old_admin)
check("el token anterior ya no sirve -> 401", s == 401, r)
s, r = call("GET", "/users", admin)
check("con el token nuevo ya puede trabajar", s == 200, r)
rector = login("rector@edupiar.com", "52100001")
coord = login("coordinador@edupiar.com", "52100002")
laura = login("laura.gomez@edupiar.com", "52100003")
jorge = login("jorge.rios@edupiar.com", "52100004")
paola = login("paola.diaz@edupiar.com", "52100005")
santi = login("santiago.gomez@edupiar.com", "1100200071")
samuel = login("samuel.ortiz@edupiar.com", "1100200081")
check("login de los 5 roles", True)
for _ in range(5):
    call("POST", "/auth/login", body={"email": "mariana.lopez@edupiar.com", "password": "mala"})
s, r = call("POST", "/auth/login", body={"email": "mariana.lopez@edupiar.com", "password": "1100200082"})
check("tras 5 intentos fallidos el correo queda bloqueado -> 429", s == 429 and "Demasiados intentos" in r["message"], r)
s, r = call("POST", "/auth/login", body={"email": "tomas.vargas@edupiar.com", "password": "1100200083"})
check("el bloqueo es solo para ese correo", s == 200, r)
s, r = call("GET", "/auth/me/permissions", santi)
check("menú del estudiante (8 módulos)", s == 200 and len(r["data"]) == 8 and r["data"][0]["ruta"] == "mi-perfil", r)
s, r = call("GET", "/auth/me/permissions", laura)
check("menú del docente con alcance ASSIGNED", s == 200 and any(p["alcance"] == "ASSIGNED" for p in r["data"]), r)

print("8. Administración")
s, r = call("POST", "/users", admin, {"document": "1100200099", "email": "pedro.perez@edupiar.com",
                                      "fullName": "Pedro Pérez", "role": "STUDENT",
                                      "guardianName": "Rosa Pérez", "guardianPhone": "3201112233"})
check("admin crea estudiante con su perfil y acudiente",
      s == 201 and r["data"]["mustChangePassword"] is True and r["data"]["studentId"] and r["data"]["guardianName"] == "Rosa Pérez", r)
pedro_id, pedro_student = r["data"]["id"], r["data"]["studentId"]
s, r = call("POST", "/users", admin, {"document": "52100099", "email": "nuevo.docente@edupiar.com",
                                      "fullName": "Nuevo Docente", "role": "TEACHER"})
check("admin crea docente con su perfil", s == 201 and r["data"]["teacherId"] and r["data"]["studentId"] is None, r)
s, r = call("POST", "/users", admin, {"document": "1100200098", "email": "pedro.perez@edupiar.com",
                                      "fullName": "Pedro Bis", "role": "STUDENT"})
check("correo repetido -> 409", s == 409, r)
s, r = call("POST", "/users", admin, {"document": "12a", "email": "x@y.com", "fullName": "X", "role": "STUDENT"})
check("documento inválido -> 400", s == 400, r)
s, r = call("POST", "/users", rector, {"document": "123456", "email": "x@y.com", "fullName": "X Y", "role": "TEACHER"})
check("rector no crea usuarios -> 403", s == 403, r)
s, r = call("GET", "/users?role=TEACHER", rector)
check("rector consulta docentes (incluye el nuevo)", s == 200 and len(r["data"]) == 4, r)
teachers = {t["fullName"]: t["teacherId"] for t in r["data"]}
s, r = call("GET", "/users", laura)
check("docente no entra a usuarios -> 403", s == 403, r)
s, r = call("GET", "/courses", coord)
c9 = next(c for c in data((s, r)) if c["name"] == "9.° A")
s, r = call("POST", "/enrollments", coord, {"studentId": pedro_student, "courseId": c9["id"]})
check("coordinador matricula", s == 201 and r["data"]["status"] == "ACTIVE", r)
enrollment_id = r["data"]["id"]
s, r = call("POST", "/enrollments", coord, {"studentId": pedro_student, "courseId": c9["id"]})
check("doble matrícula -> 409", s == 409, r)
s, r = call("POST", "/enrollments", coord, {"studentId": 99999, "courseId": c9["id"]})
check("matricular un id que no es estudiante -> 404", s == 404, r)
s, r = call("POST", "/courses", coord, {"name": "11.° A", "grade": "11", "schoolYear": 2026})
check("coordinador no crea cursos -> 403", s == 403, r)
s, r = call("POST", "/subjects", admin, {"name": "matemáticas"})
check("materia repetida -> 409", s == 409, r)
s, r = call("POST", "/subjects", admin, {"name": "Inglés"})
check("admin crea materia", s == 201, r)
ingles = r["data"]["id"]
s, r = call("POST", "/course-subjects", admin, {"courseId": c9["id"], "subjectId": ingles, "teacherId": teachers["Paola Díaz"]})
check("admin crea asignación", s == 201, r)
cs_ingles = r["data"]["id"]
s, r = call("POST", "/course-subjects", admin, {"courseId": c9["id"], "subjectId": ingles, "teacherId": teachers["Laura Gómez"]})
check("asignación repetida -> 409", s == 409, r)
s, r = call("POST", "/course-subjects", admin, {"courseId": c9["id"], "subjectId": ingles, "teacherId": 99999})
check("asignar un docente que no existe -> 404", s == 404, r)
s, r = call("POST", "/schedules", admin, {"courseSubjectId": cs_ingles, "dayOfWeek": "MONDAY",
                                          "startTime": "07:30", "endTime": "08:20"})
check("horario que se cruza -> 409", s == 409 and "Se cruza" in r["message"], r)
s, r = call("POST", "/schedules", admin, {"courseSubjectId": cs_ingles, "dayOfWeek": "MONDAY",
                                          "startTime": "09:00", "endTime": "08:00"})
check("hora de fin antes de inicio -> 400", s == 400, r)
s, r = call("POST", "/schedules", admin, {"courseSubjectId": cs_ingles, "dayOfWeek": "WEDNESDAY",
                                          "startTime": "07:00", "endTime": "07:55"})
check("admin crea horario", s == 201, r)
s, r = call("POST", "/special-needs", admin, {"nombre": "Talentos excepcionales", "descripcion": "Capacidades sobresalientes."})
check("admin crea tipo de discapacidad", s == 201, r)
s, r = call("POST", "/special-needs", laura, {"nombre": "Otro"})
check("docente no crea tipos -> 403", s == 403, r)
s, r = call("PUT", f"/users/{pedro_id}/reset-password", admin)
check("admin restablece contraseña", s == 200, r)

print("1b. Primer ingreso")
s, r = call("POST", "/auth/login", body={"email": "pedro.perez@edupiar.com", "password": "1100200099"})
check("entra con su documento y debe cambiarla", s == 200 and r["data"]["mustChangePassword"] is True, r)
pedro = r["data"]["accessToken"]
s, r = call("GET", "/profile", pedro)
check("sin cambiar la contraseña no puede usar la app -> 403", s == 403 and r["error"] == "Password Change Required", r)
s, r = call("PUT", "/auth/change-password", pedro, {"currentPassword": "1100200099", "newPassword": "123"})
check("contraseña corta -> 400", s == 400 and "entre 8 y 72" in r["message"], r)
s, r = call("PUT", "/auth/change-password", pedro, {"currentPassword": "otra", "newPassword": "Pedro2026*"})
check("contraseña actual mala -> 401", s == 401, r)
s, r = call("PUT", "/auth/change-password", pedro, {"currentPassword": "1100200099", "newPassword": "Pedro2026*"})
check("cambia la contraseña", s == 200, r)
s, r = call("GET", "/profile", pedro)
check("el token de antes del cambio ya no sirve -> 401", s == 401, r)
s, r = call("POST", "/auth/login", body={"email": "pedro.perez@edupiar.com", "password": "Pedro2026*"})
check("entra con la nueva", s == 200 and r["data"]["mustChangePassword"] is False, r)
pedro = r["data"]["accessToken"]
s, r = call("GET", "/profile", pedro)
check("ya puede usar la app", s == 200, r)

print("2. Perfil y horario")
s, r = call("GET", "/profile", santi)
check("estudiante ve su perfil con curso y acudiente", s == 200 and r["data"]["courseName"] == "9.° A" and r["data"]["guardianName"] == "Viviana Rincón", r)
s, r = call("GET", "/profile", rector)
check("rector ve su perfil", s == 200 and r["data"]["role"] == "RECTOR", r)
s, r = call("PUT", "/profile", coord, {"phone": "3159998877"})
check("coordinador cambia su teléfono", s == 200 and r["data"]["phone"] == "3159998877", r)
s, r = call("PUT", "/profile", coord, {"phone": "abc"})
check("teléfono inválido -> 400", s == 400, r)
s, r = call("GET", "/schedules/me", santi)
check("horario del estudiante (incluye inglés)", s == 200 and any(h["subjectName"] == "Inglés" for h in r["data"]), r)
s, r = call("GET", "/schedules/me?day_of_week=MONDAY", laura)
check("horario del docente el lunes", s == 200 and len(r["data"]) == 2, r)
s, r = call("GET", "/schedules/me", rector)
check("rector no tiene 'Mi horario' -> 403", s == 403, r)

print("3. Asistencia")
s, r = call("GET", "/course-subjects/classes", laura)
check("docente ve solo sus clases", s == 200 and {c["teacherName"] for c in r["data"]} == {"Laura Gómez"}, r)
cls9 = next(c for c in r["data"] if c["courseName"] == "9.° A")["id"]
s, r = call("GET", "/course-subjects/classes", coord)
check("coordinador ve todas las clases", s == 200 and len(r["data"]) == 6, r)
s, r = call("GET", "/course-subjects/classes", santi)
check("estudiante no ve clases -> 403", s == 403, r)
s, sheet = call("GET", f"/attendances/sheet?course_subject_id={cls9}", laura)
check("lista de la clase con 5 estudiantes", s == 200 and len(sheet["data"]) == 5, sheet)
sheet = sheet["data"]
today = date.today().isoformat()
monday = date.today() - timedelta(days=date.today().weekday())
monday = monday.isoformat()            # el lunes más reciente: matemáticas de 9.° A tiene clase los lunes
tuesday = (date.fromisoformat(monday) + timedelta(days=1))
if tuesday > date.today():
    tuesday -= timedelta(days=7)
tuesday = tuesday.isoformat()
items = [{"studentId": e["studentId"], "status": "PRESENT"} for e in sheet]
items[1]["status"] = "ABSENT"
s, r = call("POST", "/attendances/bulk", laura, {"courseSubjectId": cls9, "date": monday, "items": items})
check("docente guarda asistencia", s == 200, r)
s, r = call("POST", "/attendances/bulk", laura, {"courseSubjectId": cls9, "date": monday, "items": items})
check("guardar de nuevo actualiza", s == 200, r)
s, r = call("POST", "/attendances/bulk", laura, {"courseSubjectId": cls9, "date": tuesday, "items": items})
check("día sin clase de esa materia -> 400", s == 400 and "no tiene clase el martes" in r["message"], r)
saturday = (date.today() - timedelta(days=(date.today().weekday() - 5) % 7)).isoformat()
s, r = call("POST", "/attendances/bulk", laura, {"courseSubjectId": cls9, "date": saturday, "items": items})
check("sábado -> 400", s == 400, r)
s, r = call("POST", "/attendances/bulk", jorge, {"courseSubjectId": cls9, "date": monday, "items": items})
check("otro docente no registra en esa clase -> 403", s == 403, r)
s, r = call("POST", "/attendances/bulk", coord, {"courseSubjectId": cls9, "date": monday, "items": items})
check("coordinador solo consulta -> 403", s == 403, r)
s, r = call("GET", f"/attendances/sheet?course_subject_id={cls9}&day={monday}", rector)
check("rector consulta la asistencia", s == 200 and r["data"][1]["status"] == "ABSENT", r)
s, r = call("GET", "/attendances/me", santi)
check("estudiante ve su historial", s == 200 and len(r["data"]) >= 3, r)

print("4. Calificaciones")
s, r = call("GET", f"/grades/sheet?course_subject_id={cls9}&period=PERIOD_1", laura)
check("planilla del periodo 1", s == 200 and r["data"][0]["value"] is not None, r)
notes = [{"studentId": e["studentId"], "value": 7.0} for e in r["data"]]
notes[0]["value"] = None
s, r = call("POST", "/grades/bulk", laura, {"courseSubjectId": cls9, "period": "PERIOD_3", "items": notes})
check("docente guarda notas (null no se guarda)", s == 200 and "4 notas" in r["message"], r)
s, r = call("POST", "/grades/bulk", laura, {"courseSubjectId": cls9, "period": "PERIOD_3",
                                            "items": [{"studentId": notes[1]["studentId"], "value": 11}]})
check("nota mayor a 10 -> 400", s == 400, r)
s, r = call("POST", "/grades/bulk", admin, {"courseSubjectId": cls9, "period": "PERIOD_3", "items": notes[1:]})
check("administrador solo consulta -> 403", s == 403, r)
s, r = call("GET", "/grades/me", santi)
check("estudiante ve sus notas", s == 200 and len(r["data"]) == 7, len(r["data"]))
s, r = call("GET", "/report-cards/me", santi)
check("boletín con 4 materias y nota mínima 6,5", s == 200 and r["data"]["passingGrade"] == 6.5 and len(r["data"]["subjects"]) == 4, r)
s, r = call("GET", f"/report-cards/student/{sheet[0]['studentId']}", coord)
check("coordinador ve el boletín de un estudiante", s == 200, r)
s, r = call("GET", f"/report-cards/student/{sheet[0]['studentId']}", paola)
check("docente del curso ve el boletín", s == 200, r)
s, est10 = call("GET", "/users?search=Samuel", admin)
samuel_id = est10["data"][0]["studentId"]
s, r = call("GET", f"/report-cards/student/{samuel_id}", paola)
check("docente de otro curso no ve el boletín -> 403", s == 403, r)

print("5. Actividades y entregas")
s, r = call("POST", "/assignments", laura, {"courseSubjectId": cls9, "title": "Taller de fracciones",
                                            "description": "Resuelve el taller.", "dueDate": today})
check("docente crea actividad", s == 201, r)
act = r["data"]["id"]
yesterday = (date.today() - timedelta(days=1)).isoformat()
s, r = call("POST", "/assignments", laura, {"courseSubjectId": cls9, "title": "Vencida", "description": "x", "dueDate": yesterday})
check("actividad con fecha límite pasada -> 400", s == 400, r)
s, r = call("POST", "/assignments", jorge, {"courseSubjectId": cls9, "title": "No es mía", "description": "x", "dueDate": today})
check("docente no crea en clase ajena -> 403", s == 403, r)
s, r = call("GET", "/assignments/me", santi)
check("estudiante ve actividades de su curso", s == 200 and any(a["id"] == act for a in r["data"]), r)
s, r = call("GET", "/assignments/me", samuel)
check("estudiante de otro curso no la ve", s == 200 and all(a["id"] != act for a in r["data"]), r)
s, r = call("POST", "/submissions", samuel, {"assignmentId": act, "contenido": "hola"})
check("estudiante de otro curso no entrega -> 403", s == 403, r)
s, r = call("POST", "/submissions", santi, {"assignmentId": act, "contenido": "Primera versión"})
check("estudiante envía respuesta", s == 201 and r["data"]["calificado"] is False, r)
sub = r["data"]["id"]
s, r = call("PUT", f"/submissions/{sub}", santi, {"contenido": "Versión corregida"})
check("estudiante corrige respuesta", s == 200 and r["data"]["contenido"] == "Versión corregida", r)
s, r = call("GET", f"/submissions/assignment/{act}", rector)
check("rector consulta entregas", s == 200 and len(r["data"]) == 1, r)
s, r = call("PUT", f"/submissions/{sub}/grade", coord, {"nota": 9, "retroalimentacion": "x"})
check("coordinador no califica -> 403", s == 403, r)
s, r = call("PUT", f"/submissions/{sub}/grade", laura, {"nota": 9.1, "retroalimentacion": "Excelente"})
check("docente califica", s == 200 and r["data"]["calificado"] and r["data"]["calificadoPorNombre"] == "Laura Gómez", r)
s, r = call("PUT", f"/submissions/{sub}", santi, {"contenido": "Otra"})
check("no se corrige una entrega calificada -> 400", s == 400, r)
s, r = call("PUT", f"/submissions/{sub}/deactivate", santi)
check("no se desactiva una entrega calificada -> 400", s == 400, r)
s, r = call("GET", "/assignments/me", santi)
expired = next(a for a in r["data"] if a["title"] == "Mapa conceptual de la célula")["id"]
s, r = call("POST", "/submissions", santi, {"assignmentId": expired, "contenido": "Tarde"})
check("entrega después de la fecha límite -> 400", s == 400 and "fecha límite" in r["message"], r)
s, r = call("GET", "/submissions/me", santi)
check("mis entregas", s == 200 and len(r["data"]) == 2, r)
s, r = call("GET", "/assignments", laura)
check("docente ve sus actividades con conteo de entregas", s == 200 and next(a for a in r["data"] if a["id"] == act)["submissionsCount"] == 1, r)
s, r = call("PUT", f"/assignments/{act}", laura, {"title": "Taller de fracciones (v2)", "description": "Todo.", "dueDate": today})
check("docente edita actividad", s == 200 and r["data"]["title"].endswith("(v2)"), r)

print("6. PIAR")
s, needs = call("GET", "/special-needs", laura)
check("docente consulta tipos de discapacidad", s == 200 and len(needs["data"]) == 10, len(needs["data"]))
needs = needs["data"]
s, r = call("GET", "/piars", laura)
check("docente ve PIAR de sus estudiantes", s == 200 and len(r["data"]) == 1, r)
piar_id = r["data"][0]["id"]
s, r = call("GET", "/piars/me", santi)
check("estudiante ve su PIAR con metas y avance", s == 200 and len(r["data"]["goals"]) == 2 and len(r["data"]["goals"][0]["progress"]) == 2, r)
s, r = call("GET", "/piars/me", samuel)
check("estudiante sin PIAR -> 404", s == 404, r)
s, r = call("GET", f"/piars/{piar_id}", samuel)
check("estudiante no usa el módulo PIAR -> 403", s == 403, r)
s, r = call("POST", "/piars", laura, {"studentId": sheet[1]["studentId"], "specialNeedId": needs[0]["id"],
                                      "schoolYear": date.today().year, "observaciones": "Requiere material ampliado."})
check("docente crea PIAR de un estudiante de su curso", s == 201, r)
new_piar = r["data"]["id"]
s, r = call("POST", "/piars", laura, {"studentId": sheet[1]["studentId"], "specialNeedId": needs[0]["id"],
                                      "schoolYear": date.today().year, "observaciones": "Otra vez."})
check("PIAR repetido en el mismo año -> 409", s == 409, r)
s, r = call("POST", "/piars", paola, {"studentId": samuel_id, "specialNeedId": needs[0]["id"],
                                      "schoolYear": date.today().year, "observaciones": "x"})
check("docente de otro curso no crea -> 403", s == 403, r)
s, r = call("POST", "/piars", rector, {"studentId": sheet[2]["studentId"], "specialNeedId": needs[0]["id"],
                                       "schoolYear": date.today().year, "observaciones": "x"})
check("rector solo consulta -> 403", s == 403, r)
s, r = call("POST", "/piars/goals", coord, {"piarId": new_piar, "descripcion": "Leer textos con letra ampliada."})
check("coordinador agrega meta general", s == 201 and r["data"]["subjectName"] == "General", r)
goal = r["data"]["id"]
s, r = call("POST", "/piars/goals", coord, {"piarId": new_piar, "courseSubjectId": 4, "descripcion": "Meta de otro curso."})
check("meta de una materia de otro curso -> 400", s == 400, r)
s, r = call("POST", "/piars/adjustments", laura, {"piarId": new_piar, "courseSubjectId": cls9, "descripcion": "Guías en tamaño 16."})
check("docente agrega ajuste de su materia", s == 201 and r["data"]["subjectName"] == "Matemáticas", r)
adj = r["data"]["id"]
s, r = call("PUT", "/piars/progress", laura, {"piarGoalId": goal, "period": "PERIOD_1", "nivel": "IN_PROGRESS", "observaciones": "Va mejorando."})
check("docente registra avance", s == 200 and r["data"]["nivel"] == "IN_PROGRESS", r)
s, r = call("PUT", "/piars/progress", laura, {"piarGoalId": goal, "period": "PERIOD_1", "nivel": "ACHIEVED"})
check("corregir avance del mismo periodo", s == 200 and r["data"]["nivel"] == "ACHIEVED", r)
s, r = call("PUT", "/piars/progress", laura, {"piarGoalId": goal, "period": "PERIOD_5", "nivel": "ACHIEVED"})
check("periodo inválido -> 400", s == 400, r)
s, r = call("PUT", f"/piars/adjustments/{adj}/deactivate", laura)
check("docente quita ajuste", s == 200, r)
s, r = call("GET", f"/piars/{new_piar}", rector)
check("rector ve el detalle (1 meta con avance, 0 ajustes)", s == 200 and len(r["data"]["goals"]) == 1 and len(r["data"]["goals"][0]["progress"]) == 1 and not r["data"]["adjustments"], r)
s, r = call("GET", "/piars", rector)
check("rector ve todos los PIAR", s == 200 and len(r["data"]) == 2, r)

print("7. Comunicados")
s, r = call("POST", "/announcements", rector, {"titulo": "Día de la familia", "contenido": "El sábado celebramos."})
check("rector publica", s == 201 and r["data"]["publicadoPorRol"] == "RECTOR", r)
com = r["data"]["id"]
s, r = call("POST", "/announcements", coord, {"titulo": "No puedo", "contenido": "x"})
check("coordinador no publica -> 403", s == 403, r)
s, r = call("GET", "/announcements", santi)
check("estudiante lee, el más reciente primero", s == 200 and r["data"][0]["id"] == com, r)
s, r = call("PUT", f"/announcements/{com}", admin, {"titulo": "Día de la familia", "contenido": "Será a las 9:00 a. m."})
check("admin edita", s == 200, r)
s, r = call("PUT", f"/announcements/{com}/deactivate", rector)
check("rector retira", s == 200, r)
s, r = call("GET", f"/announcements/{com}", santi)
check("comunicado retirado -> 404", s == 404, r)

print("Cierre")
s, r = call("PUT", f"/enrollments/{enrollment_id}/cancel", coord)
check("coordinador cancela matrícula", s == 200 and r["data"]["status"] == "CANCELLED", r)
s, r = call("PUT", f"/users/{pedro_id}/deactivate", admin)
check("admin desactiva usuario", s == 200, r)
s, r = call("POST", "/auth/login", body={"email": "pedro.perez@edupiar.com", "password": "Pedro2026*"})
check("usuario desactivado no entra -> 403", s == 403, r)
s, r = call("GET", "/profile", pedro)
check("su token anterior deja de servir -> 401", s == 401, r)

print(f"\n{'Todo bien' if fails == 0 else f'{fails} pruebas fallaron'}")
sys.exit(1 if fails else 0)
