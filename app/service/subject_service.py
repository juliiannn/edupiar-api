from typing import List

from fastapi import Depends

from app.dto.request.subject import CreateSubjectRequest
from app.dto.response.subject import SubjectResponse
from app.exception import DuplicateResourceException, ResourceNotFoundException
from app.model import Subject
from app.repository.subject_repository import SubjectRepository


class SubjectService:

    def __init__(self, subject_repository: SubjectRepository = Depends()):
        self.subject_repository = subject_repository

    @staticmethod
    def to_response(s: Subject) -> SubjectResponse:
        return SubjectResponse(id=s.id, name=s.name, estado=s.estado)

    def find_or_404(self, subject_id: int) -> Subject:
        subject = self.subject_repository.find_active_by_id(subject_id)
        if subject is None:
            raise ResourceNotFoundException(f"Materia con id {subject_id} no encontrada")
        return subject

    def get_subjects(self, include_inactive: bool) -> List[SubjectResponse]:
        return [self.to_response(s) for s in self.subject_repository.find_all(include_inactive)]

    def create_subject(self, request: CreateSubjectRequest) -> SubjectResponse:
        if self.subject_repository.exists_by_name(request.name):
            raise DuplicateResourceException("Ya existe una materia con ese nombre")
        return self.to_response(self.subject_repository.save(Subject(name=request.name)))

    def update_subject(self, subject_id: int, request: CreateSubjectRequest) -> SubjectResponse:
        subject = self.find_or_404(subject_id)
        if self.subject_repository.exists_by_name(request.name, exclude_id=subject.id):
            raise DuplicateResourceException("Ya existe una materia con ese nombre")
        subject.name = request.name
        self.subject_repository.commit()
        self.subject_repository.refresh(subject)
        return self.to_response(subject)

    def deactivate_subject(self, subject_id: int) -> SubjectResponse:
        subject = self.find_or_404(subject_id)
        subject.estado = False
        self.subject_repository.commit()
        self.subject_repository.refresh(subject)
        return self.to_response(subject)
