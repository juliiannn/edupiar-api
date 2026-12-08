import enum


class DayOfWeek(str, enum.Enum):
    MONDAY = "MONDAY"
    TUESDAY = "TUESDAY"
    WEDNESDAY = "WEDNESDAY"
    THURSDAY = "THURSDAY"
    FRIDAY = "FRIDAY"

    @property
    def label(self) -> str:
        return {"MONDAY": "lunes", "TUESDAY": "martes", "WEDNESDAY": "miércoles",
                "THURSDAY": "jueves", "FRIDAY": "viernes"}[self.value]

    @classmethod
    def from_date(cls, day) -> "DayOfWeek | None":
        """Día de la semana de una fecha; None si es sábado o domingo."""
        return list(cls)[day.weekday()] if day.weekday() < 5 else None
