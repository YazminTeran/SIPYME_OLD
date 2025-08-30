from billing.controllers import BillCtrl
import stock
from django.shortcuts import render, redirect
from data import models, serializers
from django.http import HttpResponse, JsonResponse
from rest_framework.parsers import JSONParser
from datetime import datetime
from utils.controllers import UtilsCtrl
import json
import django_excel as excel
from stock.controllers import StockCtrl
from django.db.models import Sum
from users.controllers import UsersCtrl

def getPermissions(request,permissionsList,moduleCode = 'stocksModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

# Create your views here.
def index(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'}, 'stocks'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        stocks = models.Stocks.objects.filter(enterprise_id = enterpriseId).order_by('-id')
        warehouses = models.WareHouses.objects.filter(enterprise_id =enterpriseId)
        warehousesSerializer = serializers.WarehousesSerializer(warehouses, many = True)

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'product_ref': '',
            'product_barcode': '',
            'product_name': '',
            'warehouse_id': '',
            'per_page': 10,
        }

        if 'product_ref' in request.GET:
            productRef = request.GET['product_ref'] 
            stocks = stocks.filter(service__reference__icontains = productRef )
            addedFilters += '&product_ref='+productRef
            filters['product_ref'] = productRef

        if 'product_barcode' in request.GET:
            productBarcode = request.GET['product_barcode'] 
            stocks = stocks.filter(service__barcode__icontains = productBarcode)
            addedFilters += '&product_barcode='+productBarcode
            filters['product_barcode'] = productBarcode

        if 'product_name' in request.GET:
            productName = request.GET['product_name'] 
            stocks = stocks.filter(service__name__icontains = productName)
            addedFilters += '&product_name='+productName
            filters['product_name'] = productName

        if 'warehouse_id' in request.GET:
            warehouseId = request.GET['warehouse_id'] 
            stocks = stocks.filter(warehouse_id = warehouseId)
            addedFilters += '&warehouse_id= warehouseId'
            filters['warehouseId'] = warehouseId 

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

        countRows = stocks.count()
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        stocks = stocks[minRank:maxRank]
        
        # END PAGINATION <<<<<<<<<<

        return render(request,'stock/index.html', {'stock_ctrl':'active','stock_stock_ctrl':'active', 'stocks': stocks,'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters, 'warehouses': warehousesSerializer.data})

def stockExportCSV(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'}, 'stocks'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        stocks = models.Stocks.objects.filter(enterprise_id = enterpriseId).order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'product_ref': '',
            'product_barcode': '',
            'product_name': '',
            'per_page': 10,
        }

        if 'product_ref' in request.GET:
            productRef = request.GET['product_ref'] 
            stocks = stocks.filter(service__reference__icontains = productRef )
            addedFilters += '&product_ref='+productRef
            filters['product_ref'] = productRef

        if 'product_barcode' in request.GET:
            productBarcode = request.GET['product_barcode'] 
            stocks = stocks.filter(service__barcode__icontains = productBarcode )
            addedFilters += '&product_barcode='+productBarcode
            filters['product_barcode'] = productBarcode

        if 'product_name' in request.GET:
            productName = request.GET['product_name'] 
            stocks = stocks.filter(service__name__icontains = productName)
            addedFilters += '&product_name='+productName
            filters['product_name'] = productName

        # END FILTERS <<<<<<<<<

        columns = ['Código','Artículo/Servicio','Referencia','Código de Barras','En Stock','Fecha creación','Fecha Modificado']
        rows = []

        for stock in stocks:
            
            rows.append([
                stock.service.code,
                stock.service.name,
                stock.service.reference,
                stock.service.barcode,
                stock.count,
                "{0:%Y-%m-%d %H:%M}".format(stock.created_at),
                "{0:%Y-%m-%d %H:%M}".format(stock.updated_at)
            ])

        response = BillCtrl.exportExcel(title = 'stock', columns = columns, rows = rows)
    
        return response
        

def kardex(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'}, 'kardex'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        stockMovements = models.ServiceStockMovements.objects.filter(service__enterprise_id = enterpriseId).order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'start_date': '',
            'end_date': '',
            'product_id': 0,
            'product_ref': '',
            'product_barcode': '',
            'product_name': '',
            'per_page': 10,
        }

        if 'start_date' in request.GET:
            start_date = request.GET['start_date'] 
            stockMovements = stockMovements.filter(created_at__gte = start_date)
            addedFilters += '&start_date='+start_date
            filters['start_date'] = start_date

        if 'end_date' in request.GET:
            end_date = request.GET['end_date'] 
            stockMovements = stockMovements.filter(created_at__lte = end_date)
            addedFilters += '&end_date='+end_date
            filters['end_date'] = end_date

        if 'product_id' in request.GET:
            productId = request.GET['product_id'] 
            stockMovements = stockMovements.filter(stock__service__id = productId)
            addedFilters += '&product_id='+productId
            filters['product_id'] = int(productId)
        
        if 'product_ref' in request.GET:
            productRef = request.GET['product_ref'] 
            stockMovements = stockMovements.filter(stock__service__reference__icontains  = productRef )
            addedFilters += '&product_ref='+productRef
            filters['product_ref'] = productRef

        if 'product_barcode' in request.GET:
            productBarcode = request.GET['product_barcode'] 
            stockMovements = stockMovements.filter(stock__service__barcode__icontains = productBarcode)
            addedFilters += '&product_barcode='+productBarcode
            filters['product_barcode'] = productBarcode

        if 'product_name' in request.GET:
            productName = request.GET['product_name'] 
            stockMovements = stockMovements.filter(stock__service__name__icontains = productName)
            addedFilters += '&product_name='+productName
            filters['product_name'] = productName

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

        countRows = stockMovements.count()
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        stockMovements = stockMovements[minRank:maxRank]
        
        # END PAGINATION <<<<<<<<<<

        stockMovementsData = []
        
        for movement in stockMovements:
            details = ''
            showBill = ''

            billData = UtilsCtrl.getBillTypeCode(movement.bill)

            details = billData['billType'] + ' ' + billData['billCode']
            showBill = billData['billUrl'] 

            service = movement.service
            serviceBill = models.ServiceBills.objects.filter(bill_id = movement.bill.id, service_id = service.id).first()

            if serviceBill == None :
                serviceBill = models.ServiceBills.objects.filter(bill_id = movement.bill.bill_id, service_id = service.id).first()

            if serviceBill != None:

                countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)

                movementData = {
                   'date': "{0:%Y-%m-%d %H:%M}".format(movement.created_at),
                   'details': details,
                   'product_id': service.reference,
                   'product_name': service.name,
                   'product_barcode': service.barcode,
                   'product_cost': UtilsCtrl.moneyFormatter(serviceBill.cost_price, countDecimals),
                   'enter_count': movement.enter if movement.enter > 0 else '-',
                   'enter_cost': '$ ' + str(UtilsCtrl.moneyFormatter(serviceBill.cost_price, countDecimals)) if movement.enter > 0 else '-',
                   'enter_total': '$ ' + str(UtilsCtrl.moneyFormatter(movement.enter * serviceBill.cost_price,countDecimals)) if movement.enter > 0 else '-',
                   'comes_out_count': movement.comes_out if movement.comes_out > 0 else '-',
                   'comes_out_cost': '$ ' + str(UtilsCtrl.moneyFormatter(serviceBill.average_price, countDecimals)) if movement.comes_out > 0 else '-',
                   'comes_out_total': '$ ' + str(UtilsCtrl.moneyFormatter(movement.comes_out * serviceBill.average_price, countDecimals)) if movement.comes_out > 0 else '-', 
                   'balance_count': movement.balance,
                   'balance_total': '$ ' + str(UtilsCtrl.moneyFormatter(movement.balance * serviceBill.average_price,countDecimals)),
                   'average_price': '$ ' + str(UtilsCtrl.moneyFormatter(serviceBill.average_price, countDecimals)),
                   'show_bill': showBill,
                }

                stockMovementsData.append(movementData)

        services = models.Services.objects.filter(enterprise_id = enterpriseId)

        return render(request,'stock/kardex.html', {'stock_kardex_ctrl':'active','stock_ctrl':'active','stockMovements':stockMovementsData,'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters,'services':services, 'filters':filters})

def kardexExportCSV(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'}, 'kardex'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        stockMovements = models.stockMovements.objects.filter(stock__enterprise_id = enterpriseId).order_by('-id')

        # >>>>>>>> FILTERS

        if 'start_date' in request.GET:
            start_date = request.GET['start_date'] 
            stockMovements = stockMovements.filter(created_at__gte = start_date)

        if 'end_date' in request.GET:
            end_date = request.GET['end_date'] 
            stockMovements = stockMovements.filter(created_at__lte = end_date)

        if 'product_id' in request.GET:
            productId = request.GET['product_id'] 
            stockMovements = stockMovements.filter(stock__service__id = productId)
        
        if 'product_ref' in request.GET:
            productRef = request.GET['product_ref'] 
            stockMovements = stockMovements.filter(stock__service__reference__icontains  = productRef )

        if 'product_barcode' in request.GET:
            productBarcode = request.GET['product_barcode'] 
            stockMovements = stockMovements.filter(stock__service__barcode__icontains  = productBarcode )

        if 'product_name' in request.GET:
            productName = request.GET['product_name'] 
            stockMovements = stockMovements.filter(stock__service__name__icontains = productName)

        # END FILTERS <<<<<<<<<

        columns = []
        columns.append(['','','','','','Entradas','','','Salidas','','','Saldos','',''])
        columns.append(['Fecha Movimiento','Detalle','Producto Ref.','código de barras','Producto Nombre','Cant.','Val. Unit.','Total','Cant.','Val. Unit.','Total','Cant.','Val. Unit.','Total'])
        rows = []
        
        for movement in stockMovements:
            details = ''

            if movement.bill.type == 'BillInvoice':
                prefixBill = models.PrefixBill.objects.filter(bill_id = movement.bill.id).first()
                prefix = ''

                if prefixBill != None:
                    prefix = prefixBill.prefix
                details = 'Factura de Compra '+prefix+' '+str(movement.bill.code) if prefix != ' ' else 'Factura de Compra '+str(movement.bill.code)
                showBill = '/billing/bill_invoices/'+str(movement.bill.id)

            if movement.bill.type == 'BillSale':
                details = 'Factura de Venta '+str(movement.bill.code)
                if movement.bill.prefix != None:
                    details = 'Factura de Venta '+movement.bill.prefix.prefix+' '+str(movement.bill.code)
                showBill = '/billing/bill_sales/'+str(movement.bill.id)

            if movement.bill.type == 'CreditNote':
                details = 'Nota Crédito NC '+str(movement.bill.code)
                showBill = '/clients/credit_notes/'+str(movement.bill.id)+'/show'

            if movement.bill.type == 'CreditNoteProvider':
                prefixBill = models.PrefixBill.objects.filter(bill_id = movement.bill.id).first()
                prefix = ''

                if prefixBill != None:
                    prefix = prefixBill.prefix
                details = 'Nota Crédito Proveedor '+prefix+' '+str(movement.bill.code) if prefix != '' else 'Nota Crédito Proveedor '+str(movement.bill.code)
                showBill = '/providers/credit_notes/'+str(movement.bill.id)+'/show'

            service = movement.stock.service
            serviceBill = models.ServiceBills.objects.filter(bill_id = movement.bill.id, service_id = service.id).first()

            if serviceBill == None :
                serviceBill = models.ServiceBills.objects.filter(bill_id = movement.bill.bill_id, service_id = service.id).first()

            configs = models.Configs.objects.filter(enterprise_id = enterpriseId, type_config = 1).first()
            countDecimals = int(configs.value)

            rows.append([
               "{0:%Y-%m-%d %H:%M}".format(movement.created_at),
               details, 
               service.reference,
               service.barcode,
               service.name,
               movement.enter if movement.enter > 0 else '',
               round(serviceBill.cost_price, countDecimals),
               round(movement.enter * serviceBill.cost_price,countDecimals) if movement.enter > 0 else '',
               movement.comes_out if movement.comes_out > 0 else '',
               round(serviceBill.average_price, countDecimals),
               round(movement.comes_out * serviceBill.average_price, countDecimals) if movement.comes_out > 0 else '', 
               movement.balance,
               round(serviceBill.average_price, countDecimals),
               round(movement.balance * serviceBill.average_price,countDecimals),
            ])

        response = BillCtrl.exportExcelColumns(title = 'kardex', columns = columns, rows = rows)

        return response

def adjustmentIndex(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'}, 'stockAdjustments'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        stockAdjs = models.Bills.objects.filter(enterprise_id = enterpriseId,type = 'StockAdj').order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'per_page': 10,
        }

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

        countRows = stockAdjs.count()
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        stockAdjs = stockAdjs[minRank:maxRank]

        # END PAGINATION <<<<<<<<<<

        stockAdjsData = []

        for stockAdj in stockAdjs:
            data = {
                'id': stockAdj.id,
                'code': 'AI',
                'number': stockAdj.code,
                'date': "{0:%Y-%m-%d}".format(stockAdj.date_bill),
                'status': stockAdj.status,
            }

            stockAdjsData.append(data)

    return render(request,'stock/index-adjustment.html',{'stock_ctrl':'active','stock_adjustment_ctrl':'active','currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters,'stockAdjs':stockAdjsData})

def adjustmentNew(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'}, 'stockAdjustments'):
            return redirect('stockAdjustments')

        enterpriseId = request.session['enterpriseId']
        services = models.Services.objects.filter(enterprise_id = enterpriseId, is_service = 0)
        servicesSerializer = serializers.ServicesSerializer(services, many = True)
        servicesData = []

        consecutive = models.Consecutives.objects.filter(type_bill = 12, enterprise_id = enterpriseId).first()
        now = "{0:%Y-%m-%d}".format(UtilsCtrl.getTimeData())

        warehouses = models.WareHouses.objects.filter(enterprise_id = enterpriseId)
        warehousesSerializer = serializers.WarehousesSerializer(warehouses, many = True)

        for service in servicesSerializer.data:
            stock = models.Stocks.objects.filter(service_id = service['id']).first()
            onstock = 0

            if stock != None:
                onstock = stock.count

            service.update({'onstock': onstock})

            taxValue = models.Taxes.objects.get(id = service['tax_id']).percentage
            service.update({'tax_value': str(taxValue)})

            serviceJson = json.dumps(service)
            service.update({'json': serviceJson})

            servicesData.append(service)

        return render(request,'stock/new-adjustment.html',{'services':servicesData, 'prefix': consecutive.prefix,'consecutive': consecutive.current_number,'date': now, 'warehouses': warehousesSerializer.data})

    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'}, 'stockAdjustments'):
            return redirect('stockAdjustments')

        post_data = request.POST
        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        warehouse = int(post_data["stock_adj[warehouse_id]"]) 

        stockAdj = models.Bills.objects.create(
            code = post_data['stock_adj[number]'],
            status = 'available',
            message = post_data['stock_adj[message]'] if 'stock_adj[message]' in post_data else '',
            observation = post_data['stock_adj[observations]'] if 'stock_adj[observations]' in post_data else '',
            date_bill = post_data['stock_adj[date]'],
            enterprise_id = enterpriseId,
            type_bill_id = 12,
            created_at = now,
            updated_at = now,
            type = 'StockAdj',
            warehouse_id = warehouse,
        )

        increaseValue = 0
        decreaseValue = 0

        i = 1

        while 'service['+str(i)+'][service_new_quantity]' in post_data:

            key = 'service['+str(i)+']'

            service = models.Services.objects.get(id = post_data[key+'[select_services]'])
            tax = models.Taxes.objects.get(id = service.tax_id)

            serviceBill = models.ServiceBills.objects.create(
                bill_id =  stockAdj.id,
                service_id = service.id,
                code = service.code,
                name = service.name,
                description = service.description,
                tax_id = service.tax_id,
                tax_name = tax.name,
                percentage = tax.percentage,
                count = post_data[key+'[service_new_quantity]'],
                cost_price = post_data[key+'[service_new_cost_price]'],
                barcode = service.barcode,
                row_id = i,
                created_at = now,
                updated_at = now,
                cost_price_tax = post_data[key+'[service_new_cost_price_wtax]'],
                total = post_data[key+'[service_new_total_price_wtax]'],
                sub_total = post_data[key+'[service_new_total_price]'],
                cost_price_with_discount = post_data[key+'[service_new_cost_price]'],
                last_average_price = post_data[key+'[service_cost_price]'],
                last_stock = post_data[key+'[service_quantity]'],
                average_price = post_data[key+'[service_new_cost_price]']
            )

            if serviceBill.count > serviceBill.last_stock:
                increaseValue += float(post_data[key+'[service_cost_price]']) * float(post_data[key+'[service_quantity]'])
            else :
                decreaseValue += float(post_data[key+'[service_cost_price]']) * float(post_data[key+'[service_quantity]'])

            StockCtrl.comesOutStock(serviceId=service.id,count=int(post_data[key+'[service_quantity]']),billId=stockAdj.id, warehouseId= warehouse)
            StockCtrl.enterStock(serviceId=service.id,count=int(post_data[key+'[service_new_quantity]']),billId=stockAdj.id, warehouseId=warehouse)

            service.average_price = post_data[key+'[service_new_cost_price]']
            service.udated_at =  now
            service.save()

            i+=1

        BillCtrl.subaccountMovementRegistry(fullCode='143501',enterpriseId=enterpriseId,valueDebit=increaseValue,valueCredit=decreaseValue,billId=stockAdj.id,state='registered')
        BillCtrl.subaccountMovementRegistry(fullCode='613595',enterpriseId=enterpriseId,valueDebit=decreaseValue,valueCredit=increaseValue,billId=stockAdj.id,state='registered')

        consecutive = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 12).first()
        consecutive.current_number += 1
        consecutive.udated_at =  now
        consecutive.save()

        return JsonResponse({'status': 'success','message': 'Se ha creado el ajuste de inventarios correctamente', 'redirect_to': '/stock/adjustment'})

def adjustmentDelete(request,stockAdjId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_delete'}, 'stockAdjustments'):
            return redirect('stockAdjustments')

        stockAdj = models.Bills.objects.get(id = stockAdjId)
        now = UtilsCtrl.getTimeData()

        # delete accounts movements

        accountMovements = models.AccountMovements.objects.filter(bill_id = stockAdjId)
        accountMovements.delete()

        # update service and delete stock movements

        servicesBill = models.ServiceBills.objects.filter(bill_id = stockAdjId)

        for serviceBill in servicesBill:
            service = models.Services.objects.get(id = serviceBill.service_id)

            service.average_price = serviceBill.last_average_price
            service.udated_at =  now
            service.save()

            StockCtrl.deleteStock(serviceId=service.id,billId=stockAdjId, warehouseId= stockAdj.warehouse.id)
            StockCtrl.deleteStock(serviceId=service.id,billId=stockAdjId, warehouseId= stockAdj.warehouse.id)

        stockAdj.status = 'cancelled'
        stockAdj.updated_at = now
        stockAdj.save()

        return redirect('/stock/adjustment')

def adjustmentShow(request, stockAdjId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_show'}, 'stockAdjustments'):
            return redirect('stockAdjustments')

        enterpriseId = request.session['enterpriseId']
        stockAdj = models.Bills.objects.get(id = stockAdjId)
        consecutive = models.Consecutives.objects.filter(type_bill = 12, enterprise_id = enterpriseId).first()
        servicesBill = models.ServiceBills.objects.filter(bill_id = stockAdjId)
        servicesBillData = []

        for serviceBill in servicesBill:
            data = {
                'barcode': serviceBill.barcode,
                'name': serviceBill.name,
                'quantity': serviceBill.last_stock,
                'cost_price': serviceBill.last_average_price,
                'new_quantity': serviceBill.count,
                'new_cost_price': serviceBill.cost_price,
                'new_cost_price_wtax': serviceBill.cost_price_tax,
                'new_total_price': serviceBill.total,
                'new_total_price_wtax': serviceBill.sub_total,
            }

            servicesBillData.append(data)

        accountMovements = models.AccountMovements.objects.filter(bill_id = stockAdjId)
        pendingMovements = models.AccountMovements.objects.filter(bill_id = stockAdjId)

        totalDebit = models.AccountMovements.objects.filter(bill_id = stockAdjId).aggregate(total = Sum('value_debit'))
        totalCredit = models.AccountMovements.objects.filter(bill_id = stockAdjId).aggregate(total = Sum('value_credit'))

        return render(request, 'stock/show-adjustment.html', {'stockAdj': stockAdj, 'prefix': consecutive.prefix,'servicesBill': servicesBillData,'accountMovements': accountMovements,'totalCredit': totalCredit, 'totalDebit': totalDebit})

def adjustmentEdit(request, stockAdjId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'}, 'stockAdjustments'):
            return redirect('stockAdjustments')

        enterpriseId = request.session['enterpriseId']
        bill = models.Bills.objects.get(id = stockAdjId)
        billSerializer = serializers.BillsSerializer(bill) 
        services = models.Services.objects.filter(enterprise_id = enterpriseId, is_service = 0)
        servicesSerializer = serializers.ServicesSerializer(services, many = True)
        servicesData = []

        consecutive = models.Consecutives.objects.filter(type_bill = 12, enterprise_id = enterpriseId).first()
        date = "{0:%Y-%m-%d}".format(bill.date_bill)

        warehouses = models.WareHouses.objects.filter(enterprise_id = enterpriseId)
        warehousesSerializer = serializers.WarehousesSerializer(warehouses, many = True)

        for service in servicesSerializer.data:
            onstock = models.Stocks.objects.filter(service_id = service['id']).first().count
            service.update({'onstock': onstock})

            taxValue = models.Taxes.objects.get(id = service['tax_id']).percentage
            service.update({'tax_value': str(taxValue)})

            serviceJson = json.dumps(service)
            service.update({'json': serviceJson})

            servicesData.append(service)
        
        servicesBill = models.ServiceBills.objects.filter(bill_id = bill.id)
        servicesBillSerializer = serializers.ServiceBillsSerializer(servicesBill, many = True)

        return render(request,'stock/new-adjustment.html',{'services':servicesData, 'prefix': consecutive.prefix,'consecutive': bill.code,'date': date, 'services_bill': json.dumps(servicesBillSerializer.data), 'stockAdj': billSerializer.data, 'warehouses': warehousesSerializer.data})

    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_edit'}, 'stockAdjustments'):
            return redirect('stockAdjustments')

        post_data = request.POST
        enterpriseId = request.session['enterpriseId']
        stockAdj = models.Bills.objects.get(id = stockAdjId)
        now = UtilsCtrl.getTimeData()
        warehouse = int(post_data["stock_adj[warehouse_id]"]) 

        # delete accounts movements

        accountMovements = models.AccountMovements.objects.filter(bill_id = stockAdjId)
        accountMovements.delete()

        # update service and delete stock movements

        servicesBill = models.ServiceBills.objects.filter(bill_id = stockAdjId)

        for serviceBill in servicesBill:
            service = models.Services.objects.get(id = serviceBill.service_id)

            service.average_price = serviceBill.last_average_price
            service.udated_at =  now
            service.save()

            StockCtrl.deleteStock(serviceId=service.id,billId=stockAdjId, warehouseId= warehouse)
            StockCtrl.deleteStock(serviceId=service.id,billId=stockAdjId, warehouseId= warehouse)
        
        servicesBill.delete()

        # Create new adjustment

        increaseValue = 0
        decreaseValue = 0

        i = 1

        while 'service['+str(i)+'][service_new_quantity]' in post_data:

            key = 'service['+str(i)+']'

            service = models.Services.objects.get(id = post_data[key+'[select_services]'])
            tax = models.Taxes.objects.get(id = service.tax_id)

            serviceBill = models.ServiceBills.objects.create(
                bill_id =  stockAdj.id,
                service_id = service.id,
                code = service.code,
                name = service.name,
                description = service.description,
                tax_id = service.tax_id,
                tax_name = tax.name,
                percentage = tax.percentage,
                count = post_data[key+'[service_new_quantity]'],
                cost_price = post_data[key+'[service_new_cost_price]'],
                barcode = service.barcode,
                row_id = i,
                created_at = now,
                updated_at = now,
                cost_price_tax = post_data[key+'[service_new_cost_price_wtax]'],
                total = post_data[key+'[service_new_total_price_wtax]'],
                sub_total = post_data[key+'[service_new_total_price]'],
                cost_price_with_discount = post_data[key+'[service_new_cost_price]'],
                last_average_price = post_data[key+'[service_cost_price]'],
                last_stock = post_data[key+'[service_quantity]'],
                average_price = post_data[key+'[service_new_cost_price]']
            )

            if serviceBill.count > serviceBill.last_stock:
                increaseValue += float(post_data[key+'[service_cost_price]']) * float(post_data[key+'[service_quantity]'])
            else :
                decreaseValue += float(post_data[key+'[service_cost_price]']) * float(post_data[key+'[service_quantity]'])

            StockCtrl.comesOutStock(serviceId=service.id,count=int(post_data[key+'[service_quantity]']),billId=stockAdj.id, warehouseId= warehouse)
            StockCtrl.enterStock(serviceId=service.id,count=int(post_data[key+'[service_new_quantity]']),billId=stockAdj.id, warehouseId = warehouse)

            service.average_price = post_data[key+'[service_new_cost_price]']
            service.udated_at =  now
            service.save()

            i+=1

        BillCtrl.subaccountMovementRegistry(fullCode='143501',enterpriseId=enterpriseId,valueDebit=increaseValue,valueCredit=decreaseValue,billId=stockAdj.id,state='registered')
        BillCtrl.subaccountMovementRegistry(fullCode='613595',enterpriseId=enterpriseId,valueDebit=decreaseValue,valueCredit=increaseValue,billId=stockAdj.id,state='registered')

        stockAdj.updated_at = now
        stockAdj.warehouse_id = warehouse 
        stockAdj.save()

        return JsonResponse({'status': 'success','message': 'Se ha actualizado el ajuste de inventarios correctamente', 'redirect_to': '/stock/adjustment'})