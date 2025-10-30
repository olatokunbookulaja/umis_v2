"""
Convenient re-exports for utility helpers so callers can do:
    from core.utils import sanitize_query, rate_limited
    from core.utils import update_index_for_instance, rebuild_index

You can still import from the concrete modules if preferred, e.g.:
    from core.utils.search_utils import sanitize_query
"""

# Search query helpers
from .search_utils import (  # noqa: F401
    sanitize_query,
    rate_limited,
    RATE_LIMIT_KEY,
    RATE_LIMIT_PER_MINUTE,
)

# Indexing helpers (optional at runtime; safe to import)
from .search_indexing import (  # noqa: F401
    update_index_for_instance,
    delete_index_for_instance,
    rebuild_index,
)

__all__ = [
    # search_utils
    "sanitize_query",
    "rate_limited",
    "RATE_LIMIT_KEY",
    "RATE_LIMIT_PER_MINUTE",
    # search_indexing
    "update_index_for_instance",
    "delete_index_for_instance",
    "rebuild_index",
]
