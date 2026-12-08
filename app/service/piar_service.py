from typing import List, Optional

from fastapi import Depends

from app.config.access import Access
from app.dto.request.piar import (CreatePiarAdjustmentRequest, CreatePiarGoalRequest, CreatePiarRequest,
                                  SavePiarProgressRequest, UpdatePiarRequest)
from app.dto.response.piar import (PiarAdjustmentResponse, PiarGoalResponse, PiarProgressResponse, PiarResponse)
from app.exception import (DuplicateResourceException, InvalidRequestException, ResourceNotFoundException)
from app.model import PermissionScope, Piar, PiarAdjustment, PiarGoal, PiarProgress, User
from app.repository.course_repository import CourseRepository
from app.repository.course_subject_repository import CourseSubjectRepository
from app.repository.piar_adjustment_repository import PiarAdjustmentRepository
from app.repository.piar_goal_repository import PiarGoalRepository
from app.repository.piar_progress_repository import PiarProgressRepository
from app.repository.piar_repository import PiarRepository
from app.repository.student_repository import StudentRepository
from app.service.current_user_service import CurrentUserService
from app.service.special_need_service import SpecialNeedService

# Alcance según role_modules: ALL (administrador, coordinador y rector) = cualquier estudiante;
# ASSIGNED (docente) = solo estudiantes matriculados en cursos donde dicta clase; OWN (estudiante) = el propio.


