from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
path("admin/", admin.site.urls),
path("", include(("core.urls", "core"), namespace="core")),
path("people/", include(("people.urls", "people"), namespace="people")),
path("admissions/", include(("admissions.urls", "admissions"), namespace="admissions")),
path("academics/", include(("academics.urls", "academics"), namespace="academics")),
path("enroll/", include(("enrollment.urls", "enrollment"), namespace="enrollment")),
path("lms/", include(("lms.urls", "lms"), namespace="lms")),
path("exams/", include(("exams.urls", "exams"), namespace="exams")),
path("results/", include(("results.urls", "results"), namespace="results")),
path("research/", include(("research.urls", "research"), namespace="research")),
path("housing/", include(("accommodation.urls", "accommodation"), namespace="accommodation")),
path("governance/", include(("governance.urls", "governance"), namespace="governance")),
path("comms/", include(("communications.urls", "communications"), namespace="communications")),
path("help/", include(("service_desk.urls", "service_desk"), namespace="service_desk")),
path("analytics/", include(("analytics.urls", "analytics"), namespace="analytics")),
path("chat/", include(("chatbot.urls", "chatbot"), namespace="chatbot")),
path("payments/", include(("payments.urls", "payments"), namespace="payments")),
]


if settings.DEBUG:
	urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)