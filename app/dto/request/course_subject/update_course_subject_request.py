from app.dto.camel_model import CamelModel


class UpdateCourseSubjectRequest(CamelModel):
    teacher_id: int
