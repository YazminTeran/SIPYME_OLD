from unicodedata import name
from django.urls import path, include
from empleoyee import views

urlpatterns = [
    path('',views.indexEmpleoyee, name = 'empleoyee'),
    path('new',views.create),
    path('save',views.save),
]
