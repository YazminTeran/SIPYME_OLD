from django.urls import path, include
from clients.apiviews import ApiViews

urlpatterns = [
    path('get', ApiViews.get),
    path('new/form_data', ApiViews.form_data),
    path('new', ApiViews.new),
    path('<client_id>/edit', ApiViews.edit),
    path('<client_id>/get', ApiViews.get_client)
]
