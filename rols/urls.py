from django.urls import path, include
from rols import views

urlpatterns = [
    path('', views.indexRols, name = 'rolsModule'),
    path('<rol_id>/edit', views.editRol),
    path('new', views.newRol),
    path('<rol_id>/delete', views.deleteRol),
    path('<rol_id>/permissions', views.permissionsByRol),
]
