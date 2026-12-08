from typing import List, Optional

from fastapi import Depends

from app.dto.request.course import CreateCourseRequest
from app.dto.response.course import CourseResponse
from app.exception import DuplicateResourceException, ResourceNotFoundException
from app.model import Course
from app.repository.course_repository import CourseRepository


class CourseService:

    def __init__(self, course_repository: CourseRepository = Depends()):
        self.course_repository = course_repository

    @staticmethod
    def to_response(c: Course) -> CourseResponse:
        return CourseResponse(id=c.id, name=c.name, grade=c.grade, school_year=c.school_year, estado=c.estado)

    def find_or_404(self, course_id: int) -> Course:
        course = self.course_repository.find_active_by_id(course_id)
        if course is None:
            raise ResourceNotFoundException(f"Curso con id {course_id} no encontrado")
        return course

    def get_courses(self, school_year: Optional[int], include_inactive: bool) -> List[CourseResponse]:
        return [self.to_response(c) for c in self.course_repository.find_all(school_year, include_inactive)]

    def create_course(self, request: CreateCourseRequest) -> CourseResponse:
        if self.course_repository.exists_by_name_and_year(request.name, request.school_year):
            raise DuplicateResourceException("Ya existe un curso con ese nombre en ese año")
        course = Course(name=request.name, grade=request.grade, school_year=request.school_year)
        return self.to_response(self.course_repository.save(course))

    def update_course(self, course_id: int, request: CreateCourseRequest) -> CourseResponse:
        course = self.find_or_404(course_id)
        if self.course_repository.exists_by_name_and_year(request.name, request.school_year, exclude_id=course.id):
            raise DuplicateResourceException("Ya existe un curso con ese nombre en ese año")
        course.name, course.grade, course.school_year = request.name, request.grade, request.school_year
        self.course_repository.commit()
        self.course_repository.refresh(course)
        return self.to_response(course)

    def deactivate_course(self, course_id: int) -> CourseResponse:
        course = self.find_or_404(course_id)
        course.estado = False
        self.course_repository.commit()
        self.course_repository.refresh(course)
        return self.to_response(course)
