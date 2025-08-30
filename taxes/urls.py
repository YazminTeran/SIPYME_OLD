from django.urls import path, include
from taxes import views

urlpatterns = [
    path('',views.indexTax, name = 'taxesModule'),
    path('new',views.newTax),
    path('<tax_id>/delete',views.deleteTax),
    path('gettaxes',views.taxesList),
]
