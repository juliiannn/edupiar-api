from fastapi import Depends

from app.dto.request.profile import UpdateProfileRequest
from app.dto.response.profile import ProfileResponse
from app.model import User, UserRole
from app.repository.course_repository import CourseRepository
from app.repository.user_repository import UserRepository
from app.service.current_user_service import CurrentUserService


class ProfileService:
    """Perfil del usuario autenticado. Solo puede cambiar su teléfono; el resto lo cambia el administrador."""

    def __init__(
        self,
        user_repository: UserRepository = Depends(),
        course_repository: CourseRepository = Depends(),
        current_user_service: CurrentUserService = Depends(),
    ):
        self.user_repository = user_repository
        self.course_repository = course_repository
        self.current_user_service = current_user_service

    def to_response(self, user: User) -> ProfileResponse:
        course_name = None
        student = self.current_user_service.find_student(user) if user.role == UserRole.STUDENT else None
        if student is not None:
            course_id = self.current_user_service.get_current_course_id(student.id)
            course = self.course_repository.find_active_by_id(course_id) if course_id else None
            course_name = course.name if course else None
        return ProfileResponse(
            id=user.id, document=user.document, email=user.email, full_name=user.full_name, phone=user.phone,
            role=user.role, course_name=course_name,
            guardian_name=student.guardian_name if student else None,
            guardian_phone=student.guardian_phone if student else None,
        )

    def get_my_profile(self, current_user: User) -> ProfileResponse:
        return self.to_response(current_user)

    def update_my_profile(self, current_user: User, request: UpdateProfileRequest) -> ProfileResponse:
        current_user.phone = request.phone
        self.user_repository.commit()
        self.user_repository.refresh(current_user)
        return self.to_response(current_user)
