from django.urls import path, include
from enterprises import views

urlpatterns = [
    path('get_taxes',views.get_taxes),
    path('sections/<section_id>/families', views.get_family),
    path('retentions/retentions_by_type', views.get_retentions_by_type),
    path('taxes/<tax_id>', views.get_tax_by_id),
    path('edit', views.editEnterprise, name = 'enterprise'),
    path('get_sellers',views.getSellers),
    path('get_warehouses',views.getWarehouses),
    path('get_thirds',views.getThirds),
    path('get_payment_methods',views.getPaymentMethods),
]
