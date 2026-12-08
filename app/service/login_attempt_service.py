import threading
from datetime import datetime, timedelta

from app.config.settings import settings
from app.exception import TooManyRequestsException

# Se guarda en memoria del servidor (basta para una sola instancia, como en Render gratis).
_lock = threading.Lock()
_failures: dict[str, int] = {}               # correo -> intentos fallidos seguidos
_locked_until: dict[str, datetime] = {}      # correo -> hasta cuándo está bloqueado


class LoginAttemptService:
    """Bloquea un correo unos minutos después de varios intentos fallidos seguidos (evita adivinar contraseñas)."""

    def ensure_not_locked(self, email: str) -> None:
        with _lock:
            until = _locked_until.get(email)
            if until is None:
                return
            remaining = until - datetime.now()
            if remaining.total_seconds() <= 0:
                _locked_until.pop(email, None)
                _failures.pop(email, None)
                return
        minutes = max(1, round(remaining.total_seconds() / 60))
        raise TooManyRequestsException(
            f"Demasiados intentos fallidos. Intente de nuevo en {minutes} minuto{'s' if minutes > 1 else ''}")

    def register_failure(self, email: str) -> None:
        with _lock:
            _failures[email] = _failures.get(email, 0) + 1
            if _failures[email] >= settings.LOGIN_MAX_ATTEMPTS:
                _locked_until[email] = datetime.now() + timedelta(minutes=settings.LOGIN_LOCK_MINUTES)

    def register_success(self, email: str) -> None:
        with _lock:
            _failures.pop(email, None)
            _locked_until.pop(email, None)
