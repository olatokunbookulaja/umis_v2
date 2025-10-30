"""
Aggregate exports for views to keep imports stable across the project and IDE-friendly.

This allows patterns like:
    from core import views as core_views
    path("", core_views.HomeView.as_view(), ...)

You can also import directly from the concrete modules if you prefer:
    from core.views.core_views import HomeView
    from core.views.views_search import search
"""

# Public/site views
from .core_views import (  # noqa: F401
    HomeView,
    ProgrammeListView,
    ProgrammeDetailView,
    CourseListView,
    TuitionFeesView,
    NewsListView,
    EventListView,
    FAQView,
    ContactView,
    InstitutionDetailView,
)

# Geography
from .views_geography import (  # noqa: F401
    StateListView,
    StateDetailView,
    CountyListView,
    CountyDetailView,
    CityListView,
    CityDetailView,
    CampusListView,
    CampusDetailView,
)

# Org structure
from .views_org import (  # noqa: F401
    FacultyListView,
    FacultyDetailView,
    DepartmentListView,
    DepartmentDetailView,
    OfficeListView,
    OfficeDetailView,
    CommitteeListView,
    CommitteeDetailView,
)

# Search
from .views_search import (  # noqa: F401
    search,
    search_suggest,
    SearchIndexDetailView,
)

__all__ = [
    # core_views
    "HomeView",
    "ProgrammeListView",
    "ProgrammeDetailView",
    "CourseListView",
    "TuitionFeesView",
    "NewsListView",
    "EventListView",
    "FAQView",
    "ContactView",
    "InstitutionDetailView",
    # geography
    "StateListView",
    "StateDetailView",
    "CountyListView",
    "CountyDetailView",
    "CityListView",
    "CityDetailView",
    "CampusListView",
    "CampusDetailView",
    # org
    "FacultyListView",
    "FacultyDetailView",
    "DepartmentListView",
    "DepartmentDetailView",
    "OfficeListView",
    "OfficeDetailView",
    "CommitteeListView",
    "CommitteeDetailView",
    # search
    "search",
    "search_suggest",
    "SearchIndexDetailView",
]
