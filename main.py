from contextlib import asynccontextmanager

from app.config.data_initializer import initialize_data
from app.config.openapi_config import create_app
from app.config.security_config import configure_cors
from app.controller import (
    announcement_controller, assignment_controller, attendance_controller, auth_controller, course_controller,
    course_subject_controller, enrollment_controller, grade_controller, piar_controller, profile_controller,
    report_card_controller, schedule_controller, special_need_controller, subject_controller, submission_controller,
    user_controller,
)
from app.exception.global_exception_handler import register_exception_handlers


@asynccontextmanager
async def lifespan(_):
    initialize_data()
    yield


app = create_app(lifespan)

configure_cors(app)
register_exception_handlers(app)

for controller in (
    auth_controller, profile_controller, schedule_controller, course_subject_controller, attendance_controller,
    grade_controller, report_card_controller, assignment_controller, submission_controller, piar_controller,
    announcement_controller, user_controller, course_controller, subject_controller, enrollment_controller,
    special_need_controller,
):
    app.include_router(controller.router)


@app.get("/")
def root():
    return {"message": "EduPIAR Móvil API - FastAPI"}
