from django.contrib import admin
from .models import Prompt


@admin.register(Prompt)
class PromptAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at', 'prompt_text')
    search_fields = ('prompt_text', 'response_text', 'user__username')
    list_filter = ('created_at',)
