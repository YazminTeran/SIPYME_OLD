from django.urls import path, include
from stock import views

urlpatterns = [
    path('',views.index, name='stock'),
    path('export/csv',views.stockExportCSV),
    path('kardex',views.kardex),
    path('kardex/export/csv',views.kardexExportCSV),
    path('adjustment',views.adjustmentIndex, name = 'stockAdjustments'),
    path('adjustment/new',views.adjustmentNew),
    path('adjustment/<stockAdjId>/delete',views.adjustmentDelete),
    path('adjustment/<stockAdjId>/show',views.adjustmentShow),
    path('adjustment/<stockAdjId>/edit',views.adjustmentEdit),
]
