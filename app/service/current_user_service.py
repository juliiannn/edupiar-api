from typing import List, Optional

from fastapi import Depends

from app.config.access import Access
from app.exception import ForbiddenOperationException, ResourceNotFoundException
from app.model import CourseSubject, PermissionScope, RoleModule, Student, Teacher, User
from app.repository.course_subject_repository import CourseSubjectRepository
from app.repository.enrollment_repository import EnrollmentRepository
from app.repository.role_module_repository import RoleModuleRepository
from app.repository.student_repository import StudentRepository
from app.repository.teacher_repository import TeacherRepository


class CurrentUserService:
    """Operaciones sobre el usuario autenticado: perfiles, permisos y alcance (ALL / ASSIGNED / OWN)."""

    def __init__(
        self,
        teacher_repository: TeacherRepository = Depends(),
        student_repository: StudentRepository = Depends(),
        course_subject_repository: CourseSubjectRepository = Depends(),
        enrollment_repository: EnrollmentRepository = Depends(),
        role_module_repository: RoleModuleRepository = Depends(),
    ):
        self.teacher_repository = teacher_repository
        self.student_repository = student_repository
        self.course_subject_repository = course_subject_repository
        self.enrollment_repository = enrollment_repository
        self.role_module_repository = role_module_repository

    def find_teacher(self, user: User) -> Optional[Teacher]:
        return self.teacher_repository.find_active_by_user_id(user.id)

    def find_student(self, user: User) -> Optional[Student]:
        return self.student_repository.find_active_by_user_id(user.id)

    def require_teacher(self, user: User) -> Teacher:
        teacher = self.find_teacher(user)
        if teacher is None:
            raise ResourceNotFoundException("No se encontró el perfil de docente")
        return teacher

    def require_student(self, user: User) -> Student:
        student = self.find_student(user)
        if student is None:
            raise ResourceNotFoundException("No se encontró el perfil de estudiante")
        return student

    def get_user_permissions(self, user: User) -> List[RoleModule]:
        """Todos los permisos activos del rol del usuario (para armar el menú de la app)."""
        return self.role_module_repository.find_active_by_role(user.role_id)

    def get_current_course_id(self, student_id: int) -> Optional[int]:
        enrollment = self.enrollment_repository.find_current_by_student(student_id)
        return enrollment.course_id if enrollment else None

    def find_course_subject_in_scope(self, access: Access, course_subject_id: int) -> CourseSubject:
        """Devuelve la clase si el alcance lo permite: ALL = cualquiera; ASSIGNED = solo las del docente."""
        course_subject = self.course_subject_repository.find_active_by_id(course_subject_id)
        if course_subject is None:
            raise ResourceNotFoundException(f"Clase con id {course_subject_id} no encontrada")
        if access.scope == PermissionScope.ALL:
            return course_subject
        if access.scope == PermissionScope.ASSIGNED:
            teacher = self.find_teacher(access.user)
            if teacher is not None and course_subject.teacher_id == teacher.id:
                return course_subject
            raise ForbiddenOperationException("Solo puede acceder a las clases que tiene asignadas")
        raise ForbiddenOperationException("No tiene permisos suficientes")

    def ensure_student_in_scope(self, access: Access, student_id: int) -> None:
        """ALL = cualquier estudiante; ASSIGNED = estudiantes de los cursos del docente; OWN = el propio."""
        if access.scope == PermissionScope.ALL:
            return
        if access.scope == PermissionScope.OWN:
            student = self.find_student(access.user)
            if student is not None and student.id == student_id:
                return
        if access.scope == PermissionScope.ASSIGNED:
            teacher = self.find_teacher(access.user)
            if teacher is not None and self.course_subject_repository.teacher_teaches_student(teacher.id, student_id):
                return
        raise ForbiddenOperationException("Solo puede acceder a estudiantes de los cursos donde dicta clase")
