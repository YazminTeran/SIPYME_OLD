"""sipymes URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
import sipymes.views as views

urlpatterns = [
    path('options/', views.api.options, name='options'),
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    path('', views.api.index, name='index'),
    path('user/',include('django.contrib.auth.urls')),
    path('user/sign_up', views.api.signUp, name='sign_up'),
    path('user/sign_in',views.api.signIn, name='sign_in'),
    path('user/sign_out',views.api.signOut, name='sign_out'),
    path('dashboard/',include('dashboard.urls')),
    path('user',views.api.newUser, name='new_user'),
    path('services/',include('services.urls')),
    path('clients/', include('clients.urls')),
    path('enterprises/', include('enterprises.urls')),
    path('users/',include('users.urls')),
    path('providers/', include('providers.urls')),
    path('billing/',include('billing.urls')),
    path('list_prices/',include('list_prices.urls')),
    path('taxes/',include('taxes.urls')),
    path('combined_taxes/',include('combined_taxes.urls')),
    path('retentions/',include('retentions.urls')),
    path('configs/',include('configs.urls')),
    path('accounts/',include('accounts.urls')),
    path('rols/',include('rols.urls')),
    path('parameters/',include('parameters.urls')),
    path('stock/',include('stock.urls')),
    path('adminutils/',include('adminutils.urls')),
    path('imports/',include('imports.urls')),
    path('payroll/', include('payroll.urls')),
    path('empleoyee/', include('empleoyee.urls')),
    path('reports/', include('reports.urls')),
    path('pos/', include('pos.urls')),
    path('mailing/', include('mailing.urls')),
    path('openurls/<urlTitle>', views.api.openUrls),
]
