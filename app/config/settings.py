import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Variables de entorno (archivo .env)."""

    APP_NAME: str = "EduPIAR Móvil API"
    APP_VERSION: str = "1.0.0"

    DATABASE_URL: str | None = os.getenv("DATABASE_URL")

    JWT_SECRET: str = os.getenv("JWT_SECRET", "")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = int(os.getenv("JWT_EXPIRATION_MINUTES", "480"))

    # Intentos fallidos de inicio de sesión antes de bloquear el correo por unos minutos
    LOGIN_MAX_ATTEMPTS: int = int(os.getenv("LOGIN_MAX_ATTEMPTS", "5"))
    LOGIN_LOCK_MINUTES: int = int(os.getenv("LOGIN_LOCK_MINUTES", "5"))

    CORS_ORIGINS: list[str] = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]

    # Nota mínima para aprobar (escala de 0 a 10). Ver app/config/grade_scale.py
    PASSING_GRADE: float = float(os.getenv("PASSING_GRADE", "6.5"))

    # Primer administrador: se crea al arrancar si todavía no existe ninguno
    ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "admin@edupiar.com").strip().lower()
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "Admin2026*")
    ADMIN_NAME: str = os.getenv("ADMIN_NAME", "Administrador del Sistema")
    ADMIN_DOCUMENT: str = os.getenv("ADMIN_DOCUMENT", "1000000000")


settings = Settings()

# La clave firma los tokens: si es débil o la de ejemplo, cualquiera podría fabricar un token válido
_WEAK_SECRETS = {"", "change-me", "cambia-esta-clave-por-una-larga-y-secreta"}
if settings.JWT_SECRET in _WEAK_SECRETS or len(settings.JWT_SECRET) < 32:
    raise RuntimeError(
        "JWT_SECRET no está configurada o es débil. Escribe en el .env una clave secreta de al menos 32 caracteres."
    )
