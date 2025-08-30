from django.urls import path, include
from dashboard import views

urlpatterns = [
    path('',views.index, name='dashboard'),
    path('search',views.search, name='search'),
]