class PiarService:

    def __init__(
        self,
        piar_repository: PiarRepository = Depends(),
        goal_repository: PiarGoalRepository = Depends(),
        adjustment_repository: PiarAdjustmentRepository = Depends(),
        progress_repository: PiarProgressRepository = Depends(),
        student_repository: StudentRepository = Depends(),
        course_repository: CourseRepository = Depends(),
        course_subject_repository: CourseSubjectRepository = Depends(),
        special_need_service: SpecialNeedService = Depends(),
        current_user_service: CurrentUserService = Depends(),
    ):
        self.piar_repository = piar_repository
        self.goal_repository = goal_repository
        self.adjustment_repository = adjustment_repository
        self.progress_repository = progress_repository
        self.student_repository = student_repository
        self.course_repository = course_repository
        self.course_subject_repository = course_subject_repository
        self.special_need_service = special_need_service
        self.current_user_service = current_user_service

    # ----- respuestas -----
    @staticmethod
    def progress_response(p: PiarProgress) -> PiarProgressResponse:
        return PiarProgressResponse(id=p.id, piar_goal_id=p.piar_goal_id, period=p.period, nivel=p.nivel,
                                    observaciones=p.observaciones, registrado_por_nombre=p.registrar.full_name,
                                    actualizado=p.actualizado)

    def goal_response(self, g: PiarGoal) -> PiarGoalResponse:
        return PiarGoalResponse(
            id=g.id, piar_id=g.piar_id, course_subject_id=g.course_subject_id,
            subject_name=g.course_subject.subject.name if g.course_subject else "General", descripcion=g.descripcion,
            progress=[self.progress_response(p) for p in g.progress if p.estado],
        )

    @staticmethod
    def adjustment_response(a: PiarAdjustment) -> PiarAdjustmentResponse:
        return PiarAdjustmentResponse(
            id=a.id, piar_id=a.piar_id, course_subject_id=a.course_subject_id,
            subject_name=a.course_subject.subject.name if a.course_subject else "General", descripcion=a.descripcion,
        )

    def to_response(self, p: Piar) -> PiarResponse:
        course_id = self.current_user_service.get_current_course_id(p.student_id)
        course = self.course_repository.find_active_by_id(course_id) if course_id else None
        return PiarResponse(
            id=p.id, student_id=p.student_id, student_name=p.student.user.full_name,
            course_name=course.name if course else None, special_need_id=p.special_need_id,
            special_need_name=p.special_need.nombre, school_year=p.school_year, observaciones=p.observaciones,
            elaborado_por_nombre=p.author.full_name,
            goals=[self.goal_response(g) for g in p.goals if g.estado],
            adjustments=[self.adjustment_response(a) for a in p.adjustments if a.estado],
            estado=p.estado, creado=p.creado,
        )

    # ----- búsquedas con alcance -----
    def find_in_scope(self, access: Access, piar_id: int) -> Piar:
        piar = self.piar_repository.find_by_id(piar_id)
        if piar is None:
            raise ResourceNotFoundException(f"PIAR con id {piar_id} no encontrado")
        self.current_user_service.ensure_student_in_scope(access, piar.student_id)
        return piar

    def _find_active_in_scope(self, access: Access, piar_id: int) -> Piar:
        piar = self.find_in_scope(access, piar_id)
        if not piar.estado:
            raise InvalidRequestException("El PIAR está desactivado")
        return piar

    def _validate_course_subject(self, piar: Piar, course_subject_id: Optional[int]) -> None:
        """La meta o el ajuste por materia debe ser de una clase del curso del estudiante."""
        if course_subject_id is None:
            return
        cs = self.course_subject_repository.find_active_by_id(course_subject_id)
        if cs is None or cs.course_id != self.current_user_service.get_current_course_id(piar.student_id):
            raise InvalidRequestException("La materia no pertenece al curso del estudiante")

    # ----- plan -----
    def get_piars(self, access: Access, school_year: Optional[int], special_need_id: Optional[int],
                  include_inactive: bool) -> List[PiarResponse]:
        piars = self.piar_repository.find_all(school_year, special_need_id, include_inactive)
        if access.scope == PermissionScope.ASSIGNED:
            teacher = self.current_user_service.require_teacher(access.user)
            piars = [p for p in piars if self.course_subject_repository.teacher_teaches_student(teacher.id, p.student_id)]
        return [self.to_response(p) for p in piars]

    def get_piar_by_id(self, access: Access, piar_id: int) -> PiarResponse:
        return self.to_response(self.find_in_scope(access, piar_id))

    def get_my_piar(self, current_user: User) -> PiarResponse:
        student = self.current_user_service.require_student(current_user)
        piar = self.piar_repository.find_current_by_student(student.id)
        if piar is None:
            raise ResourceNotFoundException("No tiene un PIAR registrado")
        return self.to_response(piar)

    def create_piar(self, access: Access, request: CreatePiarRequest) -> PiarResponse:
        if self.student_repository.find_active_by_id(request.student_id) is None:
            raise ResourceNotFoundException(f"Estudiante con id {request.student_id} no encontrado")
        self.current_user_service.ensure_student_in_scope(access, request.student_id)
        self.special_need_service.find_or_404(request.special_need_id)
        if self.piar_repository.exists_by_student_and_year(request.student_id, request.school_year):
            raise DuplicateResourceException("El estudiante ya tiene un PIAR para ese año")
        piar = Piar(student_id=request.student_id, special_need_id=request.special_need_id,
                    school_year=request.school_year, observaciones=request.observaciones, elaborado_por=access.user.id)
        return self.to_response(self.piar_repository.save(piar))

    def update_piar(self, access: Access, piar_id: int, request: UpdatePiarRequest) -> PiarResponse:
        piar = self._find_active_in_scope(access, piar_id)
        self.special_need_service.find_or_404(request.special_need_id)
        piar.special_need_id, piar.observaciones = request.special_need_id, request.observaciones
        self.piar_repository.commit()
        self.piar_repository.refresh(piar)
        return self.to_response(piar)

    def deactivate_piar(self, access: Access, piar_id: int) -> PiarResponse:
        piar = self._find_active_in_scope(access, piar_id)
        piar.estado = False
        self.piar_repository.commit()
        self.piar_repository.refresh(piar)
        return self.to_response(piar)

    # ----- metas, ajustes y avance -----
    def create_goal(self, access: Access, request: CreatePiarGoalRequest) -> PiarGoalResponse:
        piar = self._find_active_in_scope(access, request.piar_id)
        self._validate_course_subject(piar, request.course_subject_id)
        goal = PiarGoal(piar_id=piar.id, course_subject_id=request.course_subject_id, descripcion=request.descripcion)
        return self.goal_response(self.goal_repository.save(goal))

    def deactivate_goal(self, access: Access, goal_id: int) -> PiarGoalResponse:
        goal = self.goal_repository.find_active_by_id(goal_id)
        if goal is None:
            raise ResourceNotFoundException(f"Meta con id {goal_id} no encontrada")
        self._find_active_in_scope(access, goal.piar_id)
        goal.estado = False
        self.goal_repository.commit()
        self.goal_repository.refresh(goal)
        return self.goal_response(goal)

    def create_adjustment(self, access: Access, request: CreatePiarAdjustmentRequest) -> PiarAdjustmentResponse:
        piar = self._find_active_in_scope(access, request.piar_id)
        self._validate_course_subject(piar, request.course_subject_id)
        adjustment = PiarAdjustment(piar_id=piar.id, course_subject_id=request.course_subject_id,
                                    descripcion=request.descripcion)
        return self.adjustment_response(self.adjustment_repository.save(adjustment))

    def deactivate_adjustment(self, access: Access, adjustment_id: int) -> PiarAdjustmentResponse:
        adjustment = self.adjustment_repository.find_active_by_id(adjustment_id)
        if adjustment is None:
            raise ResourceNotFoundException(f"Ajuste con id {adjustment_id} no encontrado")
        self._find_active_in_scope(access, adjustment.piar_id)
        adjustment.estado = False
        self.adjustment_repository.commit()
        self.adjustment_repository.refresh(adjustment)
        return self.adjustment_response(adjustment)

    def save_progress(self, access: Access, request: SavePiarProgressRequest) -> PiarProgressResponse:
        """Registra o corrige el avance de una meta en un periodo (un registro por meta y periodo)."""
        goal = self.goal_repository.find_active_by_id(request.piar_goal_id)
        if goal is None:
            raise ResourceNotFoundException(f"Meta con id {request.piar_goal_id} no encontrada")
        self._find_active_in_scope(access, goal.piar_id)
        progress = self.progress_repository.find_by_goal_and_period(goal.id, request.period)
        if progress is None:
            progress = self.progress_repository.add(PiarProgress(piar_goal_id=goal.id, period=request.period))
        progress.nivel, progress.observaciones = request.nivel, request.observaciones
        progress.registrado_por, progress.estado = access.user.id, True
        self.progress_repository.commit()
        self.progress_repository.refresh(progress)
        return self.progress_response(progress)
