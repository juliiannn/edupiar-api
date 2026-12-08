from typing import List, Optional

from fastapi import Depends

from app.config.security_config import hash_password
from app.dto.request.user import CreateUserRequest, UpdateUserRequest
from app.dto.response.user import UserResponse
from app.exception import DuplicateResourceException, InvalidRequestException, ResourceNotFoundException
from app.model import Coordinator, Rector, Student, Teacher, User, UserRole
from app.repository.coordinator_repository import CoordinatorRepository
from app.repository.rector_repository import RectorRepository
from app.repository.role_repository import RoleRepository
from app.repository.student_repository import StudentRepository
from app.repository.teacher_repository import TeacherRepository
from app.repository.user_repository import UserRepository

# Perfil que se crea junto con la cuenta según el rol (el administrador no tiene perfil)
_PROFILE_CLASS = {UserRole.STUDENT: Student, UserRole.TEACHER: Teacher,
                  UserRole.COORDINATOR: Coordinator, UserRole.RECTOR: Rector}


class UserService:
    """Cuentas de acceso y su perfil por rol. La contraseña inicial es el número de documento
    y se pide cambiarla en el primer ingreso."""

    def __init__(
        self,
        user_repository: UserRepository = Depends(),
        role_repository: RoleRepository = Depends(),
        student_repository: StudentRepository = Depends(),
        teacher_repository: TeacherRepository = Depends(),
        coordinator_repository: CoordinatorRepository = Depends(),
        rector_repository: RectorRepository = Depends(),
    ):
        self.user_repository = user_repository
        self.role_repository = role_repository
        self.profile_repositories = {
            UserRole.STUDENT: student_repository, UserRole.TEACHER: teacher_repository,
            UserRole.COORDINATOR: coordinator_repository, UserRole.RECTOR: rector_repository,
        }

    @staticmethod
    def to_response(u: User) -> UserResponse:
        student, teacher = u.student_profile, u.teacher_profile
        return UserResponse(
            id=u.id, document=u.document, email=u.email, full_name=u.full_name, phone=u.phone, role=u.role,
            student_id=student.id if student else None, teacher_id=teacher.id if teacher else None,
            guardian_name=student.guardian_name if student else None,
            guardian_phone=student.guardian_phone if student else None,
            must_change_password=u.must_change_password, estado=u.estado, creado=u.creado,
        )

    def find_or_404(self, user_id: int) -> User:
        user = self.user_repository.find_by_id(user_id)
        if user is None:
            raise ResourceNotFoundException(f"Usuario con id {user_id} no encontrado")
        return user

    def _profile(self, user: User):
        repository = self.profile_repositories.get(user.role)
        return repository.find_by_user_id(user.id) if repository else None

    def get_users(self, role: Optional[UserRole], search: Optional[str], include_inactive: bool) -> List[UserResponse]:
        users = self.user_repository.search(role.value if role else None, search, include_inactive)
        return [self.to_response(u) for u in users]

    def get_user_by_id(self, user_id: int) -> UserResponse:
        return self.to_response(self.find_or_404(user_id))

    def create_user(self, request: CreateUserRequest) -> UserResponse:
        email = request.email.strip().lower()
        if self.user_repository.exists_by_email(email):
            raise DuplicateResourceException("Ya existe un usuario con ese correo")
        if self.user_repository.exists_by_document(request.document):
            raise DuplicateResourceException("Ya existe un usuario con ese documento")
        role = self.role_repository.find_active_by_name(request.role.value)
        if role is None:
            raise ResourceNotFoundException(f"Rol {request.role.value} no encontrado")
        user = User(document=request.document, email=email, full_name=request.full_name, phone=request.phone,
                    password=hash_password(request.document), must_change_password=True, role_id=role.id)
        self.user_repository.add(user)
        self.user_repository.flush()   # para tener user.id antes de crear el perfil
        profile_class = _PROFILE_CLASS.get(request.role)
        if profile_class is Student:
            self.user_repository.add(Student(user_id=user.id, guardian_name=request.guardian_name,
                                             guardian_phone=request.guardian_phone))
        elif profile_class is not None:
            self.user_repository.add(profile_class(user_id=user.id))
        self.user_repository.commit()
        self.user_repository.refresh(user)
        return self.to_response(user)

    def update_user(self, user_id: int, request: UpdateUserRequest) -> UserResponse:
        user = self.find_or_404(user_id)
        email = request.email.strip().lower()
        if self.user_repository.exists_by_email_and_id_not(email, user.id):
            raise DuplicateResourceException("Ya existe un usuario con ese correo")
        user.email, user.full_name, user.phone = email, request.full_name, request.phone
        if user.student_profile is not None:
            user.student_profile.guardian_name = request.guardian_name
            user.student_profile.guardian_phone = request.guardian_phone
        self.user_repository.commit()
        self.user_repository.refresh(user)
        return self.to_response(user)

    def _set_active(self, user: User, active: bool) -> UserResponse:
        """Activa o desactiva la cuenta junto con su perfil."""
        user.estado = active
        profile = self._profile(user)
        if profile is not None:
            profile.estado = active
        self.user_repository.commit()
        self.user_repository.refresh(user)
        return self.to_response(user)

    def deactivate_user(self, user_id: int, current_user: User) -> UserResponse:
        user = self.find_or_404(user_id)
        if user.id == current_user.id:
            raise InvalidRequestException("No puede desactivar su propia cuenta")
        return self._set_active(user, False)

    def activate_user(self, user_id: int) -> UserResponse:
        return self._set_active(self.find_or_404(user_id), True)

    def reset_password(self, user_id: int) -> UserResponse:
        """La contraseña vuelve a ser el número de documento y se pedirá cambiarla al ingresar."""
        user = self.find_or_404(user_id)
        user.password = hash_password(user.document)
        user.must_change_password = True
        user.token_version += 1   # cierra las sesiones abiertas de ese usuario
        self.user_repository.commit()
        self.user_repository.refresh(user)
        return self.to_response(user)
