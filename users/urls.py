from django.urls import path, include
from users import views

urlpatterns = [
    path('',views.index, name='users'),
    path('new_user_ajax', views.create),
    path('<user_id>/edit', views.editUser),
    path('new', views.newUser),
]
