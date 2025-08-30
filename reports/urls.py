from django.urls import path, include
from reports import views

urlpatterns = [
    path('',views.index, name='reports'),
    path('report',views.getReport),
    path('report/export',views.exportReport),
    path('report/test',views.reportTemplateTest),
    #path('sales',views.salesReport),
    path('sales/accounts_receivable/index',views.salesAccountsReceivableIndex), # REPORTE DE CARTERA  - CUENTAS POR COBRAR
    path('sales/accounts_receivable',views.salesAccountsReceivable), # REPORTE DE CARTERA  - CUENTAS POR COBRAR
    path('purchases/accounts_payable/index',views.purchasesAccountsPayableIndex),
    path('purchases/accounts_payable',views.purchasesAccountsPayable),
    path('inventory',views.inventoryReport),
]
