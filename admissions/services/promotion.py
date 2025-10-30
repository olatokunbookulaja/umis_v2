from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from django.db import transaction
from django.utils import timezone

from admissions.models import Application, ProgramChoice


@dataclass
class PromotionResult:
    created: bool
    matric_number: str


def _gen_matric(user_id: int, suffix: Optional[int] = None) -> str:
    base = f"STU-{timezone.now().strftime('%y%m')}-{user_id}"
    return f"{base}-{suffix}" if suffix else base


@transaction.atomic
def promote_to_student(app: Application) -> PromotionResult:
    from people.models.profile_student import StudentProfile  # local import to avoid cycles

    if hasattr(app.user, "student_profile"):
        sp = app.user.student_profile
        return PromotionResult(created=False, matric_number=sp.matric_number)

    program = None
    first_choice = (
        ProgramChoice.objects.filter(application=app, rank=1).select_related("program").first()
    )
    if first_choice:
        program = first_choice.program

    # Generate unique matric number (collision-safe)
    suffix = None
    matric = _gen_matric(app.user_id, suffix)
    while StudentProfile.objects.filter(matric_number=matric).exclude(user=app.user).exists():
        suffix = (suffix or 0) + 1
        matric = _gen_matric(app.user_id, suffix)

    # Derive department/faculty from program if available
    dept = getattr(program, "department", None)
    fac = getattr(dept, "faculty", None) if dept is not None else None

    sp = StudentProfile.objects.create(
        user=app.user,
        matric_number=matric,
        title=getattr(app.user, "person", None) and getattr(app.user.person, "title", "") or "",
        first_name=app.user.first_name,
        last_name=app.user.last_name,
        email=app.user.email,
        program=program,
        department=dept if dept is not None else None,
        faculty=fac if fac is not None else None,
    )
    return PromotionResult(created=True, matric_number=sp.matric_number)
