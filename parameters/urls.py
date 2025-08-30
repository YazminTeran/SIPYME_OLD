from django.urls import path, include
from parameters import views

urlpatterns = [
    path('regimen',views.indexRegimen, name = 'regimen'),
    path('regimen/new',views.newRegimen),
    path('regimen/<regimen_id>/edit',views.editRegimen),
    path('regimen/<regimen_id>/delete',views.deleteRegimen),
    path('pay_formats',views.indexPayFormats, name = 'paymentFormats'),
    path('pay_formats/new',views.newPayFormat),
    path('units',views.indexUnits, name = 'units'),
    path('units/new',views.newUnit),
    path('units/<unit_id>/edit',views.editUnit),
    path('units/<unit_id>/delete',views.deleteUnit),
    path('sections',views.indexSections, name = 'sections'),
    path('sections/new',views.newSection),
    path('sections/<section_id>/edit',views.editSection),
    path('sections/<section_id>/delete',views.deleteSection),
    path('families',views.indexFamilies, name = 'families'),
    path('families/new',views.newFamily),
    path('families/<family_id>/edit',views.editFamily),
    path('families/<family_id>/delete',views.deleteFamily),
    path('warehouses',views.indexWarehouses, name = 'warehouses'),
    path('warehouses/new',views.newWarehouse),
    path('warehouses/<warehouse_id>/edit',views.editWarehouse),
    path('warehouses/<warehouse_id>/delete',views.deleteWarehouse),
]
