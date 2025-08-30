from api.controllers import ApiCtrl
from authsipymes.controllers import AuthCtrl
from django.db.models import Sum
from django.http import JsonResponse
from data import models, serializers
from utils.controllers import UtilsCtrl
from sipymes.settings import SERVICE_STATUS
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q

def index(request):

    if request.method == 'GET':

        session_data = AuthCtrl.validate_jwt_token(request)

        if 'user_id' not in session_data:
            return JsonResponse(session_data, status=401, safe=True)

        enterprise_id = session_data['enterprise_id']
        services = models.Services.objects.filter(enterprise_id = enterprise_id).order_by('-id')
        count_decimals = UtilsCtrl.getCountDecimals(enterpriseId = enterprise_id)

        # >>>>>>>> FILTERS

        added_filters = ''
        filters = {
            'product_id': '',
            'product_ref': '',
            'product_barcode': '',
            'product_name': '',
            'product_status': '',
            'per_page': 10,
            'order_by': '',
        }

        if 'order_by' in request.GET:
            order_by = request.GET['order_by']
            services = models.Services.objects.filter(enterprise_id = enterprise_id).order_by(order_by)
            added_filters += '&order_by='+order_by
            filters['order_by'] = order_by

        if 'product_id' in request.GET:
            product_id = request.GET['product_id']
            services = services.filter(id__icontains = product_id)
            added_filters += '&product_id='+product_id
            filters['product_id'] = product_id

        if 'product_ref' in request.GET:
            product_ref = request.GET['product_ref']
            services = services.filter(reference__icontains = product_ref)
            added_filters += '&product_ref='+product_ref
            filters['product_ref'] = product_ref

        if 'product_barcode' in request.GET:
            product_barcode = request.GET['product_barcode']
            services = services.filter(barcode__icontains = product_barcode)
            added_filters += '&product_barcode='+product_barcode
            filters['product_barcode'] = product_barcode

        if 'product_name' in request.GET:
            product_name = request.GET['product_name']
            services = services.filter(name__icontains = product_name)
            added_filters += '&product_name='+product_name
            filters['product_name'] = product_name

        if 'product_status' in request.GET:
            product_status = request.GET['product_status']

            if product_status != 'default':
                services = services.filter(status = product_status)

            added_filters += '&product_status='+product_status
            filters['product_status'] = product_status

        # END FILTERS <<<<<<<<<

        # >>>>>>>>> PAGINATION 

        page = 1
        per_page = 10

        if 'page' in request.GET:
            page = int(request.GET['page'])

        if 'per_page' in request.GET:
            per_page = int(request.GET['per_page'])
            added_filters += '&per_page='+str(per_page)
            filters['per_page'] = per_page

        max_rank = page * per_page
        min_rank = max_rank - per_page

        count_rows = services.count()
        total_pages = int(count_rows / per_page)

        if total_pages< count_rows / per_page:
            total_pages += 1

        services = services[min_rank:max_rank]

        # END PAGINATION <<<<<<<<<<

        services_data = []

        for service in services:
            on_stock = models.Stocks.objects.filter(service_id = service.id).aggregate(count= Sum('count'))
            service_list_price = models.ListPriceValues.objects.filter(predetermined = 1, service_id = service.id).first()

            if service_list_price != None:
                data = {
                    'id': service.id,
                    'code': service.code,
                    'name': service.name,
                    'reference': service.reference,
                    'barcode': service.barcode,
                    'status': SERVICE_STATUS[service.status],
                    'onstock': on_stock['count'],
                    'cost_price': UtilsCtrl.moneyFormatter(service.cost_price,count_decimals) ,
                    'price_sold': UtilsCtrl.moneyFormatter(service_list_price.price_sold,count_decimals),
                    'direct_url':'/services/?page=1&product_barcode=' + service.barcode,
                    'url_show': '/services/' + str(service.id) + '/show',
                    'url_edit': '/services/' + str(service.id) + '/edit',
                    'url_delete': '/services/' + str(service.id) + '/delete',
                }

                stock_movements = models.stockMovements.objects.filter(stock__service_id = service.id).count()
                if service.status != 'disabled':
                    if stock_movements > 0:
                        data.update({'option': 'disable'})
                    else:
                        data.update({'option': 'delete'})
                else:
                    data.update({'option': 'activate'})

                services_data.append(data)

        return JsonResponse(
            {
                'services': services_data,
                'current_page': page, 
                'total_pages': total_pages, 
                'added_filters': added_filters, 
                'filters':filters
            },
            status = 200
        )

