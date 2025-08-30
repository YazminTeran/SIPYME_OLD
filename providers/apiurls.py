from django.urls import path, include
from providers.apiviews import ApiViews

urlpatterns = [
    path('get', ApiViews.get),
    path('new/form_data', ApiViews.form_data),
    path('new', ApiViews.new),
    path('<provider_id>/edit', ApiViews.edit),
    path('<provider_id>/get', ApiViews.get_provider),
]
