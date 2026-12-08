from datetime import date
from typing import Optional

from app.dto.camel_model import CamelModel
from app.dto.response.submission.submission_response import SubmissionResponse


class AssignmentResponse(CamelModel):
    id: int
    course_subject_id: int
    course_name: str
    subject_name: str
    teacher_name: str
    title: str
    description: str
    due_date: date
    submissions_count: Optional[int] = None          # docente y directivos
    my_submission: Optional[SubmissionResponse] = None  # estudiante
