from django.urls import path, include
import authsipymes.views as views

urlpatterns = [
    path('sign_up', views.signUp),
    path('sign_in',views.signIn),
    path('sign_out',views.signOut),
    path('reset_pass',views.resetPasswordRequest),
    path('reset_pass/<token>',views.resetPassword),
]
