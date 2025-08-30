from authsipymes.controllers import AuthCtrl
from users.controllers import UsersCtrl
from django.http import JsonResponse, HttpResponse
from django.db.models import Q
from data import models
from utils.controllers import UtilsCtrl

def getPermissions(user_id,permissionsList,moduleCode = ''):
    status = UsersCtrl.getPermissions(user_id,moduleCode,permissionsList)
    return status

def search(request):

    if request.method == 'GET':

        session_data = AuthCtrl.validate_jwt_token(request)

        if 'user_id' not in session_data:
            return JsonResponse( session_data, status = 401, safe=True)

        if 'text_search' in request.GET:
            search_text = request.GET['text_search']
        else:
            search_text = ''

        if 'grouped' in request.GET:
            grouped = True
        else:
            grouped = False

        enterprise_id = session_data['enterprise_id']
        user_id = session_data['user_id']
        data_resoult = []

        if getPermissions(user_id,{'on_access'}, 'servicesModule'):

            services = models.Services.objects.filter(
                Q(enterprise_id = enterprise_id) & 
                Q(code__icontains = search_text) | 
                Q(barcode__icontains = search_text) | 
                Q(name__icontains = search_text)
            ).order_by('-id')

            data_services = []

            for service in services:
                data = {
                    'code':service.code,
                    'type':'Producto/Servicio',
                    'desc':service.barcode + ' - ' + service.name,
                    'url_show':'#',
                    'url_edit':'#',
                    'direct_url':'/services/?page=1&product_barcode=' + service.barcode,
                    'created_at':service.created_at,
                }

                if getPermissions(user_id,{'on_show'}, 'servicesModule'):
                    data['url_show'] = '/services/' + str(service.id) + '/show'

                if getPermissions(user_id,{'on_edit'}, 'servicesModule'):
                    data['url_edit'] = '/services/' + str(service.id) + '/edit'

                if grouped:
                    data_services.append(data)
                else:
                    data_resoult.append(data)

            if grouped:
                data_resoult.append({
                    'type':'Productos/Servicios',
                    'items': data_services[0:3]
                })

        if getPermissions(user_id,{'on_access'}, 'billingModule'):

            bills = models.Bills.objects.filter(code__icontains = search_text, enterprise_id = enterprise_id)

            data_bills = []

            for bill in bills:
                billData = UtilsCtrl.getBillTypeCode(bill)
                billUrls = UtilsCtrl.getBillUrls(request, bill)
                data = {
                    'code':billData['billCode'],
                    'type':billData['billType'],
                    'desc':UtilsCtrl.getThirdName(bill.third_party) + ' - ' + "{0:%Y-%m-%d %H:%M}".format(bill.created_at),
                    'url_show':billUrls['billUrlShow'],
                    'url_edit':billUrls['billUrlEdit'],
                    'direct_url':billUrls['billDirectUrl'],
                    'created_at':bill.created_at,
                }

                if grouped:
                    data_bills.append(data)
                else:
                    data_resoult.append(data)

            if grouped:
                data_resoult.append({
                    'type':'Documentos',
                    'items': data_bills[0:3]
                })

        if getPermissions(user_id,{'on_access'}, 'clients'):

            clients = models.ThirdParties.objects.filter(
                Q(enterprise_id = enterprise_id) & 
                Q(type__icontains = 'Client') & 
                Q(number_doc__icontains = search_text) | 
                Q(first_name__icontains = search_text) | 
                Q(last_name__icontains = search_text) | 
                Q(business_name__icontains = search_text)
            ).order_by('-id')

            data_clients = []

            for client in clients:
                data = {
                    'code':client.number_doc,
                    'type':'Cliente',
                    'desc':client.number_doc + ' - ' + client.first_name + ' ' + client.last_name + ' - ' + client.business_name,
                    'url_show':'#',
                    'url_edit':'#',
                    'direct_url':'/clients/?page=1&email='+ client.email if client.email else '' ,
                    'created_at':client.created_at,
                }

                if getPermissions(user_id,{'on_edit'}, 'clients'):
                    data['url_edit']='/clients/' + str(client.id) + '/edit',

                if grouped:
                    data_clients.append(data)
                else:
                    data_resoult.append(data)

            if grouped:
                data_resoult.append({
                    'type':'Clientes',
                    'items': data_clients[0:3]
                })

        if getPermissions(user_id,{'on_access'}, 'providers'):

            providers = models.ThirdParties.objects.filter(
                Q(enterprise_id = enterprise_id) & 
                Q(type__icontains = 'Provider') & 
                Q(number_doc__icontains = search_text) | 
                Q(first_name__icontains = search_text) | 
                Q(last_name__icontains = search_text) | 
                Q(business_name__icontains = search_text)
            ).order_by('-id')

            data_providers = []

            for provider in providers:
                data = {
                    'code':provider.number_doc,
                    'type':'Proveedor',
                    'desc':provider.number_doc + ' - ' + provider.first_name + ' ' + provider.last_name + ' - ' + provider.business_name,
                    'url_show':'#',
                    'url_edit':'/providers/' + str(provider.id) + '/edit',
                    'direct_url':'/providers/?page=1&email=' + provider.email if provider.email else '',
                    'created_at':provider.created_at,
                }

                if getPermissions(user_id,{'on_edit'}, 'providers'):
                    data['url_edit']='/providers/' + str(provider.id) + '/edit'

                if grouped:
                    data_providers.append(data)
                else:
                    data_resoult.append(data)

            if grouped:
                data_resoult.append({
                    'type':'Proveedores',
                    'items': data_providers[0:3]
                })

        added_filters = ''
        filters = {
            'per_page': 10,
            'text_search':search_text,
        }
        # >>>>>>>>> PAGINATION 

        page = 1
        per_page = 10

        if 'page' in request.GET:
            page = int(request.GET['page'])

        if 'per_page' in request.GET:
            per_page = int(request.GET['per_page'])
            added_filters += '&per_page='+str(per_page)
            filters['per_page'] = per_page

        if 'text_search' in request.GET:
            text = str(request.GET['text_search'])
            added_filters += '&text_search='+str(text)
            filters['text_search'] = text 

        max_rank = page * per_page
        min_rank = max_rank - per_page

        count_rows = len(data_resoult)
        total_pages = int(count_rows / per_page)

        if total_pages < count_rows / per_page:
            total_pages += 1

        data_resoult = data_resoult[min_rank:max_rank]

        # END PAGINATION <<<<<<<<<<
        
        data_response = {
            'resoults': data_resoult, 
            'current_page': page, 
            'total_pages': total_pages, 
            'added_filters': added_filters, 
            'filters':filters
        }

        if 'new_token' in session_data:
            data_response.update({
                'new_token': session_data['new_token']
            })

        return JsonResponse(data_response, status=200, safe=True)
