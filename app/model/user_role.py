import enum


class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    RECTOR = "RECTOR"
    COORDINATOR = "COORDINATOR"
    TEACHER = "TEACHER"
    STUDENT = "STUDENT"
