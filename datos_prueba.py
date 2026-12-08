"""Carga un colegio de ejemplo para que el equipo de Kotlin pueda probar la app desde el primer día.

Requisito: haber ejecutado schema.sql. Ejecutar una sola vez:  python datos_prueba.py
Todos los usuarios de prueba (menos el administrador) tienen como contraseña su número de documento.
"""
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from app.config.data_initializer import initialize_data
from app.config.database import SessionLocal
from app.config.security_config import hash_password
from app.model import (Announcement, Assignment, Attendance, AttendanceStatus, Coordinator, Course, CourseSubject,
                       DayOfWeek, Enrollment, Grade, Period, Piar, PiarAdjustment, PiarGoal, PiarProgress,
                       ProgressLevel, Rector, Role, Schedule, SpecialNeed, Student, Subject, Submission, Teacher, User)

YEAR = date.today().year


def main():
    initialize_data()
    db = SessionLocal()
    try:
        if db.query(Course).first() is not None:
            print("La base ya tiene datos; no se cargó nada.")
            return
        roles = {r.nombre: r.id for r in db.query(Role).all()}

        profile_class = {"RECTOR": Rector, "COORDINATOR": Coordinator, "TEACHER": Teacher, "STUDENT": Student}

        def person(name, document, email, phone, role, **profile_data):
            """Crea la cuenta y su perfil; devuelve el perfil (Student, Teacher...)."""
            u = User(full_name=name, document=document, email=email, phone=phone, role_id=roles[role],
                     password=hash_password(document), must_change_password=False)
            db.add(u)
            db.flush()
            profile = profile_class[role](user_id=u.id, **profile_data)
            db.add(profile)
            return profile

        rector = person("Ana María Torres", "52100001", "rector@edupiar.com", "3001112233", "RECTOR")
        coord = person("Carlos Medina", "52100002", "coordinador@edupiar.com", "3002223344", "COORDINATOR")
        laura = person("Laura Gómez", "52100003", "laura.gomez@edupiar.com", "3003334455", "TEACHER")
        jorge = person("Jorge Ríos", "52100004", "jorge.rios@edupiar.com", "3004445566", "TEACHER")
        paola = person("Paola Díaz", "52100005", "paola.diaz@edupiar.com", "3005556677", "TEACHER")
        students_9 = [person(n, d, e, p, "STUDENT", guardian_name=g, guardian_phone=gp) for n, d, e, p, g, gp in [
            ("Santiago Gómez", "1100200071", "santiago.gomez@edupiar.com", "3101000001", "Viviana Rincón", "3104418879"),
            ("Valentina Ruiz", "1100200072", "valentina.ruiz@edupiar.com", "3101000002", "Óscar Ruiz", "3104418880"),
            ("Mateo Herrera", "1100200073", "mateo.herrera@edupiar.com", "3101000003", "Claudia Peña", "3104418881"),
            ("Isabella Castro", "1100200074", "isabella.castro@edupiar.com", "3101000004", "Andrés Castro", "3104418882"),
        ]]
        students_10 = [person(n, d, e, p, "STUDENT", guardian_name=g, guardian_phone=gp) for n, d, e, p, g, gp in [
            ("Samuel Ortiz", "1100200081", "samuel.ortiz@edupiar.com", "3101000011", "Lucía Ortiz", "3104418890"),
            ("Mariana López", "1100200082", "mariana.lopez@edupiar.com", "3101000012", "Felipe López", "3104418891"),
            ("Tomás Vargas", "1100200083", "tomas.vargas@edupiar.com", "3101000013", "Sandra Vargas", "3104418892"),
        ]]

        c9 = Course(name="9.° A", grade="9", school_year=YEAR)
        c10 = Course(name="10.° A", grade="10", school_year=YEAR)
        mat, esp, cie = Subject(name="Matemáticas"), Subject(name="Español"), Subject(name="Ciencias naturales")
        db.add_all([c9, c10, mat, esp, cie])
        db.flush()

        cs = {
            "9-mat": CourseSubject(course_id=c9.id, subject_id=mat.id, teacher_id=laura.id),
            "9-esp": CourseSubject(course_id=c9.id, subject_id=esp.id, teacher_id=jorge.id),
            "9-cie": CourseSubject(course_id=c9.id, subject_id=cie.id, teacher_id=paola.id),
            "10-mat": CourseSubject(course_id=c10.id, subject_id=mat.id, teacher_id=laura.id),
            "10-esp": CourseSubject(course_id=c10.id, subject_id=esp.id, teacher_id=jorge.id),
        }
        db.add_all(cs.values())
        db.add_all([Enrollment(student_id=s.id, course_id=c9.id) for s in students_9])
        db.add_all([Enrollment(student_id=s.id, course_id=c10.id) for s in students_10])
        db.flush()

        def sched(key, day, start, end):
            return Schedule(course_subject_id=cs[key].id, day_of_week=day, start_time=time(*start), end_time=time(*end))

        db.add_all([
            sched("9-mat", DayOfWeek.MONDAY, (7, 0), (7, 55)), sched("9-esp", DayOfWeek.MONDAY, (7, 55), (8, 50)),
            sched("9-cie", DayOfWeek.TUESDAY, (7, 0), (7, 55)), sched("9-mat", DayOfWeek.WEDNESDAY, (9, 20), (10, 15)),
            sched("9-esp", DayOfWeek.THURSDAY, (7, 0), (7, 55)), sched("9-cie", DayOfWeek.FRIDAY, (8, 50), (9, 45)),
            sched("10-mat", DayOfWeek.MONDAY, (8, 50), (9, 45)), sched("10-esp", DayOfWeek.TUESDAY, (7, 55), (8, 50)),
            sched("10-mat", DayOfWeek.THURSDAY, (9, 20), (10, 15)),
        ])

        # notas de los periodos 1 y 2 (algunas por debajo de 6,5)
        values = {"9-mat": [8.5, 6.0, 9.2, 7.1], "9-esp": [7.8, 8.0, 6.9, 5.5], "9-cie": [9.0, 7.4, 8.1, 7.7]}
        for key, notes in values.items():
            for student, v in zip(students_9, notes):
                db.add(Grade(student_id=student.id, course_subject_id=cs[key].id, period=Period.PERIOD_1,
                             value=Decimal(str(v))))
                db.add(Grade(student_id=student.id, course_subject_id=cs[key].id, period=Period.PERIOD_2,
                             value=Decimal(str(min(10.0, round(v + 0.4, 1))))))

        # asistencia de las últimas tres clases de matemáticas en 9.° A (lunes y miércoles, según su horario)
        days, day = [], date.today()
        while len(days) < 3:
            day -= timedelta(days=1)
            if day.weekday() in (0, 2):
                days.append(day)
        statuses = [AttendanceStatus.PRESENT, AttendanceStatus.PRESENT, AttendanceStatus.LATE, AttendanceStatus.ABSENT]
        for i, d in enumerate(days):
            for j, student in enumerate(students_9):
                db.add(Attendance(student_id=student.id, course_subject_id=cs["9-mat"].id, date=d,
                                  status=statuses[(i + j) % 4]))

        # actividades y entregas
        a1 = Assignment(course_subject_id=cs["9-mat"].id, title="Ecuaciones de primer grado",
                        description="Resuelve los ejercicios 1 al 10 de la página 45 y explica tu procedimiento.",
                        due_date=date.today() + timedelta(days=5))
        a2 = Assignment(course_subject_id=cs["9-esp"].id, title="Resumen del cuento",
                        description="Escribe un resumen de máximo un párrafo del cuento leído en clase.",
                        due_date=date.today() + timedelta(days=3))
        a3 = Assignment(course_subject_id=cs["9-cie"].id, title="Mapa conceptual de la célula",
                        description="Elabora un mapa conceptual con las partes de la célula.",
                        due_date=date.today() - timedelta(days=3))   # ya venció: no recibe entregas
        db.add_all([a1, a2, a3])
        db.flush()
        db.add(Submission(assignment_id=a1.id, student_id=students_9[0].id,
                          contenido="Resolví las 10 ecuaciones despejando la x en cada una.", nota=Decimal("8.8"),
                          retroalimentacion="Muy bien, revisa el ejercicio 7.", calificado_por=laura.id,
                          fecha_calificacion=datetime.now()))
        db.add(Submission(assignment_id=a1.id, student_id=students_9[1].id,
                          contenido="Hice los ejercicios y comprobé los resultados reemplazando el valor de x."))

        # PIAR de Santiago Gómez
        tdah = db.query(SpecialNeed).filter(SpecialNeed.nombre == "TDAH").first()
        piar = Piar(student_id=students_9[0].id, special_need_id=tdah.id, school_year=YEAR, elaborado_por=coord.user_id,
                    observaciones="Diagnóstico de TDAH. Se distrae con facilidad y necesita instrucciones cortas y pausas activas.")
        db.add(piar)
        db.flush()
        g1 = PiarGoal(piar_id=piar.id, course_subject_id=cs["9-mat"].id,
                      descripcion="Resolver ejercicios paso a paso con apoyo de una lista de chequeo.")
        g2 = PiarGoal(piar_id=piar.id, course_subject_id=None,
                      descripcion="Mantener la atención en clase durante bloques de 15 minutos.")
        db.add_all([g1, g2,
                    PiarAdjustment(piar_id=piar.id, descripcion="Ubicarlo cerca del tablero y lejos de la ventana."),
                    PiarAdjustment(piar_id=piar.id, course_subject_id=cs["9-mat"].id,
                                   descripcion="Dar tiempo adicional en las evaluaciones.")])
        db.flush()
        db.add(PiarProgress(piar_goal_id=g1.id, period=Period.PERIOD_1, nivel=ProgressLevel.IN_PROGRESS,
                            observaciones="Usa la lista de chequeo con ayuda del docente.", registrado_por=laura.user_id))
        db.add(PiarProgress(piar_goal_id=g1.id, period=Period.PERIOD_2, nivel=ProgressLevel.ACHIEVED,
                            observaciones="Ya resuelve los ejercicios solo.", registrado_por=laura.user_id))

        db.add_all([
            Announcement(titulo="Reunión de padres de familia", publicado_por=rector.user_id,
                         contenido="Los esperamos el viernes a las 7:00 a. m. en el auditorio para la entrega de informes."),
            Announcement(titulo="Semana de la ciencia", publicado_por=rector.user_id,
                         contenido="Del 10 al 14 de este mes se realizará la feria de ciencia. Cada curso presentará un proyecto."),
        ])
        db.commit()

        print("Datos de prueba cargados. Usuarios (contraseña = número de documento):")
        for u in db.query(User).filter(User.role_id != roles["ADMIN"]).order_by(User.id):
            print(f"  {u.role.value:<12} {u.email:<32} {u.document}")
        print("El administrador usa ADMIN_EMAIL y ADMIN_PASSWORD del archivo .env")
    finally:
        db.close()


if __name__ == "__main__":
    main()
