import enum


class PermissionScope(str, enum.Enum):
    """ALL = todos los datos; ASSIGNED = solo sus cursos (docente); OWN = solo lo propio."""
    ALL = "ALL"
    ASSIGNED = "ASSIGNED"
    OWN = "OWN"
