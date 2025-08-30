from django.urls import path, include
from mailing import views

urlpatterns = [
    path('',views.index),
    path('test',views.test),
]
