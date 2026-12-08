from app.config.database import Base, SessionLocal, engine
from app.config.security_config import hash_password
from app.config.settings import settings
from app.model import Role, User


def initialize_data() -> None:
    """Crea las tablas que falten y el usuario administrador inicial."""
    # La fuente de verdad del esquema es schema.sql (tipos, roles, módulos, permisos y tipos de discapacidad).
    # create_all solo crea tablas que falten; no modifica las existentes.
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        admin_role = db.query(Role).filter(Role.nombre == "ADMIN").first()
        if admin_role is None:
            raise RuntimeError("No existe el rol ADMIN. Ejecuta primero schema.sql (crea roles, módulos y permisos).")

        # Solo si NO hay ningún administrador: así no se crea un segundo admin si le cambian el correo
        existing_admin = db.query(User).filter(User.role_id == admin_role.id).first()
        if existing_admin is None and db.query(User).filter(User.email == settings.ADMIN_EMAIL).first() is None:
            admin = User(
                document=settings.ADMIN_DOCUMENT, email=settings.ADMIN_EMAIL, full_name=settings.ADMIN_NAME,
                phone=None, password=hash_password(settings.ADMIN_PASSWORD), must_change_password=True,
                role_id=admin_role.id,
            )
            db.add(admin)
            db.commit()
            print("=" * 42)
            print("Administrador creado correctamente")
            print(f"Correo: {settings.ADMIN_EMAIL}")
            print("Contraseña: la de ADMIN_PASSWORD en el .env")
            print("=" * 42)
    finally:
        db.close()
