from typing import List

from fastapi import Depends

from app.config.security_config import hash_password, verify_password
from app.dto.request.auth import ChangePasswordRequest, LoginRequest
from app.dto.response.auth import TokenResponse
from app.dto.response.role_module import MyPermissionResponse
from app.exception import ForbiddenOperationException, InvalidCredentialsException, InvalidRequestException
from app.model import User
from app.repository.user_repository import UserRepository
from app.service.current_user_service import CurrentUserService
from app.service.jwt_service import JwtService
from app.service.login_attempt_service import LoginAttemptService


class AuthService:

    def __init__(
        self,
        user_repository: UserRepository = Depends(),
        jwt_service: JwtService = Depends(),
        current_user_service: CurrentUserService = Depends(),
        login_attempt_service: LoginAttemptService = Depends(),
    ):
        self.login_attempt_service = login_attempt_service
        self.user_repository = user_repository
        self.jwt_service = jwt_service
        self.current_user_service = current_user_service

    def login(self, request: LoginRequest) -> TokenResponse:
        email = request.email.strip().lower()
        self.login_attempt_service.ensure_not_locked(email)
        user = self.user_repository.find_by_email(email)

        if user is None or not verify_password(request.password, user.password):
            self.login_attempt_service.register_failure(email)
            raise InvalidCredentialsException("Correo o contraseña incorrectos")
        self.login_attempt_service.register_success(email)
        if not user.estado or not user.enabled or not user.role_ref.estado:
            raise ForbiddenOperationException("Su cuenta está desactivada. Comuníquese con el administrador")
        return self.build_token(user)

    def build_token(self, user: User) -> TokenResponse:
        token = self.jwt_service.create_access_token(email=user.email, role=user.role.value, version=user.token_version)
        return TokenResponse(
            access_token=token, expires_in=self.jwt_service.expiration_minutes * 60,
            must_change_password=user.must_change_password, role=user.role, user_id=user.id,
            full_name=user.full_name,
        )

    def change_password(self, current_user: User, request: ChangePasswordRequest) -> TokenResponse:
        """Cambia la contraseña, invalida los tokens anteriores y devuelve uno nuevo para seguir en la app."""
        if not verify_password(request.current_password, current_user.password):
            raise InvalidCredentialsException("La contraseña actual no es correcta")
        if verify_password(request.new_password, current_user.password):
            raise InvalidRequestException("La nueva contraseña debe ser diferente a la actual")

        current_user.password = hash_password(request.new_password)
        current_user.must_change_password = False
        current_user.token_version += 1
        self.user_repository.commit()
        self.user_repository.refresh(current_user)
        return self.build_token(current_user)

    def get_my_permissions(self, current_user: User) -> List[MyPermissionResponse]:
        """Módulos y permisos del usuario autenticado (sirve para armar el menú de la app)."""
        permissions = self.current_user_service.get_user_permissions(current_user)
        return [
            MyPermissionResponse(
                modulo=p.module.nombre, ruta=p.module.ruta, puede_ver=p.puede_ver, puede_crear=p.puede_crear,
                puede_editar=p.puede_editar, puede_eliminar=p.puede_eliminar, alcance=p.alcance,
            )
            for p in permissions
        ]
