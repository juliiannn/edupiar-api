from typing import List

from fastapi import Depends

from app.dto.request.special_need import CreateSpecialNeedRequest
from app.dto.response.special_need import SpecialNeedResponse
from app.exception import DuplicateResourceException, ResourceNotFoundException
from app.model import SpecialNeed
from app.repository.special_need_repository import SpecialNeedRepository


class SpecialNeedService:
    """Tipos de discapacidad que se usan en el PIAR."""

    def __init__(self, special_need_repository: SpecialNeedRepository = Depends()):
        self.special_need_repository = special_need_repository

    @staticmethod
    def to_response(s: SpecialNeed) -> SpecialNeedResponse:
        return SpecialNeedResponse(id=s.id, nombre=s.nombre, descripcion=s.descripcion, estado=s.estado)

    def find_or_404(self, special_need_id: int) -> SpecialNeed:
        s = self.special_need_repository.find_active_by_id(special_need_id)
        if s is None:
            raise ResourceNotFoundException(f"Tipo de discapacidad con id {special_need_id} no encontrado")
        return s

    def get_special_needs(self, include_inactive: bool) -> List[SpecialNeedResponse]:
        return [self.to_response(s) for s in self.special_need_repository.find_all(include_inactive)]

    def create_special_need(self, request: CreateSpecialNeedRequest) -> SpecialNeedResponse:
        if self.special_need_repository.exists_by_name(request.nombre):
            raise DuplicateResourceException("Ya existe un tipo de discapacidad con ese nombre")
        s = SpecialNeed(nombre=request.nombre, descripcion=request.descripcion)
        return self.to_response(self.special_need_repository.save(s))

    def update_special_need(self, special_need_id: int, request: CreateSpecialNeedRequest) -> SpecialNeedResponse:
        s = self.find_or_404(special_need_id)
        if self.special_need_repository.exists_by_name(request.nombre, exclude_id=s.id):
            raise DuplicateResourceException("Ya existe un tipo de discapacidad con ese nombre")
        s.nombre, s.descripcion = request.nombre, request.descripcion
        self.special_need_repository.commit()
        self.special_need_repository.refresh(s)
        return self.to_response(s)

    def deactivate_special_need(self, special_need_id: int) -> SpecialNeedResponse:
        s = self.find_or_404(special_need_id)
        s.estado = False
        self.special_need_repository.commit()
        self.special_need_repository.refresh(s)
        return self.to_response(s)
