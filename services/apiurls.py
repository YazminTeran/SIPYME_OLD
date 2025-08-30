from django.urls import path
from services import apiviews

urlpatterns = [
    path('', apiviews.index),
    path('statistics', apiviews.statistics),
    path('new', apiviews.new)
]
