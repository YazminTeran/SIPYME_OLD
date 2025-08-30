from django.urls import path, include
from payroll import views

urlpatterns = [
    path('',views.indexPayroll, name='payroll'),
]
