"""Escala de calificación: de 0,0 a 10,0. Se aprueba con PASSING_GRADE (6,5 por defecto)."""
from app.config.settings import settings

MIN_GRADE = 0.0
MAX_GRADE = 10.0
PASSING_GRADE = settings.PASSING_GRADE


def is_passing(value: float | None) -> bool | None:
    return None if value is None else float(value) >= PASSING_GRADE
