from typing import List, Optional

from fastapi import Depends

from app.dto.request.enrollment import CreateEnrollmentRequest
from app.dto.response.enrollment import EnrollmentResponse
from app.exception import DuplicateResourceException, InvalidStatusTransitionException, ResourceNotFoundException
from app.model import Enrollment, EnrollmentStatus
from app.repository.enrollment_repository import EnrollmentRepository
from app.repository.student_repository import StudentRepository
from app.service.course_service import CourseService


class EnrollmentService:
    """Matrículas: un estudiante está en un solo curso a la vez."""

    def __init__(
        self,
        enrollment_repository: EnrollmentRepository = Depends(),
        student_repository: StudentRepository = Depends(),
        course_service: CourseService = Depends(),
    ):
        self.enrollment_repository = enrollment_repository
        self.student_repository = student_repository
        self.course_service = course_service

    @staticmethod
    def to_response(e: Enrollment) -> EnrollmentResponse:
        return EnrollmentResponse(
            id=e.id, student_id=e.student_id, student_name=e.student.user.full_name, student_document=e.student.user.document,
            course_id=e.course_id, course_name=e.course.name, enrollment_date=e.enrollment_date, status=e.status,
        )

    def get_enrollments(self, course_id: Optional[int], include_cancelled: bool) -> List[EnrollmentResponse]:
        return [self.to_response(e) for e in self.enrollment_repository.find_all(course_id, include_cancelled)]

    def create_enrollment(self, request: CreateEnrollmentRequest) -> EnrollmentResponse:
        if self.student_repository.find_active_by_id(request.student_id) is None:
            raise ResourceNotFoundException(f"Estudiante con id {request.student_id} no encontrado")
        self.course_service.find_or_404(request.course_id)
        current = self.enrollment_repository.find_current_by_student(request.student_id)
        if current is not None:
            raise DuplicateResourceException(
                f"El estudiante ya está matriculado en {current.course.name}. Cancele esa matrícula primero")
        enrollment = Enrollment(student_id=request.student_id, course_id=request.course_id)
        return self.to_response(self.enrollment_repository.save(enrollment))

    def cancel_enrollment(self, enrollment_id: int) -> EnrollmentResponse:
        enrollment = self.enrollment_repository.find_active_by_id(enrollment_id)
        if enrollment is None:
            raise ResourceNotFoundException(f"Matrícula con id {enrollment_id} no encontrada")
        if enrollment.status != EnrollmentStatus.ACTIVE:
            raise InvalidStatusTransitionException("Solo se pueden cancelar matrículas activas")
        enrollment.status = EnrollmentStatus.CANCELLED
        self.enrollment_repository.commit()
        self.enrollment_repository.refresh(enrollment)
        return self.to_response(enrollment)
