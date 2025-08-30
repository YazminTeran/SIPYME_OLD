from django.urls import path, include
from list_prices import views

urlpatterns = [
    path('',views.indexListPrice, name = 'listPricesModule'),
    path('new',views.newListPrice),
    path('<lp_id>/delete',views.deleteListPrice),
    path('<lp_id>/edit',views.getListPrice),
    path('getlist',views.listPricesList),
]
