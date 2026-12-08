from typing import List, Optional

from sqlalchemy import func

from app.model import Submission
from app.repository.base_repository import BaseRepository


class SubmissionRepository(BaseRepository):

    def find_active_by_id(self, submission_id: int) -> Optional[Submission]:
        return self.db.query(Submission).filter(Submission.id == submission_id, Submission.estado.is_(True)).first()

    def find_by_assignment_and_student(self, assignment_id: int, student_id: int) -> Optional[Submission]:
        """Incluye las desactivadas: si el estudiante vuelve a entregar, se reutiliza el registro."""
        return self.db.query(Submission).filter(
            Submission.assignment_id == assignment_id, Submission.student_id == student_id
        ).first()

    def find_active_by_assignment(self, assignment_id: int) -> List[Submission]:
        return self.db.query(Submission).filter(
            Submission.assignment_id == assignment_id, Submission.estado.is_(True)
        ).order_by(Submission.creado).all()

    def find_active_by_student(self, student_id: int) -> List[Submission]:
        return self.db.query(Submission).filter(
            Submission.student_id == student_id, Submission.estado.is_(True)
        ).order_by(Submission.actualizado.desc()).all()

    def count_active_by_assignment(self, assignment_id: int) -> int:
        return self.db.query(func.count(Submission.id)).filter(
            Submission.assignment_id == assignment_id, Submission.estado.is_(True)
        ).scalar()
