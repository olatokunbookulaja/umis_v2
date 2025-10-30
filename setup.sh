#!/bin/bash
set -e

PROJECT_NAME="umis"
APPS=("core" "people" "admissions" "academics" "enrollment" "lms" "exams" "results" "research" "accommodation" "governance" "communications" "service_desk" "analytics" "chatbot" "payments")

# Create base project
django-admin startproject $PROJECT_NAME
cd $PROJECT_NAME

# Top-level files
touch pyproject.toml README.md .env.example requirements.txt
mkdir -p compose
touch compose/docker-compose.dev.yml compose/docker-compose.prod.yml

# Settings split
mkdir -p $PROJECT_NAME/settings
mv $PROJECT_NAME/settings.py $PROJECT_NAME/settings/base.py
touch $PROJECT_NAME/settings/{__init__.py,dev.py,prod.py}

# Templates & static
mkdir -p $PROJECT_NAME/templates/{components,emails}
touch $PROJECT_NAME/templates/base.html
touch $PROJECT_NAME/templates/components/{_navbar.html,_footer.html,_cards.html,_toasts.html}
touch $PROJECT_NAME/templates/emails/{_base_email.html,payment_receipt.html,offer_decision.html}

mkdir -p $PROJECT_NAME/static/{css,js,img}
touch $PROJECT_NAME/static/css/site.css
touch $PROJECT_NAME/static/js/site.js

# Middleware package
mkdir -p $PROJECT_NAME/middleware
touch $PROJECT_NAME/middleware/__init__.py

# Generate apps
for app in "${APPS[@]}"; do
  python manage.py startapp $app
  
  # Ensure apps.py exists and has proper AppConfig
  cat > $app/apps.py <<EOF
from django.apps import AppConfig

class ${app^}Config(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "$app"
EOF
done


  # Minimal urls.py
  cat > $app/urls.py <<EOF
from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="${app}_index"),
]
EOF

# -------------------------
# Custom structures per app
# -------------------------

# -------------------------
# Wire all apps into main urls.py with a homepage redirect
# -------------------------

MAIN_URLS="$PROJECT_NAME/urls.py"

cat > $MAIN_URLS <<EOF
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path("", lambda request: redirect("core_index")),  # root redirects to core app
    path("admin/", admin.site.urls),
EOF

for app in "${APPS[@]}"; do
  echo "    path(\"$app/\", include(\"$app.urls\"))," >> $MAIN_URLS
done

echo "]" >> $MAIN_URLS


# Core
mkdir -p core/{models,admin,views,templates/core,services,utils,templatetags}
touch core/models/{__init__.py,institution.py,geography.py,org_structure.py}
touch core/admin/{__init__.py,institution_admin.py,geography_admin.py,org_structure_admin.py}
touch core/views/{__init__.py,public.py}
touch core/templates/core/{home.html,about.html}
touch core/services/__init__.py
touch core/utils/{idgen.py,pdf.py}
touch core/templatetags/{__init__.py,core_tags.py}
touch core/urls.py

# People
mkdir -p people/{models,admin,forms,views,templates/people/dashboards,services}
touch people/models/{__init__.py,person.py,profile_student.py,profile_staff.py,profile_prospective.py,profile_alumni.py}
touch people/admin/{__init__.py,student_admin.py,staff_admin.py,prospective_admin.py,alumni_admin.py}
touch people/forms/{__init__.py,profile_forms.py}
touch people/views/{__init__.py,dashboard.py}
touch people/templates/people/dashboards/{student.html,staff.html,prospective.html,alumni.html}
touch people/templates/people/profile_edit.html
touch people/services/promotion.py
touch people/urls.py

# Admissions
mkdir -p admissions/{models,admin,forms,views,templates/admissions/partials,services,utils,tests}
touch admissions/models/{__init__.py,cycle.py,application.py,documents.py,referees.py,education.py,offers.py}
touch admissions/admin/{__init__.py,cycle_admin.py,application_admin.py}
touch admissions/forms/{__init__.py,application_forms.py}
touch admissions/views/{__init__.py,apply.py,review.py,decisions.py,webhooks.py,receipts.py}
touch admissions/templates/admissions/{dashboard.html,apply_wizard.html,review.html,offer_detail.html}
touch admissions/templates/admissions/partials/{_education_formset.html,_referees_formset.html,_documents_formset.html}
touch admissions/services/{id_rules.py,payments.py}
touch admissions/utils/{states.py,submission.py,files.py}
touch admissions/tests/test_submission.py
touch admissions/urls.py

