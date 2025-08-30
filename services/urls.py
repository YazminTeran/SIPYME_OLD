from django.urls import path, include
from services import views

urlpatterns = [
    path('',views.index, name='services'),
    path('export/csv',views.exportCSV),
    path('new',views.create),    
    path('get', views.getServices),
    path('new_unit_ajax',views.unit),
    path('new_section_ajax',views.section),
    path('new_family_ajax',views.family),
    path('save', views.save),
    path('bywarehouse', views.serviceByWarehouse),
    path('<service_id>/edit', views.getService),
    path('<service_id>/show', views.showService),
    path('<service_id>/update', views.update_service),
    path('<service_id>/delete', views.delete_service),
    path('<service_id>/activate', views.activateService),
    path('<service_id>', views.get_product),
    path('<serviceId>/get', views.getServiceData),
]
