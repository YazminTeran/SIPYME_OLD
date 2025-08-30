from django.urls import path, include
from imports import views

urlpatterns = [
    path('', views.index),
    path('getformat', views.downloadFormats),
]
