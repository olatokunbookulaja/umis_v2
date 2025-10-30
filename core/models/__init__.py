"""
Aggregate re-exports for core models so you can do:
    from core.models import Institution, State, Department, ...

Direct imports from submodules still work:
    from core.models.institution import Institution
"""

# Institution and related
from .institution import Institution  # noqa: F401

# Geography
from .geography import (  # noqa: F401
    State,
    County,
    City,
    Campus,
)

# Org structure
from .org_structure import (  # noqa: F401
    Faculty,
    Department,
    Office,
    Committee,
)

__all__ = [
    "Institution",
    "State",
    "County",
    "City",
    "Campus",
    "Faculty",
    "Department",
    "Office",
    "Committee",
]