# Academics
mkdir -p academics/{models,admin,views,templates/academics}
touch academics/models/{__init__.py,program.py,curriculum.py,course.py,term.py,section.py}
touch academics/admin/{__init__.py,program_admin.py,course_admin.py}
touch academics/views/{__init__.py,catalog.py}
touch academics/templates/academics/{catalog.html,program_detail.html}
touch academics/urls.py

# Enrollment
mkdir -p enrollment/{models,admin,views,services,templates/enrollment}
touch enrollment/models/{__init__.py,enrollment.py,invoice.py,payment.py}
touch enrollment/admin/{__init__.py,enrollment_admin.py,finance_admin.py}
touch enrollment/views/{__init__.py,enroll.py,billing.py}
touch enrollment/services/fees.py
touch enrollment/templates/enrollment/{enroll.html,invoice_detail.html,receipt_pdf.html}
touch enrollment/urls.py

# LMS
mkdir -p lms/{models,views,templates/lms}
touch lms/models/{__init__.py,assignment.py,grade.py}
touch lms/views/{__init__.py,course_page.py}
touch lms/templates/lms/course_page.html
touch lms/urls.py

# Exams
mkdir -p exams/{models,views,templates/exams}
touch exams/models/{__init__.py,exam.py,proctor.py}
touch exams/views/{__init__.py,schedule.py}
touch exams/templates/exams/{schedule.html,seating_plan.html}
touch exams/urls.py

# Results
mkdir -p results/{models,views,services,templates/results}
touch results/models/{__init__.py,gradebook.py,transcript.py}
touch results/views/{__init__.py,publish.py}
touch results/services/transcript_pdf.py
touch results/templates/results/{student_results.html,transcript_download.html}
touch results/urls.py

# Research
mkdir -p research/{models,views,templates/research}
touch research/models/{__init__.py,grant.py,project.py,publication.py}
touch research/views/{__init__.py,dashboard.py}
touch research/templates/research/dashboard.html
touch research/urls.py

# Accommodation
mkdir -p accommodation/{models,views,templates/accommodation}
touch accommodation/models/{__init__.py,residence.py,room.py,allocation.py}
touch accommodation/views/{__init__.py,housing.py}
touch accommodation/templates/accommodation/{apply.html,manage.html}
touch accommodation/urls.py

# Governance
mkdir -p governance/{models,views,templates/governance}
touch governance/models/{__init__.py,committee.py,meeting.py,policy.py}
touch governance/views/{__init__.py,committees.py}
touch governance/templates/governance/{committees.html,meeting_detail.html}
touch governance/urls.py

# Communications
mkdir -p communications/{models,views,templates/communications,services}
touch communications/models/{__init__.py,post.py,event.py,notification.py}
touch communications/views/{__init__.py,news.py,events.py}
touch communications/templates/communications/{news_list.html,event_detail.html,calendar.html}
touch communications/services/notify.py
touch communications/urls.py

# Service Desk
mkdir -p service_desk/{models,views,templates/service_desk}
touch service_desk/models/{__init__.py,request.py,asset.py}
touch service_desk/views/{__init__.py,portal.py}
touch service_desk/templates/service_desk/portal.html
touch service_desk/urls.py

# Analytics
mkdir -p analytics/{models,views,templates/analytics}
touch analytics/models/{__init__.py,metric.py,survey.py}
touch analytics/views/{__init__.py,dashboards.py}
touch analytics/templates/analytics/retention.html
touch analytics/urls.py

# Chatbot
mkdir -p chatbot/{models,views,templates/chatbot,services}
touch chatbot/models/{__init__.py,bot.py}
touch chatbot/views/{__init__.py,chat.py}
touch chatbot/templates/chatbot/chat.html
touch chatbot/services/llm.py
touch chatbot/urls.py

# Payments
mkdir -p payments/{adapters,sandbox}
touch payments/__init__.py
touch payments/adapters/{base.py,flutterwave.py,paystack.py,interswitch.py,stripe.py}
touch payments/sandbox/{router.py,views.py}
touch payments/urls.py
touch payments/views.py

echo "✅ Full project scaffold for $PROJECT_NAME created successfully."
