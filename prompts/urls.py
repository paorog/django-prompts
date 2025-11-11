from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status

from .views import create_prompt, similar_prompts, register

urlpatterns = [
    path('prompts', create_prompt, name='create_prompt'),
    path('prompts/similar', similar_prompts, name='similar_prompts'),
    path('auth/register', register, name='register'),
]