@csrf_exempt
def new(request):

    if request.method == 'POST':


        session_data = AuthCtrl.validate_jwt_token(request)

        if 'user_id' not in session_data:
            return JsonResponse(session_data, status=401, safe=True)

        post_data = request.POST if request.POST != {} else ApiCtrl.getJsonPostData(request)
        enterprise_id = session_data['enterprise_id']

        required_post_keys = {
            'service_code': 'Código de artículo / servicio (int)',
            'service_barcode': 'Código de barras para el artículo / servicio (int)',
            'service_is_service': 'Es servicio? (int) 1 es servicio / 0 no es servicio',
            'service_is_available': 'Esta disponible? (boolean)',
            'service_code_auto': 'Código automatico (int) i si / 0  no',
            'service_reference': 'Referencia para el artículo / servicio (str)',
            #'service_description': 'Descripción para el artículo / servicio (text)',
            'service_unit_id': 'Id de la unidad (int)',
            'service_section_id': 'Id de la sección (int)',
            'service_family_id': 'Id de la familia (int)',
            'service_cost_price': 'Precio costo (float)',
            'service_average_price': 'Promedio ponderado (float)',
            'service_name': 'Nombre del artículo / servicio (str)',
            'service_tax_id': 'Id impuesto (int)',
            'service_price_tax': 'Precio costo con impuesto (float)',
            'service_pred_accounts_group_id': 'Id grupo de cuentas predeterminadas (int)',
            'list_prices': [
                {
                    'id': 'Id lista precio de venta (int)', 
                    'margin': 'Margen lista precio de venta (float)', 
                    'predetermined': 'Predeterminada (int) 1 predeterminada / 0 no', 
                    'price_sold': 'Precio de venta (float)', 
                    'price_sold_tax': 'Precio de venta con impuesto (float)', 
                },
            ],
        }

        not_keys = ApiCtrl.postDataRequiredParams(post_data, required_post_keys)

        if not_keys != {}:
            return JsonResponse(
                {
                    'code': 'missing_params',
                    'message': 'Parametros requeridos',
                    'missing_params': not_keys,
                },
                status = 400
            )

        service_exists = models.Services.objects.filter(code = post_data['service_code'], enterprise_id = enterprise_id).first()

        if service_exists:
            return JsonResponse(
                { 
                    'code': 'duplicate_code',
                    'message': 'Ya existe un servicio con el consecutivo ingresado', 
                },
                status = 400
            )

        service_exists = models.Services.objects.filter(barcode = post_data['service_barcode'], enterprise_id = enterprise_id).first()

        if service_exists:
            return JsonResponse(
                { 
                    'code': 'duplicate_code',
                    'message': 'Ya existe un servicio con el código de barras ingresado', 
                },
                status = 400
            )

        status = 'disabled'

        if post_data['service_is_service'] == 1:
            status = 'available'
        else:
            if post_data['service_is_available']:
                status = 'nostock'
            else:
                status = 'disabled'

        service_data = {
            'code': post_data['service_code'],
            'code_auto': post_data['service_code_auto'],
            'barcode' : post_data['service_barcode'],
            'reference': post_data['service_reference'],
            'description' : post_data['service_description'],
            'unit_id' : post_data['service_unit_id'],
            'is_service' : post_data['service_is_service'], #is_service,
            'section_id' : post_data['service_section_id'],
            'family_id' : post_data['service_family_id'],
            'cost_price' : post_data['service_cost_price'],
            'tax_ico' : post_data['service_tax_ico'],
            'tax_ibua' : post_data['service_tax_ibua'],
            'tax_icui' : post_data['service_tax_icui'],
            'average_price' : post_data['service_average_price'],
            'name' : post_data['service_name'],
            'tax_id' : post_data['service_tax_id'],
            'price_tax' : post_data['service_price_tax'],
            'enterprise_id' : enterprise_id,
            'status' : status 
        }

        service_serializer = serializers.ServicesSerializer(data = service_data)

        consecutive = models.Configs.objects.filter(enterprise_id = enterprise_id, type_config = 2).first()

        if service_serializer.is_valid():
            service_serializer.save()

            pred_accounts_group = models.AccountsProductGroup.objects.get(id = post_data['service_pred_accounts_group_id'])
            service = models.Services.objects.get(id = service_serializer.data['id'])
            pred_accounts_group.service.add(service)

            consecutive.value = post_data['service_code'] + 1
            consecutive.updated_at = UtilsCtrl.getTimeData()
            consecutive.save()

            list_prices = post_data['list_prices']

            for price in list_prices:

                price_id = price['id']
                margin = price['margin']
                predetermined = price['predetermined']
                price_sold = price['price_sold']
                price_sold_tax = price['price_sold_tax'] 

                if predetermined == 1:
                    if service.is_service == 1:
                        service.cost_price = price_sold 
                        service.price_tax = price_sold_tax
                        service.save()

                list_price_data = {
                    'service': service.id,
                    'list_price': price_id,
                    'margin': margin,
                    'predetermined': predetermined,
                    'price_sold': price_sold,
                    'price_sold_tax': price_sold_tax
                }

                list_price_serializer = serializers.ListPriceValuesSerializer(data = list_price_data)

                if list_price_serializer.is_valid():
                    list_price_serializer.save()
                else:
                    print(list_price_serializer.errors)
            
            if service.is_service == 0:
                warehouse = models.WareHouses.objects.filter(enterprise_id = enterprise_id).first()
                stock = {
                    'service': service.id,
                    'count': 0,
                    'enterprise': enterprise_id,
                    'warehouse': warehouse.id,
                }

                stock_serializer = serializers.StocksSerializer(data = stock)

                if stock_serializer.is_valid():
                    stock_serializer.save()
                else :
                    print(stock_serializer.errors)

            return JsonResponse(
                {
                    'redirect_to': '/services',
                    'message': 'Servicio creado con exito'
                },
                status = 201
            )

        return JsonResponse(
            {
                'error': service_serializer.errors, 
                'data': post_data, 
            },
            status = 400
        )

def statistics(request):

    if request.method == 'GET':

        session_data = AuthCtrl.validate_jwt_token(request)

        if 'user_id' not in session_data:
            return JsonResponse(session_data, status=401, safe=True)
        
        user_id = session_data['user_id']
        enterprise_id = session_data['enterprise_id']

        data_report = []

        services = models.Services.objects.filter(
            Q(enterprise_id = enterprise_id) &
            ~Q(status = 'disabled')
        )

        # ********* Negative Stock ********
        
        negative_stock = 0
        for service in services:
            stock = models.Stocks.objects.filter(service_id = service.id).first()

            if stock and stock.count < 0:
                negative_stock += 1

        services_serializer = serializers.ServicesSerializer(services, many=True)

        data_report.append({
            'name': 'Stock Negativo',
            'value': negative_stock
        })

        # ******* END MODULE *******
        
        # ******* PRODUCTS COUNT ********
        
        products_count = len(services)

        data_report.append({
            'name': 'Cantidad de Productos',
            'value': products_count 
        })
        
        # ******* END MODULE *******
        
        return JsonResponse(data_report, safe=False, status = 200)
