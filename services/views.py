from django.shortcuts import render, redirect
from data import models, serializers
from django.http import HttpResponse, JsonResponse
import json
from billing.controllers import BillCtrl
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl
from sipymes.settings import SERVICE_STATUS
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Sum

def getPermissions(request,permissionsList):
    moduleCode = 'servicesModule'
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def index(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        services = models.Services.objects.filter(enterprise_id = request.session['enterpriseId']).order_by('-id')
        enterpriseId = request.session['enterpriseId']
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId=enterpriseId)
        #services = models.Services.objects.all().order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'product_ref': '',
            'product_barcode': '',
            'product_name': '',
            'product_status': '',
            'per_page': 10,
            'order_by': '',
        }

        if 'order_by' in request.GET:
            orderBy = request.GET['order_by']
            services = models.Services.objects.filter(enterprise_id = request.session['enterpriseId']).order_by(orderBy)
            addedFilters += '&order_by='+orderBy
            filters['order_by'] = orderBy

        if 'product_ref' in request.GET:
            productRef = request.GET['product_ref']
            services = services.filter(reference__icontains = productRef )
            addedFilters += '&product_ref='+productRef
            filters['product_ref'] = productRef

        if 'product_barcode' in request.GET:
            productBarcode = request.GET['product_barcode']
            services = services.filter(barcode__icontains = productBarcode)
            addedFilters += '&product_barcode='+productBarcode
            filters['product_barcode'] = productBarcode

        if 'product_name' in request.GET:
            productName = request.GET['product_name']
            services = services.filter(name__icontains = productName)
            addedFilters += '&product_name='+productName
            filters['product_name'] = productName

        if 'product_status' in request.GET:
            productStatus = request.GET['product_status']

            if productStatus != 'default':
                services = services.filter(status = productStatus)

            addedFilters += '&product_status='+productStatus
            filters['product_status'] = productStatus

        # END FILTERS <<<<<<<<<

        # >>>>>>>>> PAGINATION 

        page = 1
        perPage = 10

        if 'page' in request.GET:
            page = int(request.GET['page'])

        if 'per_page' in request.GET:
            perPage = int(request.GET['per_page'])
            addedFilters += '&per_page='+str(perPage)
            filters['per_page'] = perPage

        maxRank = page * perPage
        minRank = maxRank - perPage

        countRows = services.count()
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        services = services[minRank:maxRank]

        # END PAGINATION <<<<<<<<<<

        servicesData = []

        for service in services:
            onStock = models.Stocks.objects.filter(service_id = service.id).aggregate(count= Sum('count'))
            serviceListPrice = models.ListPriceValues.objects.filter(predetermined = 1, service_id = service.id).first()

            if serviceListPrice != None:
                data = {
                    'id': service.id,
                    'code': service.code,
                    'name': service.name,
                    'reference': service.reference,
                    'barcode': service.barcode,
                    'status': SERVICE_STATUS[service.status],
                    'onstock': onStock['count'],
                    'cost_price': UtilsCtrl.moneyFormatter(service.cost_price,countDecimals) ,
                    'price_sold': UtilsCtrl.moneyFormatter(serviceListPrice.price_sold,countDecimals),
                }

                stockMovements = models.stockMovements.objects.filter(stock__service_id = service.id).count()
                if service.status != 'disabled':
                    if stockMovements > 0:
                        data.update({'option': 'disable'})
                    else:
                        data.update({'option': 'delete'})
                else:
                    data.update({'option': 'activate'})

                servicesData.append(data)

        return render(request,'services/index.html', {'services_ctrl':'active', 'services': servicesData,'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters})

def exportCSV(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        services = models.Services.objects.filter(enterprise_id = request.session['enterpriseId']).order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'product_ref': '',
            'product_barcode': '',
            'product_name': '',
            'product_status': '',
            'per_page': 10,
        }

        if 'product_ref' in request.GET:
            productRef = request.GET['product_ref'] 
            services = services.filter(reference__icontains = productRef )
            addedFilters += '&product_ref='+productRef
            filters['product_ref'] = productRef
        
        if 'product_barcode' in request.GET:
            productBarcode = request.GET['product_barcode'] 
            services = services.filter(barcode__icontains = productBarcode)
            addedFilters += '&product_barcode='+productBarcode
            filters['product_barcode'] = productBarcode

        if 'product_name' in request.GET:
            productName = request.GET['product_name'] 
            services = services.filter(name__icontains = productName)
            addedFilters += '&product_name='+productName
            filters['product_name'] = productName

        if 'product_status' in request.GET:
            productStatus = request.GET['product_status'] 

            if productStatus != 'default':
                services = services.filter(status = productStatus)

            addedFilters += '&product_status='+productStatus
            filters['product_status'] = productStatus

        # END FILTERS <<<<<<<<<

        columns = ['Código','Artículo/Servicio','Referencia','Fecha creación','Fecha Modificado']
        rows =[]

        for service in services:
            rows.append([
                service.id,
                service.name,
                service.reference,
                "{0:%Y-%m-%d %H:%M}".format(service.created_at),
                "{0:%Y-%m-%d %H:%M}".format(service.updated_at)
            ])

        response = BillCtrl.exportExcel(title = 'services', columns = columns, rows = rows)

        return response

def create(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_create'}):
            return redirect('services')

        enterprise_id = request.session['enterpriseId']
        configs = models.Configs.objects.filter(enterprise_id = enterprise_id,type_config = 2).first()
        serializer = serializers.ConfigsSerializer(configs)
        code = serializer.data
        taxes = models.Taxes.objects.filter(enterprise_id = enterprise_id)
        taxesSerializer = serializers.TaxesSerializer(taxes, many=True)
        units = models.Units.objects.filter(enterprise_id = enterprise_id)
        unitsSerializer = serializers.UnitsSerializer(units, many=True)
        sections = models.Sections.objects.filter(enterprise_id = enterprise_id)
        sectionsSerializer = serializers.SectionsSerializer(sections, many=True)
        listPrices = models.ListPrices.objects.filter(enterprise_id = enterprise_id)
        print(listPrices)

        return render(request,'services/new.html',{'services_ctrl': 'active', 'code':code['value'], 'taxes': taxes, 'units': unitsSerializer.data,'sections': sectionsSerializer.data, 'listPrices': listPrices})

@csrf_exempt
def unit(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'POST':
        post_data = request.POST
        unit_data = {
            'name': post_data['unit[name]'],
            'description': post_data['unit[description]'],
            'enterprise_id': request.session['enterpriseId'],
            'created_at': UtilsCtrl.getTimeData(),
            'updated_at': UtilsCtrl.getTimeData()
        }
        unitSerializer = serializers.UnitsSerializer(data=unit_data)
        if unitSerializer.is_valid():
            unitSerializer.save()
            unitTemp = models.Units.objects.filter(enterprise_id = request.session['enterpriseId'])
            unitTempSerializer = serializers.UnitsSerializer(unitTemp, many=True)


            return JsonResponse({'state': 'created', 'units': unitTempSerializer.data, 'unit_created': unitSerializer.data})

        return JsonResponse({'status': 'Error','data':unitSerializer.errors})

@csrf_exempt
def section(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'POST':

        post_data = request.POST
        section_data = {
            'name': post_data['section[name]'],
            'description': post_data['section[description]'],
            'enterprise_id': request.session['enterpriseId'],
            'created_at': UtilsCtrl.getTimeData(),
            'updated_at': UtilsCtrl.getTimeData()
        }
        sectionSerializer = serializers.SectionsSerializer(data=section_data)
        if sectionSerializer.is_valid():
            sectionSerializer.save()
            sectionTemp = models.Sections.objects.filter(enterprise_id = request.session['enterpriseId'])
            sectionTempSerializer = serializers.SectionsSerializer(sectionTemp, many=True)


            return JsonResponse({'state': 'created', 'sections': sectionTempSerializer.data, 'section_created': sectionSerializer.data})

        return JsonResponse({'status': 'Error','data':sectionSerializer.errors})

@csrf_exempt
def family(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'POST':

        post_data = request.POST
        print(post_data)
        familyData = {
            'name': post_data['family[name]'],
            'description': post_data['family[description]'],
            'section': post_data['current_secciont'],
            'is_admin': 0,
            'enterprise_id': request.session['enterpriseId'],
            'created_at': UtilsCtrl.getTimeData(),
            'updated_at': UtilsCtrl.getTimeData()
        }
        familySerializer = serializers.FamiliesSerializer(data = familyData)
        if familySerializer.is_valid():
            familySerializer.save()

            families = models.Families.objects.filter(section_id = post_data['current_secciont'])
            familiesSerializer = serializers.FamiliesSerializer(families, many = True)

            return JsonResponse({'state': 'success', 'families': familiesSerializer.data, 'family_created': familySerializer.data})
        
        return JsonResponse({'data': familySerializer.errors, 'status': 'Error'})

def save(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('services')

        post_data = request.POST

        is_service = 0
        serial = 0
        color = 0
        size = 0

        enterpriseId = request.session['enterpriseId']

        serviceTemp = models.Services.objects.filter(code = post_data['service[code]'], enterprise_id = enterpriseId)

        serviceCode = int(post_data['service[code]']) 

        if post_data['service[code_auto]'] != '1':

            if serviceTemp.count() > 0 and post_data['service[code]'] != '':
                return JsonResponse({'message': 'Ya existe un servicio con el consecutivo ingresado', 'status': 'error'})
        
        else:
            if serviceTemp.count() > 0 and post_data['service[code]'] != '':
                serviceCode += 1

        serviceTemp = models.Services.objects.filter(barcode = post_data['service[barcode]'], enterprise_id = enterpriseId)

        if serviceTemp.count() > 0 and post_data['service[barcode]'] != '':
            return JsonResponse({'message': 'Ya existe un servicio con el código de barras ingresado', 'status': 'error'})

        status = 'disabled'

        if 'service[is_service]' in  post_data:
            status = 'available'
        else:
            if 'service[is_available]' in post_data:
                status = 'nostock'
            else:
                status = 'disabled'


        service_data = {
            'code': serviceCode,
            'code_auto': post_data['service[code_auto]'][0],
            'barcode' : post_data['service[barcode]'],
            'reference': post_data['service[reference]'],
            'description' : post_data['service[description]'],
            'unit_id' : post_data['service[unit_id]'],
            'is_service' : post_data['service[is_service]'] if 'service[is_service]' in post_data else 0, #is_service,
            'section_id' : post_data['service[section_id]'],
            'family_id' : post_data['service[family_id]'],
            'cost_price' : post_data['service[cost_price]'].replace(',',''),
            'tax_ico' : post_data['service[tax_ico]'].replace(',',''),
            'tax_ibua' : post_data['service[tax_ibua]'].replace(',',''),
            'tax_icui' : post_data['service[tax_icui]'].replace(',',''),
            'average_price' : post_data['service[average_price]'].replace(',',''),
            'name' : post_data['service[name]'],
            'tax_id' : post_data['service[tax_id]'],
            'price_tax' : post_data['service[price_tax]'].replace(',',''),
            'enterprise_id' : request.session['enterpriseId'],
            'status' : status, 
            'created_at' : UtilsCtrl.getTimeData(),
            'updated_at' : UtilsCtrl.getTimeData()
        }

        serviceSerializer = serializers.ServicesSerializer(data = service_data)

        configs = models.Configs.objects.filter(enterprise_id = request.session['enterpriseId'])
        consecutive = configs[1]

        if serviceSerializer.is_valid():
            serviceSerializer.save()

            accountProductGroup = models.AccountsProductGroup.objects.get(id = post_data['service[pred_accounts_group_id]'])
            service = models.Services.objects.get(id = serviceSerializer.data['id'])
            accountProductGroup.service.add(service)

            consecutive.value = serviceCode + 1
            consecutive.updated_at = UtilsCtrl.getTimeData()
            consecutive.save()

            serializer = serializers.ConfigsSerializer(consecutive)

            listPrices = models.ListPrices.objects.filter(enterprise_id = request.session['enterpriseId'])

            for price in listPrices:

                if 'list_prices['+str(price.id)+'][id]' in post_data:
                    margin = post_data['list_prices['+str(price.id)+'][margin]']
                    predetermined = 0
                    price_sold = post_data['list_prices['+str(price.id)+'][price]'].replace(',','') 
                    price_sold_tax = post_data['list_prices['+str(price.id)+'][price_tax]'].replace(',','') 

                    if 'list_prices['+str(price.id)+'][default]' in post_data:
                        predetermined = 1

                        if serviceSerializer.data['is_service'] == 1:
                            service.cost_price = price_sold 
                            service.price_tax = price_sold_tax
                            service.save()

                    listPriceData = {
                        'service': serviceSerializer.data['id'],
                        'list_price': price.id,
                        'margin': margin,
                        'predetermined': predetermined,
                        'price_sold': price_sold,
                        'price_sold_tax': price_sold_tax
                    }

                    list_price_serializer = serializers.ListPriceValuesSerializer(data = listPriceData)

                    if list_price_serializer.is_valid():
                        list_price_serializer.save()
                    else:
                        print(list_price_serializer.errors)
            
            if serviceSerializer.data['is_service'] == 0:
                warehouse = models.WareHouses.objects.filter(enterprise_id = enterpriseId).first()
                stock = {
                    'service': serviceSerializer.data['id'],
                    'count': 0,
                    'enterprise': request.session['enterpriseId'],
                    'warehouse': warehouse.id,
                    'created_at': UtilsCtrl.getTimeData(),
                    'updated_at': UtilsCtrl.getTimeData(),
                }

                stockSerializer = serializers.StocksSerializer(data = stock)

                if stockSerializer.is_valid():
                    stockSerializer.save()
                else :
                    print(stockSerializer.errors)

            return JsonResponse({'redirect_to': '/services','message': 'Servicio creado con exito', 'status': 'success'})

        return JsonResponse({'error': serviceSerializer.errors, 'data': post_data, 'status': 'error'})

def getService(request, service_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_edit'}):
            return redirect('services')



        service = models.Services.objects.get(id = service_id)
        serviceSerializer = serializers.ServicesSerializer(service)
        taxes = models.Taxes.objects.filter(enterprise_id = request.session['enterpriseId'])
        taxesSerializer = serializers.TaxesSerializer(taxes, many=True)
        units = models.Units.objects.filter(enterprise_id = request.session['enterpriseId'])
        unitsSerializer = serializers.UnitsSerializer(units, many=True)
        sections = models.Sections.objects.filter(enterprise_id = request.session['enterpriseId'])
        sectionsSerializer = serializers.SectionsSerializer(sections, many=True)
        listPricesValues = models.ListPriceValues.objects.filter(service_id = service_id)
        listPricesValuesSerializer = serializers.ListPriceValuesSerializer(listPricesValues, many = True)

        serviceBills = models.ServiceBills.objects.filter(service_id = service_id).count()
        listPrices = models.ListPrices.objects.filter(enterprise_id = request.session['enterpriseId'])

        if serviceBills > 0:
            averagePriceStatus = 'uneditable'
        else:
            averagePriceStatus = 'editable'

        predAccountGroupId = models.AccountsProductGroup.objects.filter(service__id = service.id).first()

        return render(request,'services/new.html',{'services_ctrl': 'active', 'code':serviceSerializer.data['code'], 'taxes': taxesSerializer.data, 'units': unitsSerializer.data,'sections': sectionsSerializer.data, 'service': serviceSerializer.data, 'listPriceValues': json.dumps(listPricesValuesSerializer.data),'listPrices': listPrices, 'service_json': json.dumps(serviceSerializer.data), 'average_price_status': averagePriceStatus, 'predAccountGroup':predAccountGroupId.id if predAccountGroupId else None})

def update_service(request, service_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'POST':

        if not getPermissions(request,{'on_edit'}):
            return redirect('services')

        post_data = request.POST

        print(request.POST)

        is_service = 0
        serial = 0
        color = 0
        size = 0

        #if post_data['service[is_service]'] == 'on' :
        #    is_service = 1

        enterpriseId = request.session['enterpriseId']
        service = models.Services.objects.get(id = service_id)

        serviceTemp = models.Services.objects.filter(barcode = post_data['service[barcode]'], enterprise_id = enterpriseId)

        if serviceTemp.count() > 0:

            if service.barcode != serviceTemp.first().barcode:

                return JsonResponse({'message': 'Ya existe un servicio con el código de barras ingresado', 'status': 'error'})
        
        if 'service[is_service]' in  post_data:
            status = 'available'
        else:
            onStock = models.Stocks.objects.filter(service_id = service.id).first()
            if 'service[is_available]' in post_data:
                if onStock.count <= 0:
                    status = 'nostock'
                else:
                    status = 'available'
            else:
                if onStock.count <= 0:
                    status = 'disabled'
                else:
                    return JsonResponse({'message': 'El artículo cuenta con unidades en stock actualmente', 'status': 'error'})
                

        service.code = post_data['service[code]']
        service.code_auto = post_data['service[code_auto]']
        service.barcode = post_data['service[barcode]']
        service.reference = post_data['service[reference]']
        service.description = post_data['service[description]']
        service.unit_id = post_data['service[unit_id]']
        service.is_service = post_data['service[is_service]'] if 'service[is_service]' in post_data else 0
        service.section_id = post_data['service[section_id]']
        service.family_id = post_data['service[family_id]']
        service.cost_price = post_data['service[cost_price]'].replace(',','')
        service.tax_ico = post_data['service[tax_ico]'].replace(',',''),
        service.tax_ibua = post_data['service[tax_ibua]'].replace(',',''),
        service.tax_icui = post_data['service[tax_icui]'].replace(',',''),
        service.average_price = post_data['service[average_price]'].replace(',','')
        service.name = post_data['service[name]']
        service.tax_id = post_data['service[tax_id]']
        service.price_tax = post_data['service[price_tax]'].replace(',','')
        service.status = status
        service.updated_at = UtilsCtrl.getTimeData()

        service.save()

        try: 
            models.AccountsProductGroup.objects.filter(service__id = service.id).first().service.remove(service)
        except Exception as e:
            pass

        accountProductGroup = models.AccountsProductGroup.objects.get(id = post_data['service[pred_accounts_group_id]'])
        accountProductGroup.service.add(service)

        listPrices = models.ListPrices.objects.filter(enterprise_id = request.session['enterpriseId'])

        for price in listPrices:

            if 'list_prices['+str(price.id)+'][id]' in post_data:

                listPriceValue = models.ListPriceValues.objects.filter(service_id = service_id, list_price_id = price.id).first()

                if listPriceValue != None:
            
                    listPriceValue.margin = post_data['list_prices['+str(price.id)+'][margin]']
                    listPriceValue.predetermined = 0
                    if 'list_prices['+str(price.id)+'][default]' in post_data:
                        listPriceValue.predetermined = 1
                    listPriceValue.price_sold = post_data['list_prices['+str(price.id)+'][price]'].replace(',','')
                    listPriceValue.price_sold_tax = post_data['list_prices['+str(price.id)+'][price_tax]'].replace(',','')
                    listPriceValue.created_at = UtilsCtrl.getTimeData()
                    listPriceValue.updated_at = UtilsCtrl.getTimeData()

                    listPriceValue.save()

                else:
                    temp = models.ListPriceValues()
                    temp.service_id = service.id 
                    temp.list_price_id = price.id
                    temp.margin = post_data['list_prices['+str(price.id)+'][margin]']
                    temp.predetermined = 0
                    if 'list_prices['+str(price.id)+'][default]' in post_data:
                        temp.predetermined = 1
                    temp.price_sold = post_data['list_prices['+str(price.id)+'][price]'].replace(',','')
                    temp.price_sold_tax = post_data['list_prices['+str(price.id)+'][price_tax]'].replace(',','')
                    temp.created_at = UtilsCtrl.getTimeData()
                    temp.updated_at = UtilsCtrl.getTimeData()

                    temp.save()
            
            else:

                listPriceValue = models.ListPriceValues.objects.filter(service_id = service_id, list_price_id = price.id).first()
                if listPriceValue != None:
                    listPriceValue.delete()
                

        return JsonResponse({'status': 'success', 'message': 'Servicio actualizado con exito', 'redirect_to': '/services'})

def delete_service(request, service_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_delete'}):
            return redirect('services')

        service = models.Services.objects.get(id = service_id)
        stockMovements = models.stockMovements.objects.filter(stock__service_id = service.id).count()
        now = UtilsCtrl.getTimeData()

        if stockMovements > 0:
            service.status = 'disabled'
            service.updated_at = now
            service.save()

            return redirect('services')
        
        models.ListPriceValues.objects.filter(service_id = service.id).delete()
        models.Stocks.objects.filter(service_id = service.id).delete()
        service.delete()
        return redirect('services')

def activateService(request, service_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_edit'}):
            return redirect('services')

        service = models.Services.objects.get(id = service_id)
        stock = models.Stocks.objects.filter(service_id = service.id).first()
        now = UtilsCtrl.getTimeData()
        if stock.count > 0:
            service.status = 'available'
            service.updated_at = now
            service.save()

            return redirect('services')

        service.status = 'nostock'
        service.updated_at = now
        service.save()

        return redirect('services')

def get_product(request,service_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_edit'}):
            return redirect('services')

        service = models.Services.objects.get(id = service_id)
        listPrices = models.ListPriceValues.objects.filter(service_id = service_id)
        listPricesSerializer = serializers.ListPriceValuesSerializer(listPrices, many=True)
        tax = models.Taxes.objects.get(id = service.tax_id)
        taxSerializer = serializers.TaxesSerializer(tax)
        onStock = models.Stocks.objects.filter(service_id = service.id).first()
        product ={
                "id": service.id,
                "name": service.name, 
                "barcode": service.barcode,
                "price_tax": service.price_tax,
                "cost_price": service.cost_price,
                "tax_percentage": tax.percentage,
                "on_stock": onStock.count if onStock else 0
            }

        for listPrice in listPricesSerializer.data:
            listPrice.update({'name': models.ListPrices.objects.get(id = listPrice['list_price']).name})

        product.update({'list_price_values': listPricesSerializer.data})
        product.update({'tax': taxSerializer.data})

        return JsonResponse(product,safe=False)

def showService(request, service_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_show'}):
            return redirect('services')

        return render(request,'services/show.html',{'services_ctrl': 'active', 'service_id': service_id})

def serviceByWarehouse(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']

        if 'warehouse_id' in request.GET:
            warehouseId = request.GET['warehouse_id']
            stocks = models.Stocks.objects.filter(warehouse_id = warehouseId)
            servicesData = []

            for stock in stocks:
                service = models.Services.objects.get(id = stock.service.id)
                serviceSerializer = serializers.ServicesSerializer(service)

                serviceTemp = serviceSerializer.data 
        
                pricesList = models.ListPriceValues.objects.filter(service_id = serviceTemp['id'])
                pricesListSerializer = serializers.ListPriceValuesSerializer(pricesList,many=True)

                serviceTemp.update({'list_price_json':json.dumps(pricesListSerializer.data)})

                onstock = stock.count
                serviceTemp.update({'onstock': onstock})

                taxValue = models.Taxes.objects.get(id = serviceTemp['tax_id']).percentage
                serviceTemp.update({'tax_value': str(taxValue)})

                serviceJson = json.dumps(serviceTemp)
                serviceTemp.update({'json': serviceJson})

                servicesData.append(serviceTemp)
        
        else:
            services = models.Services.objects.filter(enterprise_id = enterpriseId)
            servicesData = []

            for service in services:
                serviceSerializer = serializers.ServicesSerializer(service)

                serviceTemp = serviceSerializer.data 
                serviceTemp.update({'json':json.dumps(serviceTemp)})
        
                pricesList = models.ListPriceValues.objects.filter(service_id = serviceTemp['id'])
                pricesListSerializer = serializers.ListPriceValuesSerializer(pricesList,many=True)

                serviceTemp.update({'list_price_json':json.dumps(pricesListSerializer.data)})

                taxValue = models.Taxes.objects.get(id = serviceTemp['tax_id']).percentage
                serviceTemp.update({'tax_value': str(taxValue)})

                serviceJson = json.dumps(serviceTemp)
                serviceTemp.update({'json': serviceJson})

                servicesData.append(serviceTemp)
        
        return JsonResponse({'services': servicesData})

def getServiceData(request, serviceId):

    if request.method == 'GET':

        service = models.Services.objects.get(id = serviceId)
        enterpriseId = request.session['enterpriseId']
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)

        predAccountsGroup = models.AccountsProductGroup.objects.filter(service__id = service.id).first()

        serviceData = {
            'id':service.id,
            'name':service.name,
            'barcode':service.barcode,
            'reference':service.reference,
            'unit': models.Units.objects.get(id=service.unit_id).name,
            'section':models.Sections.objects.get(id=service.section_id).name,
            'family':models.Families.objects.get(id=service.family_id).name,
            'tax':models.Taxes.objects.get(id=service.tax_id).name,
            'is_service':'No' if service.is_service == 0 else 'Si',
            'status':SERVICE_STATUS[service.status],
            'cost_price': UtilsCtrl.moneyFormatter(service.cost_price, countDecimals) ,
            'cost_price_tax': UtilsCtrl.moneyFormatter(service.price_tax, countDecimals) ,
            'tax_ico': UtilsCtrl.moneyFormatter(service.tax_ico, countDecimals),
            'tax_ibua' : UtilsCtrl.moneyFormatter(service.tax_ibua, countDecimals),
            'tax_icui' : UtilsCtrl.moneyFormatter(service.tax_icui, countDecimals),
            'average_price': UtilsCtrl.moneyFormatter(service.average_price, countDecimals) if service.average_price != 0 else UtilsCtrl.moneyFormatter(service.cost_price, countDecimals) ,
            'pred_accounts_group': predAccountsGroup.id,
        }

        listPrices = models.ListPriceValues.objects.filter(service_id = service.id)

        listPricesData = []

        for listPrice in listPrices:
            listPricesData.append({
                'name_list':listPrice.list_price.name,
                'margin':listPrice.margin,
                'price':UtilsCtrl.moneyFormatter(listPrice.price_sold, countDecimals) ,
                'price_tax':UtilsCtrl.moneyFormatter(listPrice.price_sold_tax, countDecimals),
            })
        
        stocks = models.Stocks.objects.filter(service_id = service.id)

        stocksData = []

        for stock in stocks:
            stocksData.append({
                'warehouse': stock.warehouse.name,
                'stock': stock.count,
            })

        return JsonResponse({'service':serviceData, 'list_prices':listPricesData, 'stock_data':stocksData})

def getServices(request):
    
    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        services = models.Services.objects.filter(enterprise_id = enterpriseId)
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)

        servicesData = []

        for service in services:
            listpricesService = models.ListPriceValues.objects.filter(service_id = service.id)
            listPricesData = []

            for listPrice in listpricesService:

                listPricesData.append({
                    'id': listPrice.id,
                    'list_price_id': listPrice.list_price.id,
                    'name': listPrice.list_price.name,
                    'margin': listPrice.margin,
                    'predetermined': listPrice.predetermined,
                    'price_sold': UtilsCtrl.moneyFormatter(listPrice.price_sold, countDecimals),
                    'price_sold_tax': UtilsCtrl.moneyFormatter(listPrice.price_sold_tax, countDecimals),
                })
            
            stocks = models.Stocks.objects.filter(service_id = service.id)
            warehousesData = []

            for stock in stocks:
                warehousesData.append({
                    'id': stock.warehouse.id,
                    'name': stock.warehouse.name,
                    'count': stock.count,
                })

            servicesData.append({
                'id':service.id,
                'name':service.name,
                'barcode':service.barcode,
                'desc': service.description,
                'url_image':'',
                'list_prices': listPricesData,
                'warehouses':warehousesData 
            })

        
        return JsonResponse({'status':'success', 'data':servicesData})
