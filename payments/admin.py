from __future__ import annotations

from django.contrib import admin
from django.http import HttpResponse
import csv

from .models import Invoice, Payment


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("reference", "user", "amount", "currency", "status", "issued_at")
    list_display_links = ("reference",)
    list_filter = ("status", "currency")
    search_fields = ("reference", "user__username", "user__email")
    readonly_fields = ("created_at", "updated_at")
    actions = ("action_email_receipts", "action_export_csv", "action_send_unpaid_reminders")
    fieldsets = (
        (None, {"fields": ("reference", ("user", "status"), ("amount", "currency"), ("issued_at", "due_at"))}),
        ("Meta", {"fields": ("meta",), "classes": ("collapse",)}),
        ("Timestamps", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )

    @admin.action(description="Email PDF receipts to selected PAID invoices")
    def action_email_receipts(self, request, queryset):
        from payments.services.notify import email_invoice_pdf
        count = 0
        for inv in queryset.filter(status=Invoice.Status.PAID):
            try:
                if email_invoice_pdf(inv):
                    count += 1
            except Exception:
                continue
        self.message_user(request, f"Sent {count} receipt(s)")

    @admin.action(description="Export selected invoices as CSV")
    def action_export_csv(self, request, queryset):
        resp = HttpResponse(content_type='text/csv')
        resp['Content-Disposition'] = 'attachment; filename="invoices.csv"'
        w = csv.writer(resp)
        w.writerow(["reference", "user_id", "amount", "currency", "status", "issued_at", "created_at"]) 
        for inv in queryset.iterator():
            w.writerow([inv.reference, inv.user_id, inv.amount, inv.currency, inv.status, inv.issued_at, inv.created_at])
        return resp

    @admin.action(description="Email unpaid reminders to selected invoices")
    def action_send_unpaid_reminders(self, request, queryset):
        from payments.services.reminders import email_unpaid_reminder
        count = 0
        for inv in queryset.exclude(status=Invoice.Status.PAID):
            try:
                if email_unpaid_reminder(inv):
                    count += 1
            except Exception:
                continue
        self.message_user(request, f"Sent {count} reminder(s)")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("invoice", "gateway", "status", "amount", "currency", "created_at")
    list_display_links = ("invoice",)
    list_filter = ("gateway", "status", "currency")
    search_fields = ("invoice__reference", "provider_ref")
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        (None, {"fields": ("invoice", ("gateway", "status"), ("amount", "currency"), "provider_ref")}),
        ("Meta", {"fields": ("meta",), "classes": ("collapse",)}),
        ("Timestamps", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )
