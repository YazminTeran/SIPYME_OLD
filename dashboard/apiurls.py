from django.urls import path, include
from dashboard import apiviews

urlpatterns = [
    path('search',apiviews.search),
]
