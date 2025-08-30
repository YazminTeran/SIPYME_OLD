from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.db.models import Q
from data import models, serializers
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl

# Create your views here.

def getPermissions(request,permissionsList,moduleCode = ''):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def index(request):

    if request.method == 'GET':
        return render(request,'dashboard/index.html',{'dashboard_ctrl': 'active'})

def search(request):

    if request.method == 'GET':

        if 'text_search' in request.GET:
            searchText = request.GET['text_search']
        else:
            searchText = ''

        enterpriseId = request.session['enterpriseId']
        dataResoult = []

        if getPermissions(request,{'on_access'}, 'servicesModule'):

            services = models.Services.objects.filter(Q(enterprise_id = enterpriseId) & Q(code__icontains = searchText) | Q(barcode__icontains = searchText) | Q(name__icontains = searchText))

            for service in services:
                data = {
                    'code':service.code,
                    'type':'Articulo/Servicio',
                    'desc':service.barcode + ' - ' + service.name,
                    'url_show':'#',
                    'url_edit':'#',
                    'direct_url':'/services/?page=1&product_barcode=' + service.barcode,
                    'created_at':service.created_at,
                }

                if getPermissions(request,{'on_show'}, 'servicesModule'):
                    data['url_show'] = '/services/' + str(service.id) + '/show'

                if getPermissions(request,{'on_edit'}, 'servicesModule'):
                    data['url_edit'] = '/services/' + str(service.id) + '/edit'

                dataResoult.append(data)

        if getPermissions(request,{'on_access'}, 'billingModule'):

            bills = models.Bills.objects.filter(code__icontains = searchText, enterprise_id = enterpriseId)

            for bill in bills:
                billData = UtilsCtrl.getBillTypeCode(bill)
                billUrls = UtilsCtrl.getBillUrls(request, bill)
                data = {
                    'code':bill.code,
                    'type':billData['billType'],
                    'desc':billData['billCode'] + ' - ' + "{0:%Y-%m-%d %H:%M}".format(bill.created_at),
                    'url_show':billUrls['billUrlShow'],
                    'url_edit':billUrls['billUrlEdit'],
                    'direct_url':billUrls['billDirectUrl'],
                    'created_at':bill.created_at,
                }

                dataResoult.append(data)

        if getPermissions(request,{'on_access'}, 'clients'):

            clients = models.ThirdParties.objects.filter(Q(enterprise_id = enterpriseId) & Q(type__icontains = 'Client') & Q(number_doc__icontains = searchText) | Q(first_name__icontains = searchText) | Q(last_name__icontains = searchText) | Q(business_name__icontains = searchText))

            for client in clients:
                data = {
                    'code':client.number_doc,
                    'type':'Cliente',
                    'desc':client.number_doc + ' - ' + client.first_name + ' ' + client.last_name + ' - ' + client.business_name,
                    'url_show':'#',
                    'url_edit':'#',
                    'direct_url':'/clients/?page=1&email='+ client.email,
                    'created_at':client.created_at,
                }

                if getPermissions(request,{'on_edit'}, 'clients'):
                    data['url_edit']='/clients/' + str(client.id) + '/edit',

                dataResoult.append(data)

        if getPermissions(request,{'on_access'}, 'providers'):

            providers = models.ThirdParties.objects.filter(Q(enterprise_id = enterpriseId) & Q(type__icontains = 'Provider') & Q(number_doc__icontains = searchText) | Q(first_name__icontains = searchText) | Q(last_name__icontains = searchText) | Q(business_name__icontains = searchText))

            for provider in providers:
                data = {
                    'code':provider.number_doc,
                    'type':'Proveedor',
                    'desc':provider.number_doc + ' - ' + provider.first_name + ' ' + provider.last_name + ' - ' + provider.business_name,
                    'url_show':'#',
                    'url_edit':'/providers/' + str(provider.id) + '/edit',
                    'direct_url':'/providers/?page=1&email=' + provider.email,
                    'created_at':provider.created_at,
                }

                if getPermissions(request,{'on_edit'}, 'providers'):
                    data['url_edit']='/providers/' + str(provider.id) + '/edit'

                dataResoult.append(data)

        addedFilters = ''
        filters = {
            'per_page': 10,
            'text_search':searchText,
        }
        # >>>>>>>>> PAGINATION 

        page = 1
        perPage = 10

        if 'page' in request.GET:
            page = int(request.GET['page'])

        if 'per_page' in request.GET:
            perPage = int(request.GET['per_page'])
            addedFilters += '&per_page='+str(perPage)
            filters['per_page'] = perPage

        if 'text_search' in request.GET:
            text = int(request.GET['text_search'])
            addedFilters += '&text_search='+str(text)
            filters['text_search'] = text 

        maxRank = page * perPage
        minRank = maxRank - perPage

        countRows = len(dataResoult)
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        dataResoult = dataResoult[minRank:maxRank]

        # END PAGINATION <<<<<<<<<<

        return render(request,'dashboard/index.html',{'dashboard_ctrl': 'active', 'data_search': 'active', 'resoults': dataResoult, 'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters})

    if request.method == 'POST':
        postData = request.POST
        searchText = postData['data']
        enterpriseId = request.session['enterpriseId']
        dataResoult = []

        if getPermissions(request,{'on_access'}, 'servicesModule'):

            services = models.Services.objects.filter(Q(enterprise_id = enterpriseId) & Q(code__icontains = searchText) | Q(barcode__icontains = searchText) | Q(name__icontains = searchText))

            for service in services:
                data = {
                    'code':service.code,
                    'type':'Articulo/Servicio',
                    'desc':service.barcode + ' - ' + service.name,
                    'url_show':'#',
                    'url_edit':'#',
                    'direct_url':'/services/?page=1&product_barcode=' + service.barcode,
                    'created_at':service.created_at,
                }

                if getPermissions(request,{'on_show'}, 'servicesModule'):
                    data['url_show'] = '/services/' + str(service.id) + '/show'

                if getPermissions(request,{'on_edit'}, 'servicesModule'):
                    data['url_edit'] = '/services/' + str(service.id) + '/edit'

                dataResoult.append(data)

        if getPermissions(request,{'on_access'}, 'billingModule'):

            bills = models.Bills.objects.filter(code__icontains = searchText, enterprise_id = enterpriseId)

            for bill in bills:
                billData = UtilsCtrl.getBillTypeCode(bill)
                billUrls = UtilsCtrl.getBillUrls(request, bill)
                data = {
                    'code':bill.code,
                    'type':billData['billType'],
                    'desc':billData['billCode'] + ' - ' + "{0:%Y-%m-%d %H:%M}".format(bill.created_at),
                    'url_show':billUrls['billUrlShow'],
                    'url_edit':billUrls['billUrlEdit'],
                    'direct_url':billUrls['billDirectUrl'],
                    'created_at':bill.created_at,
                }

                dataResoult.append(data)

        if getPermissions(request,{'on_access'}, 'clients'):

            clients = models.ThirdParties.objects.filter(Q(enterprise_id = enterpriseId) & Q(type__icontains = 'Client') &Q(number_doc__icontains = searchText) | Q(first_name__icontains = searchText) | Q(last_name__icontains = searchText) | Q(business_name__icontains = searchText))

            for client in clients:
                data = {
                    'code':client.number_doc,
                    'type':'Cliente',
                    'desc':client.number_doc + ' - ' + client.first_name + ' ' + client.last_name + ' - ' + client.business_name,
                    'url_show':'#',
                    'url_edit':'#',
                    'direct_url':'/clients/?page=1&email='+ client.email,
                    'created_at':client.created_at,
                }

                if getPermissions(request,{'on_edit'}, 'clients'):
                    data['url_edit']='/clients/' + str(client.id) + '/edit',

                dataResoult.append(data)

        if getPermissions(request,{'on_access'}, 'providers'):

            providers = models.ThirdParties.objects.filter(Q(enterprise_id = enterpriseId) & Q(type__icontains = 'Provider') & Q(number_doc__icontains = searchText) | Q(first_name__icontains = searchText) | Q(last_name__icontains = searchText) | Q(business_name__icontains = searchText))

            for provider in providers:
                data = {
                    'code':provider.number_doc,
                    'type':'Proveedor',
                    'desc':provider.number_doc + ' - ' + provider.first_name + ' ' + provider.last_name + ' - ' + provider.business_name,
                    'url_show':'#',
                    'url_edit':'/providers/' + str(provider.id) + '/edit',
                    'direct_url':'/providers/?page=1&email=' + provider.email,
                    'created_at':provider.created_at,
                }

                if getPermissions(request,{'on_edit'}, 'providers'):
                    data['url_edit']='/providers/' + str(provider.id) + '/edit'

                dataResoult.append(data)

        addedFilters = ''
        filters = {
            'per_page': 10,
            'text_search':searchText,
        }
        # >>>>>>>>> PAGINATION 

        page = 1
        perPage = 10

        if 'page' in request.GET:
            page = int(request.GET['page'])

        if 'per_page' in request.GET:
            perPage = int(request.GET['per_page'])
            addedFilters += '&per_page='+str(perPage)
            filters['per_page'] = perPage

        text = searchText
        addedFilters += '&text_search='+str(text)
        filters['text_search'] = text 

        maxRank = page * perPage
        minRank = maxRank - perPage

        countRows = len(dataResoult)
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        dataResoult = dataResoult[minRank:maxRank]

        # END PAGINATION <<<<<<<<<<

        return render(request,'dashboard/index.html',{'dashboard_ctrl': 'active', 'data_search': 'active', 'resoults': dataResoult, 'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters})
