from django.urls import path
from .consumers import StreamConsumer

websocket_urlpatterns = [
    path('ws/stream/<str:channel>/', StreamConsumer.as_asgi()),
]
