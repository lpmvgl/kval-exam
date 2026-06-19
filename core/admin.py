from django.contrib import admin

from .models import Entry


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "ident", "count", "enabled", "when", "created"]
    list_filter = ["enabled", "when"]
    search_fields = ["title", "ident"]
    readonly_fields = ["created"]
