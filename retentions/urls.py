from django.urls import path, include
from retentions import views

urlpatterns = [
    path('', views.indexRetention, name = 'retentionsModule'),
    path('new', views.newRetention),
]



