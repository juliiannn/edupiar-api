from app.dto.camel_model import CamelModel


class CourseResponse(CamelModel):
    id: int
    name: str
    grade: str
    school_year: int
    estado: bool
