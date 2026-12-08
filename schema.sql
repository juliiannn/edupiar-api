-- =====================================================================
--  EduPIAR Móvil API - Esquema de base de datos PostgreSQL
--  Probado para: PostgreSQL 14+ y Neon (https://neon.tech)
--
--  Uso en Neon: abre el "SQL Editor" de tu proyecto, pega este archivo
--  completo y ejecútalo una sola vez. También se puede correr con:
--      psql "<cadena de conexión de Neon>" -f schema.sql
--
--  Es seguro repetirlo: usa IF NOT EXISTS / ON CONFLICT DO NOTHING.
--
--  Todas las tablas tienen 3 campos de control:
--     estado      TRUE = activo, FALSE = eliminado (borrado lógico)
--     creado      fecha de creación (NOW())
--     actualizado fecha de la última modificación (la actualiza un trigger)
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. Tipos enumerados
--    Los nombres deben quedar en minúsculas: son los que usa SQLAlchemy.
-- ---------------------------------------------------------------------
DO $$ BEGIN CREATE TYPE permissionscope  AS ENUM ('ALL', 'ASSIGNED', 'OWN');                               EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN CREATE TYPE enrollmentstatus AS ENUM ('ACTIVE', 'CANCELLED');                                  EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN CREATE TYPE period           AS ENUM ('PERIOD_1', 'PERIOD_2', 'PERIOD_3', 'PERIOD_4');         EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN CREATE TYPE attendancestatus AS ENUM ('PRESENT', 'ABSENT', 'LATE');                            EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN CREATE TYPE dayofweek        AS ENUM ('MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY'); EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN CREATE TYPE progresslevel    AS ENUM ('NOT_STARTED', 'IN_PROGRESS', 'ACHIEVED');               EXCEPTION WHEN duplicate_object THEN NULL; END $$;

-- ---------------------------------------------------------------------
-- 2. Seguridad: roles, módulos y permisos
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS roles (
    id          SERIAL PRIMARY KEY,
    nombre      VARCHAR NOT NULL UNIQUE,
    descripcion VARCHAR,
    estado      BOOLEAN   NOT NULL DEFAULT TRUE,
    creado      TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS modules (
    id          SERIAL PRIMARY KEY,
    nombre      VARCHAR NOT NULL UNIQUE,
    ruta        VARCHAR NOT NULL UNIQUE,
    descripcion VARCHAR,
    estado      BOOLEAN   NOT NULL DEFAULT TRUE,
    creado      TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS role_modules (
    id             SERIAL PRIMARY KEY,
    role_id        INTEGER NOT NULL REFERENCES roles(id),
    module_id      INTEGER NOT NULL REFERENCES modules(id),
    puede_ver      BOOLEAN NOT NULL DEFAULT FALSE,
    puede_crear    BOOLEAN NOT NULL DEFAULT FALSE,
    puede_editar   BOOLEAN NOT NULL DEFAULT FALSE,
    puede_eliminar BOOLEAN NOT NULL DEFAULT FALSE,
    alcance        permissionscope NOT NULL DEFAULT 'ALL',
    estado         BOOLEAN   NOT NULL DEFAULT TRUE,
    creado         TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado    TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (role_id, module_id)
);

-- ---------------------------------------------------------------------
-- 3. Usuarios (cuentas de acceso) y perfiles por rol
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id                   SERIAL PRIMARY KEY,
    document             VARCHAR NOT NULL UNIQUE,
    email                VARCHAR NOT NULL UNIQUE,
    full_name            VARCHAR NOT NULL,
    phone                VARCHAR,
    password             VARCHAR NOT NULL,
    enabled              BOOLEAN NOT NULL DEFAULT TRUE,
    must_change_password BOOLEAN NOT NULL DEFAULT TRUE,
    token_version        INTEGER NOT NULL DEFAULT 0,   -- aumenta al cambiar la contraseña (invalida tokens anteriores)
    role_id              INTEGER NOT NULL REFERENCES roles(id),
    estado               BOOLEAN   NOT NULL DEFAULT TRUE,
    creado               TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado          TIMESTAMP NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_users_role_id ON users(role_id);

-- Perfiles: los datos propios de cada rol. Se crean junto con la cuenta (el administrador no tiene perfil).
CREATE TABLE IF NOT EXISTS students (
    id             SERIAL PRIMARY KEY,
    user_id        INTEGER NOT NULL UNIQUE REFERENCES users(id),
    guardian_name  VARCHAR,
    guardian_phone VARCHAR,
    estado         BOOLEAN   NOT NULL DEFAULT TRUE,
    creado         TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado    TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS teachers (
    id          SERIAL PRIMARY KEY,
    user_id     INTEGER NOT NULL UNIQUE REFERENCES users(id),
    estado      BOOLEAN   NOT NULL DEFAULT TRUE,
    creado      TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS coordinators (
    id          SERIAL PRIMARY KEY,
    user_id     INTEGER NOT NULL UNIQUE REFERENCES users(id),
    estado      BOOLEAN   NOT NULL DEFAULT TRUE,
    creado      TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS rectors (
    id          SERIAL PRIMARY KEY,
    user_id     INTEGER NOT NULL UNIQUE REFERENCES users(id),
    estado      BOOLEAN   NOT NULL DEFAULT TRUE,
    creado      TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ---------------------------------------------------------------------
-- 4. Organización académica
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS courses (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR NOT NULL,
    grade       VARCHAR NOT NULL,
    school_year INTEGER NOT NULL,
    estado      BOOLEAN   NOT NULL DEFAULT TRUE,
    creado      TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (name, school_year)
);

CREATE TABLE IF NOT EXISTS subjects (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR NOT NULL UNIQUE,
    estado      BOOLEAN   NOT NULL DEFAULT TRUE,
    creado      TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Asignación: qué docente dicta cada materia en cada curso (una "clase")
CREATE TABLE IF NOT EXISTS course_subjects (
    id          SERIAL PRIMARY KEY,
    course_id   INTEGER NOT NULL REFERENCES courses(id),
    subject_id  INTEGER NOT NULL REFERENCES subjects(id),
    teacher_id  INTEGER NOT NULL REFERENCES teachers(id),
    estado      BOOLEAN   NOT NULL DEFAULT TRUE,
    creado      TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (course_id, subject_id)
);

CREATE TABLE IF NOT EXISTS enrollments (
    id              SERIAL PRIMARY KEY,
    student_id      INTEGER NOT NULL REFERENCES students(id),
    course_id       INTEGER NOT NULL REFERENCES courses(id),
    enrollment_date DATE NOT NULL DEFAULT CURRENT_DATE,
    status          enrollmentstatus NOT NULL DEFAULT 'ACTIVE',
    estado          BOOLEAN   NOT NULL DEFAULT TRUE,
    creado          TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado     TIMESTAMP NOT NULL DEFAULT NOW()
);
-- Un estudiante solo puede tener una matrícula activa
CREATE UNIQUE INDEX IF NOT EXISTS ux_enrollments_active_student ON enrollments(student_id)
    WHERE status = 'ACTIVE' AND estado = TRUE;

CREATE TABLE IF NOT EXISTS schedules (
    id                SERIAL PRIMARY KEY,
    course_subject_id INTEGER NOT NULL REFERENCES course_subjects(id),
    day_of_week       dayofweek NOT NULL,
    start_time        TIME NOT NULL,
    end_time          TIME NOT NULL,
    estado            BOOLEAN   NOT NULL DEFAULT TRUE,
    creado            TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado       TIMESTAMP NOT NULL DEFAULT NOW(),
    CHECK (end_time > start_time)
);

-- ---------------------------------------------------------------------
-- 5. Asistencia, notas, actividades y entregas
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS attendances (
    id                SERIAL PRIMARY KEY,
    student_id        INTEGER NOT NULL REFERENCES students(id),
    course_subject_id INTEGER NOT NULL REFERENCES course_subjects(id),
    date              DATE NOT NULL,
    status            attendancestatus NOT NULL,
    estado            BOOLEAN   NOT NULL DEFAULT TRUE,
    creado            TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado       TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (student_id, course_subject_id, date)
);

CREATE TABLE IF NOT EXISTS grades (
    id                SERIAL PRIMARY KEY,
    student_id        INTEGER NOT NULL REFERENCES students(id),
    course_subject_id INTEGER NOT NULL REFERENCES course_subjects(id),
    period            period NOT NULL,
    value             NUMERIC(3, 1) NOT NULL CHECK (value BETWEEN 0 AND 10),
    estado            BOOLEAN   NOT NULL DEFAULT TRUE,
    creado            TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado       TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (student_id, course_subject_id, period)
);

CREATE TABLE IF NOT EXISTS assignments (
    id                SERIAL PRIMARY KEY,
    course_subject_id INTEGER NOT NULL REFERENCES course_subjects(id),
    title             VARCHAR NOT NULL,
    description       TEXT NOT NULL,
    due_date          DATE NOT NULL,
    estado            BOOLEAN   NOT NULL DEFAULT TRUE,
    creado            TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado       TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS submissions (
    id                 SERIAL PRIMARY KEY,
    assignment_id      INTEGER NOT NULL REFERENCES assignments(id),
    student_id         INTEGER NOT NULL REFERENCES students(id),
    contenido          TEXT NOT NULL,
    nota               NUMERIC(3, 1) CHECK (nota BETWEEN 0 AND 10),
    retroalimentacion  TEXT,
    fecha_calificacion TIMESTAMP,
    calificado_por     INTEGER REFERENCES teachers(id),
    estado             BOOLEAN   NOT NULL DEFAULT TRUE,
    creado             TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado        TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (assignment_id, student_id)
);

-- ---------------------------------------------------------------------
-- 6. PIAR
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS special_needs (
    id          SERIAL PRIMARY KEY,
    nombre      VARCHAR NOT NULL UNIQUE,
    descripcion VARCHAR,
    estado      BOOLEAN   NOT NULL DEFAULT TRUE,
    creado      TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS piars (
    id              SERIAL PRIMARY KEY,
    student_id      INTEGER NOT NULL REFERENCES students(id),
    special_need_id INTEGER NOT NULL REFERENCES special_needs(id),
    school_year     INTEGER NOT NULL,
    observaciones   TEXT NOT NULL,
    elaborado_por   INTEGER NOT NULL REFERENCES users(id),
    estado          BOOLEAN   NOT NULL DEFAULT TRUE,
    creado          TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado     TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (student_id, school_year)
);

CREATE TABLE IF NOT EXISTS piar_goals (
    id                SERIAL PRIMARY KEY,
    piar_id           INTEGER NOT NULL REFERENCES piars(id),
    course_subject_id INTEGER REFERENCES course_subjects(id),   -- NULL = meta general
    descripcion       TEXT NOT NULL,
    estado            BOOLEAN   NOT NULL DEFAULT TRUE,
    creado            TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado       TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS piar_adjustments (
    id                SERIAL PRIMARY KEY,
    piar_id           INTEGER NOT NULL REFERENCES piars(id),
    course_subject_id INTEGER REFERENCES course_subjects(id),   -- NULL = ajuste general
    descripcion       TEXT NOT NULL,
    estado            BOOLEAN   NOT NULL DEFAULT TRUE,
    creado            TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado       TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS piar_progress (
    id             SERIAL PRIMARY KEY,
    piar_goal_id   INTEGER NOT NULL REFERENCES piar_goals(id),
    period         period NOT NULL,
    nivel          progresslevel NOT NULL DEFAULT 'NOT_STARTED',
    observaciones  TEXT,
    registrado_por INTEGER NOT NULL REFERENCES users(id),
    estado         BOOLEAN   NOT NULL DEFAULT TRUE,
    creado         TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado    TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE (piar_goal_id, period)
);

-- ---------------------------------------------------------------------
-- 7. Comunicados
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS announcements (
    id            SERIAL PRIMARY KEY,
    titulo        VARCHAR NOT NULL,
    contenido     TEXT NOT NULL,
    publicado_por INTEGER NOT NULL REFERENCES users(id),
    estado        BOOLEAN   NOT NULL DEFAULT TRUE,
    creado        TIMESTAMP NOT NULL DEFAULT NOW(),
    actualizado   TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ---------------------------------------------------------------------
-- 8. Trigger: actualiza "actualizado" en cada UPDATE de todas las tablas
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION set_actualizado() RETURNS TRIGGER AS $$
BEGIN
    NEW.actualizado = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DO $$
DECLARE t TEXT;
BEGIN
    FOREACH t IN ARRAY ARRAY['roles', 'modules', 'role_modules', 'users', 'students', 'teachers', 'coordinators', 'rectors', 'courses', 'subjects', 'course_subjects',
                             'enrollments', 'schedules', 'attendances', 'grades', 'assignments', 'submissions',
                             'special_needs', 'piars', 'piar_goals', 'piar_adjustments', 'piar_progress',
                             'announcements']
    LOOP
        EXECUTE format('DROP TRIGGER IF EXISTS trg_%s_actualizado ON %I', t, t);
        EXECUTE format('CREATE TRIGGER trg_%s_actualizado BEFORE UPDATE ON %I
                        FOR EACH ROW EXECUTE FUNCTION set_actualizado()', t, t);
    END LOOP;
END $$;

-- ---------------------------------------------------------------------
-- 9. Datos iniciales: roles, módulos y permisos
-- ---------------------------------------------------------------------
INSERT INTO roles (nombre, descripcion) VALUES
    ('ADMIN',       'Administrador del sistema'),
    ('RECTOR',      'Rector de la institución'),
    ('COORDINATOR', 'Coordinador académico'),
    ('TEACHER',     'Docente'),
    ('STUDENT',     'Estudiante')
ON CONFLICT (nombre) DO NOTHING;

-- "ruta" es el identificador de la pantalla que usa la app móvil para armar el menú
INSERT INTO modules (nombre, ruta, descripcion) VALUES
    ('Mi perfil',             'mi-perfil',          '2. Datos personales del usuario'),
    ('Mi horario',            'mi-horario',         '2. Horario de clases del docente o del estudiante'),
    ('Asistencia',            'asistencia',         '3. Toma y consulta de asistencia por clase'),
    ('Mi asistencia',         'mi-asistencia',      '3. Historial de asistencia del estudiante'),
    ('Notas',                 'notas',              '4. Registro y consulta de notas por clase'),
    ('Mis notas',             'mis-notas',          '4. Notas y boletín del estudiante'),
    ('Actividades',           'actividades',        '5. Actividades que publica el docente'),
    ('Entregas',              'entregas',           '5. Revisión y calificación de entregas'),
    ('Mis actividades',       'mis-actividades',    '5. Actividades del curso del estudiante'),
    ('Mis entregas',          'mis-entregas',       '5. Respuestas del estudiante'),
    ('PIAR',                  'piar',               '6. Plan Individual de Ajustes Razonables'),
    ('Mi PIAR',               'mi-piar',            '6. PIAR del estudiante'),
    ('Comunicados',           'comunicados',        '7. Avisos institucionales'),
    ('Usuarios',              'usuarios',           '8. Cuentas de acceso'),
    ('Cursos y materias',     'cursos-materias',    '8. Cursos y materias'),
    ('Asignaciones',          'asignaciones',       '8. Docente por materia y curso'),
    ('Matrículas',            'matriculas',         '8. Estudiante en su curso'),
    ('Horarios',              'horarios',           '8. Horario de cada clase'),
    ('Tipos de discapacidad', 'tipos-discapacidad', '8. Catálogo para el PIAR')
ON CONFLICT (nombre) DO NOTHING;

-- Tabla de roles y permisos de la propuesta:
-- ALL = todos los datos; ASSIGNED = solo sus cursos (docente); OWN = solo lo propio
INSERT INTO role_modules (role_id, module_id, puede_ver, puede_crear, puede_editar, puede_eliminar, alcance)
SELECT r.id, m.id, p.ver, p.crear, p.editar, p.eliminar, p.alcance::permissionscope
FROM (VALUES
    -- ADMIN: control total en PIAR, Comunicados y Administración; consulta en lo académico
    ('ADMIN', 'Mi perfil',             TRUE, FALSE, TRUE,  FALSE, 'OWN'),
    ('ADMIN', 'Asistencia',            TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('ADMIN', 'Notas',                 TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('ADMIN', 'Actividades',           TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('ADMIN', 'Entregas',              TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('ADMIN', 'PIAR',                  TRUE, TRUE,  TRUE,  TRUE,  'ALL'),
    ('ADMIN', 'Comunicados',           TRUE, TRUE,  TRUE,  TRUE,  'ALL'),
    ('ADMIN', 'Usuarios',              TRUE, TRUE,  TRUE,  TRUE,  'ALL'),
    ('ADMIN', 'Cursos y materias',     TRUE, TRUE,  TRUE,  TRUE,  'ALL'),
    ('ADMIN', 'Asignaciones',          TRUE, TRUE,  TRUE,  TRUE,  'ALL'),
    ('ADMIN', 'Matrículas',            TRUE, TRUE,  FALSE, TRUE,  'ALL'),
    ('ADMIN', 'Horarios',              TRUE, TRUE,  TRUE,  TRUE,  'ALL'),
    ('ADMIN', 'Tipos de discapacidad', TRUE, TRUE,  TRUE,  TRUE,  'ALL'),
    -- RECTOR: consulta todo y publica comunicados
    ('RECTOR', 'Mi perfil',             TRUE, FALSE, TRUE,  FALSE, 'OWN'),
    ('RECTOR', 'Asistencia',            TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('RECTOR', 'Notas',                 TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('RECTOR', 'Actividades',           TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('RECTOR', 'Entregas',              TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('RECTOR', 'PIAR',                  TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('RECTOR', 'Comunicados',           TRUE, TRUE,  TRUE,  TRUE,  'ALL'),
    ('RECTOR', 'Usuarios',              TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('RECTOR', 'Cursos y materias',     TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('RECTOR', 'Asignaciones',          TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('RECTOR', 'Matrículas',            TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('RECTOR', 'Horarios',              TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('RECTOR', 'Tipos de discapacidad', TRUE, FALSE, FALSE, FALSE, 'ALL'),
    -- COORDINATOR: consulta todo, maneja el PIAR y hace matrículas
    ('COORDINATOR', 'Mi perfil',             TRUE, FALSE, TRUE,  FALSE, 'OWN'),
    ('COORDINATOR', 'Asistencia',            TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('COORDINATOR', 'Notas',                 TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('COORDINATOR', 'Actividades',           TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('COORDINATOR', 'Entregas',              TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('COORDINATOR', 'PIAR',                  TRUE, TRUE,  TRUE,  TRUE,  'ALL'),
    ('COORDINATOR', 'Comunicados',           TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('COORDINATOR', 'Usuarios',              TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('COORDINATOR', 'Cursos y materias',     TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('COORDINATOR', 'Asignaciones',          TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('COORDINATOR', 'Matrículas',            TRUE, TRUE,  FALSE, TRUE,  'ALL'),
    ('COORDINATOR', 'Horarios',              TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('COORDINATOR', 'Tipos de discapacidad', TRUE, FALSE, FALSE, FALSE, 'ALL'),
    -- TEACHER: trabaja solo con sus cursos
    ('TEACHER', 'Mi perfil',             TRUE, FALSE, TRUE,  FALSE, 'OWN'),
    ('TEACHER', 'Mi horario',            TRUE, FALSE, FALSE, FALSE, 'OWN'),
    ('TEACHER', 'Asistencia',            TRUE, TRUE,  TRUE,  FALSE, 'ASSIGNED'),
    ('TEACHER', 'Notas',                 TRUE, TRUE,  TRUE,  FALSE, 'ASSIGNED'),
    ('TEACHER', 'Actividades',           TRUE, TRUE,  TRUE,  TRUE,  'ASSIGNED'),
    ('TEACHER', 'Entregas',              TRUE, FALSE, TRUE,  FALSE, 'ASSIGNED'),
    ('TEACHER', 'PIAR',                  TRUE, TRUE,  TRUE,  TRUE,  'ASSIGNED'),
    ('TEACHER', 'Comunicados',           TRUE, FALSE, FALSE, FALSE, 'ALL'),
    ('TEACHER', 'Tipos de discapacidad', TRUE, FALSE, FALSE, FALSE, 'ALL'),
    -- STUDENT: solo su propia información
    ('STUDENT', 'Mi perfil',       TRUE, FALSE, TRUE,  FALSE, 'OWN'),
    ('STUDENT', 'Mi horario',      TRUE, FALSE, FALSE, FALSE, 'OWN'),
    ('STUDENT', 'Mi asistencia',   TRUE, FALSE, FALSE, FALSE, 'OWN'),
    ('STUDENT', 'Mis notas',       TRUE, FALSE, FALSE, FALSE, 'OWN'),
    ('STUDENT', 'Mis actividades', TRUE, FALSE, FALSE, FALSE, 'OWN'),
    ('STUDENT', 'Mis entregas',    TRUE, TRUE,  TRUE,  TRUE,  'OWN'),
    ('STUDENT', 'Mi PIAR',         TRUE, FALSE, FALSE, FALSE, 'OWN'),
    ('STUDENT', 'Comunicados',     TRUE, FALSE, FALSE, FALSE, 'ALL')
) AS p(rol, modulo, ver, crear, editar, eliminar, alcance)
JOIN roles r ON r.nombre = p.rol
JOIN modules m ON m.nombre = p.modulo
ON CONFLICT (role_id, module_id) DO NOTHING;

-- ---------------------------------------------------------------------
-- 10. Tipos de discapacidad iniciales (Decreto 1421 de 2017)
-- ---------------------------------------------------------------------
INSERT INTO special_needs (nombre, descripcion) VALUES
    ('Discapacidad física',                  'Limitaciones en la movilidad o el control del cuerpo.'),
    ('Discapacidad auditiva',                'Pérdida total o parcial de la audición.'),
    ('Discapacidad visual',                  'Baja visión o ceguera total o parcial.'),
    ('Sordoceguera',                         'Combinación de discapacidad auditiva y visual.'),
    ('Discapacidad intelectual',             'Limitaciones en el funcionamiento intelectual y la conducta adaptativa.'),
    ('Discapacidad psicosocial',             'Alteraciones de la salud mental que afectan la participación.'),
    ('Discapacidad múltiple',                'Presencia de dos o más tipos de discapacidad.'),
    ('Trastorno del espectro autista (TEA)', 'Dificultades en la comunicación y la interacción social.'),
    ('TDAH',                                 'Trastorno por déficit de atención e hiperactividad.')
ON CONFLICT (nombre) DO NOTHING;
