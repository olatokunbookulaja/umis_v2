
from __future__ import annotations

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils.translation import gettext as _

from django.http import HttpResponseForbidden
from service_desk.forms import RequestForm, RequestCommentForm
from service_desk.models import Request, RequestComment


@login_required
def request_create(request):
    if request.method == "POST":
        form = RequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.user = request.user
            req.save()
            return redirect("service_desk:request_thanks")
    else:
        form = RequestForm()
    return render(request, "service_desk/request_form.html", {"form": form})


@login_required
def request_thanks(request):
    return render(request, "service_desk/request_thanks.html")


@login_required
def my_requests(request):
    items = Request.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "service_desk/request_list.html", {"items": items})


@login_required
def request_detail(request, pk: int):
    req = Request.objects.select_related("user", "assigned_to").filter(pk=pk).first()
    if not req:
        return redirect("service_desk:my_requests")
    # Permission: owner, assigned staff, or staff user
    if not (
        req.user_id == request.user.id or
        (req.assigned_to_id and req.assigned_to_id == request.user.id) or
        request.user.is_staff
    ):
        return HttpResponseForbidden()

    if request.method == "POST":
        form = RequestCommentForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.request = req
            c.user = request.user
            c.save()
            return redirect("service_desk:request_detail", pk=req.pk)
    else:
        form = RequestCommentForm()
    comments = req.comments.select_related("user").all()
    return render(request, "service_desk/request_detail.html", {"request_obj": req, "comments": comments, "form": form})
