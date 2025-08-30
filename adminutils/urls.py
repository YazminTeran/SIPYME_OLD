from django.urls import path, include
from adminutils import views

urlpatterns = [
    path('timedata',views.getTimeData),
    path('update',views.firstImplementation),
    path('testing',views.testing),
]
