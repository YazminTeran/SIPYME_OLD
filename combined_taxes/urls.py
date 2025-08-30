from django.urls import path, include
from combined_taxes import views

urlpatterns = [
    path('new',views.newCombinedTax),
]
