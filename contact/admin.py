from django.contrib import admin

from contact.models import Inquiry


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "created_at", "emailed")
    search_fields = ("name", "email", "message")
    readonly_fields = ("created_at",)
