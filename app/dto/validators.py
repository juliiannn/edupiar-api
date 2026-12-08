def validate_not_blank(v: str) -> str:
    if v is None or not v.strip():
        raise ValueError("No puede estar vacío")
    return v.strip()


def validate_document_format(v: str) -> str:
    if not v.isdigit() or not (6 <= len(v) <= 15):
        raise ValueError("El documento debe tener entre 6 y 15 dígitos numéricos")
    return v


def validate_grade_value(v):
    if v is not None and not (0 <= v <= 10):
        raise ValueError("La nota debe estar entre 0 y 10")
    return v
