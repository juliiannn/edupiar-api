from app.dto.camel_model import CamelModel


class SubjectResponse(CamelModel):
    id: int
    name: str
    estado: bool
