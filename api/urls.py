from django.urls import path, include

urlpatterns = [
    path('auth/',include('authsipymes.urls')),
    path('services/',include('services.apiurls')),
    path('dashboard/',include('dashboard.apiurls')),
    path('clients/',include('clients.apiurls')),
    path('providers/',include('providers.apiurls')),
]
