from django.shortcuts import render, redirect
from data import models, serializers
from django.http import JsonResponse, HttpResponse
from datetime import date,datetime
from sipymes.settings import (
    TYPE_DOCUMENT,
    RETENTION_AGENT, RETENTION_TYPES,
    BILL_STATES,
    ELECTRONIC_INVOICE_STATUS,
    STATUS
)
from django.db.models import Sum
from billing.controllers import BillCtrl
from stock.controllers import StockCtrl
from services.controllers import ServicesCtrl
from apidian.controllers import ApiDianCtrl
from apidian.strings import Strings
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl
from billing.mail import MailCtrl
import json
import base64

def getPermissions(request,permissionsList,moduleCode = 'billingModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def indexBillQuotation(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'quotationBills'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']

        # >>>>>>>> FILTERS

        addedFilters = ''

        filtersList = [
            'start_date',
            'end_date',
            'client_id',
            'status',
            'bill_code',
            'page',
            'per_page',
        ]

        filters = {}

        for filterData in filtersList:
            filters[filterData] = request.GET[filterData] if filterData in request.GET else ''
            if addedFilters != '':
                addedFilters += '&' + filterData + '=' + request.GET[filterData] if filterData in request.GET else ''
            else:
                addedFilters += filterData + '=' + request.GET[filterData] if filterData in request.GET else ''

        bills = BillCtrl.getBillsData(enterpriseId = enterpriseId, filters = filters, billType = 'BillQuotation')

        thirds = UtilsCtrl.getThirdsList(enterpriseId = enterpriseId, thirdType = 'Client')

        return render(request,'bill_quotation/index.html',{'bill_quotation_ctrl': 'active', 'filters': filters, 'addedFilters':addedFilters, 'bills': bills, 'thirds': thirds})
    
def newBillQuotation(request):
    
    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        thirds = UtilsCtrl.getThirdsList(enterpriseId = enterpriseId, thirdType='Client')
        billQuotationConsecutive = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 1).first()
        date = UtilsCtrl.getTimeData()
        date = UtilsCtrl.siimpleDateFormatter(date = date, typeDate = 'date')

        billData = {
            'prefix': billQuotationConsecutive.prefix,
            'current_number': billQuotationConsecutive.current_number,
            'date_bill': date,
            'date_due': date,
        }

        paymentFormats = models.PayFormats.objects.filter(enterprise_id = enterpriseId)

        services = models.Services.objects.filter(enterprise_id  = enterpriseId)
        servicesSerializer = serializers.ServicesSerializer(services, many = True)

        servicesData = []

        for service in servicesSerializer.data:
            pricesList = models.ListPriceValues.objects.filter(service_id = service['id']) 
            pricesListSerializer = serializers.ListPriceValuesSerializer(pricesList, many = True)
            pricesListData = []

            for price in pricesListSerializer.data:
                namePriceList = models.ListPrices.objects.get(id = price['list_price']).name
                price.update({'name': namePriceList})
                pricesListData.append(price)
                
            service.update({
                'json': json.dumps(service),
                'prices_list_json': json.dumps(pricesListData)
            })

            servicesData.append(service)
        
        taxes = models.Taxes.objects.filter(enterprise_id = enterpriseId)
        taxesSerializer = serializers.TaxesSerializer(taxes, many = True)

        taxesData = []

        for tax in taxesSerializer.data:
            tax.update({
                'json': json.dumps(tax)
            })

            taxesData.append(tax)

        return render(request,'bill_quotation/new.html',{'bquotation_ctrl': 'active','thirds': thirds, 'bill': billData, 'date': date, 'paymentFormats': paymentFormats, 'services': servicesData, 'taxes': taxesData})

    if request.method == 'POST':

        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        postData = request.POST

        billData = {
            "code" : postData["bill_quotation[code]"],
            "code_auto" : 0,
            "third_party" : postData["bill_quotation[third]"],
            "address" : postData["bill_quotation[address]"],
            "email" : postData["bill_quotation[email]"],
            "date_bill" : datetime.strptime(postData["bill_quotation[date_bill]"],'%Y-%m-%d'),
            "date_due" : postData["bill_quotation[date_bill]"],
            "type" : "BillQuotation",
            "type_bill_id" : 1,
            "enterprise_id" : enterpriseId, 
            "created_at": now,
            "updated_at": now,
            'status':'available', 
            'total': postData["bill_quotation[total]"],
            'subtotal': postData["bill_quotation[subtotal]"],
            'discount': postData["bill_quotation[discount]"],
            'total_pay': 0,
            'taxable_base': postData["bill_quotation[taxable_base]"],
        }

        billSerialized = serializers.BillsSerializer(data = billData)

        if billSerialized.is_valid():
            billSerialized.save()

            prefix = {
                'bill' : billSerialized.data['id'], 
                'type' : "BillQuotation",
                'prefix' : postData["bill_quotation[prefix]"].upper().strip(),
                'created_at' : now, 
                'updated_at' : now,
            }

            prefixSerializer = serializers.PrefixBillSerializer(data = prefix)

            if prefixSerializer.is_valid():
                prefixSerializer.save()
            
            i = 1

            while 'bill_quotation[service_bill][' + str(i) + '][service_id]' in postData:

                service = models.Services.objects.get(id = postData['bill_quotation[service_bill][' + str(i) + '][service_id]'] )
                tax = models.Taxes.objects.get(id = service.tax_id)

                serviceBill = {
                    'bill':billSerialized.data['id'],
                    "code": service.code, 
                    "service": service.id, 
                    "tax_id": tax.id, 
                    "discount": postData['bill_quotation[service_bill]['+str(i)+'][discount]'], 
                    "count": postData['bill_quotation[service_bill]['+str(i)+'][count]'], 
                    "cost_price_tax": postData['bill_quotation[service_bill]['+str(i)+'][cost_price_tax]'], 
                    "cost_price": postData['bill_quotation[service_bill]['+str(i)+'][cost_price]'],
                    "total": postData['bill_quotation[service_bill]['+str(i)+'][total]'],
                    'name': service.name,
                    'tax_name': tax.name, 
                    'percentage': tax.percentage, 
                    'barcode': service.barcode,
                    'row_id': i,
                    'created_at': now, 
                    'updated_at': now,
                    'average_price': service.average_price,
                    'cost_price_with_discount': postData['bill_quotation[service_bill]['+str(i)+'][cost_price_to]'].replace(',',''),
                }

                serviceSerializer = serializers.ServiceBillsSerializer(data = serviceBill)

                if serviceSerializer.is_valid():
                    serviceSerializer.save()

                i += 1

            billQuotationConsecutive = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 1).first()

            billQuotationConsecutive.current_number += 1
            billQuotationConsecutive.save()
        
        else: 
            print(billSerialized.errors)

        
        return JsonResponse({'status': 'success', 'message': 'Cotización creada con exito.', 'redirect_to': '/billing/bill_quotations'})

def get_prefix(request):    

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')
    
    enterpriseId = request.session['enterpriseId']
    resolutionConfig =models.ConfigResolutions.objects.filter(enterprise_id = enterpriseId).first() 
    resolutionConfigSerializer = serializers.ConfigResolutionsSerializer(resolutionConfig)

    consecutiveBillSale = models.Consecutives.objects.filter(type_bill=4,enterprise_id = enterpriseId).first()
    consecutiveBillSaleSerializer = serializers.ConsecutivesSerializer(consecutiveBillSale)
    consecutiveBillInvoice = models.Consecutives.objects.filter(type_bill=6,enterprise_id = enterpriseId).first()
    consecutiveBillInvoiceSerializer = serializers.ConsecutivesSerializer(consecutiveBillInvoice)
    consecutiveBillQuotation = models.Consecutives.objects.filter(type_bill=1,enterprise_id = enterpriseId).first()
    consecutiveBillQuotSerializer = serializers.ConsecutivesSerializer(consecutiveBillQuotation)
    consecutiveBillOrder = models.Consecutives.objects.filter(type_bill=7,enterprise_id = enterpriseId).first()
    consecutiveBillOrderSerializer = serializers.ConsecutivesSerializer(consecutiveBillOrder)
    consecutiveCreditNote = models.Consecutives.objects.filter(type_bill=8,enterprise_id = enterpriseId).first()
    consecutiveCreditNoteSerializer = serializers.ConsecutivesSerializer(consecutiveCreditNote)
    consecutiveDebitNote = models.Consecutives.objects.filter(type_bill = 9, enterprise_id = enterpriseId).first()
    consecutiveDebitNoteSerializer = serializers.ConsecutivesSerializer(consecutiveDebitNote)

    resolutionsCodes = models.ResolutionsCodes.objects.filter(resolution_id__enterprise_id=enterpriseId,resolution_id__state = 1).union(models.ResolutionsCodes.objects.filter(resolution_id__enterprise_id=0,resolution_id__state = 1)) 
    resolutionsCodesSerializer = serializers.ResolutionsCodesSerializer(resolutionsCodes, many= True)

    return JsonResponse({'resolution': resolutionConfigSerializer.data,'resolution_code': resolutionsCodesSerializer.data,'consecutive_bill_sale': consecutiveBillSaleSerializer.data,'consecutive_bill_invoice': consecutiveBillInvoiceSerializer.data,'consecutive_credit_note': consecutiveCreditNoteSerializer.data, 'consecutive_debit_note':consecutiveDebitNoteSerializer.data})

def getBillQuotation(request,bq_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'},'quotationBills'):
            return redirect('quotationBills')

        enterprise_id = request.session['enterpriseId']

        resolutionsCodes = models.ResolutionsCodes.objects.filter(resolution_id__enterprise_id=enterprise_id) 
        resolutionsCodesSerializer = serializers.ResolutionsCodesSerializer(resolutionsCodes, many= True)

        consec_bill_quot = models.Consecutives.objects.filter(type_bill=1)
        consecutiveBillQuotSerializer = serializers.ConsecutivesSerializer(consec_bill_quot,many = True)

        today = date.today()
        todayFormat = str(today.year)+'/'+str(today.month)+'/'+str(today.day)

        clients = models.ThirdParties.objects.filter(enterprise_id=enterprise_id,type__icontains='Client')
        clientsSerializer = serializers.ThirdPartiesSerializer(clients, many=True)

        clientData = []

        for temp in clientsSerializer.data:
            client = temp 
            client.update({'json':json.dumps(client)})
            clientData.append(client)

        sellers = models.User.objects.filter(enterprise_id = enterprise_id,rol_id__name='seller') 
        sellersSerializer = serializers.UsersSerializer(sellers, many=True)

        services = models.Services.objects.filter(enterprise_id = enterprise_id ) 
        servicesSerializer = serializers.ServicesSerializer(services, many=True)

        serviceData = []

        for temp in servicesSerializer.data:
            service = temp 
            service.update({'json':json.dumps(service)})
        
            pricesList = models.ListPriceValues.objects.filter(service_id = temp['id'])
            pricesListSerializer = serializers.ListPriceValuesSerializer(pricesList,many=True) 

            service.update({'list_price_json':json.dumps(pricesListSerializer.data)})
            serviceData.append(service)

        taxes = models.Taxes.objects.filter(enterprise_id = enterprise_id) 
        taxesSerializer = serializers.TaxesSerializer(taxes, many=True)

        taxData = []

        for temp in taxesSerializer.data:
            tax = temp 
            tax.update({'json':json.dumps(tax)})
            taxData.append(tax)
        
        billq = models.Bills.objects.get(id = bq_id)
        billqSerializer = serializers.BillsSerializer(billq)

        servicesBill = models.ServiceBills.objects.filter(bill_id = bq_id)
        servicesBillSerializer = serializers.ServiceBillsSerializer(servicesBill,many=True)
        print(servicesBillSerializer.data)

        regimenList = models.Regimen.objects.filter(enterprise_id = enterprise_id)
        listPrices = models.ListPrices.objects.filter(enterprise_id = enterprise_id)
        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)

        return render(request,'bill_quotation/edit.html',{'resolutionsCodes': resolutionsCodesSerializer.data,'consec_bill_quot': consecutiveBillQuotSerializer.data[0],'date':todayFormat,'clients': clientData,'statusList':STATUS,'sellers': sellersSerializer.data,'services': serviceData,'taxes':taxData, 'bill': billq, 'servicesBill': servicesBill, 'bill_json': json.dumps(billqSerializer.data),'documentTypes': TYPE_DOCUMENT,'regimenList': regimenList, 'retentionAgent': RETENTION_AGENT,'listPrices': listPrices,'payFormats': payFormats, "services_bill_json": json.dumps(servicesBillSerializer.data)})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_edit'},'quotationBills'):
            return redirect('quotationBills')

        return JsonResponse({'data': request.POST})

def deleteBillQuotation(request, billId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':
        bill = models.Bills.objects.get(id = billId)
        billServices = models.ServiceBills.objects.filter(bill_id = billId)

        for billService in billServices:
            StockCtrl.deleteStock(serviceId = billService.service_id,billId = billId, warehouseId= bill.warehouse.id)

        billServices.delete()
        bill.delete()

        return redirect('/billing/bill_quotations')

def indexBillSale(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'saleBills'):
            return redirect('dashboard')

        enterprise_id = request.session['enterpriseId']
        bills = models.Bills.objects.filter(enterprise_id = enterprise_id , type = 'BillSale').exclude(status = 'canceled').order_by('-id')
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId= enterprise_id)

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'start_date': '',
            'end_date': '',
            'start_date_due': '',
            'end_date_due': '',
            'client_id': 0,
            'seller_id': 0,
            'status': '',
            'bill_code': '',
            'show_canceled': '',
        }

        if 'show_canceled' in request.GET:
            show_canceled = request.GET['show_canceled'] 
            bills = models.Bills.objects.filter(enterprise_id = enterprise_id , type = 'BillSale').order_by('-id')
            addedFilters += '&show_canceled='+show_canceled
            filters['show_canceled'] = show_canceled 

        if 'start_date' in request.GET:
            start_date = request.GET['start_date'] 
            bills = bills.filter(date_bill__gte = start_date)
            addedFilters += '&start_date='+start_date
            filters['start_date'] = start_date

        if 'end_date' in request.GET:
            end_date = request.GET['end_date'] 
            bills = bills.filter(date_bill__lte = end_date)
            addedFilters += '&end_date='+end_date

        if 'start_date_due' in request.GET:
            start_date_due = request.GET['start_date_due'] 
            bills = bills.filter(date_due__gte = start_date_due)
            addedFilters += '&start_date_due='+start_date_due
            filters['start_date_due'] = start_date_due

        if 'end_date_due' in request.GET:
            end_date_due = request.GET['end_date_due'] 
            bills = bills.filter(date_due__lte = end_date_due)
            addedFilters += '&end_date_due='+end_date_due
            filters['end_date_due'] = end_date_due   

        if 'client_id' in request.GET:
            clientId = request.GET['client_id'] 
            bills = bills.filter(third_party__id = clientId)
            addedFilters += '&client_id ='+clientId
            filters['client_id'] = int(clientId)

        if 'seller_id' in request.GET:
            sellerId = request.GET['seller_id'] 
            bills = bills.filter(seller__id= sellerId)
            addedFilters += '&seller_id='+sellerId
            filters['seller_id'] = int(sellerId)

        if 'status' in request.GET:
            status = request.GET['status'] 
            bills = bills.filter(status__icontains = status)
            addedFilters += '&status='+status
            filters['status'] = status 

        if 'bill_code' in request.GET:
            billCode = request.GET['bill_code'] 
            bills = bills.filter(code = billCode)
            addedFilters += '&bill_code='+billCode
            filters['bill_code'] = billCode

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

        countRows = bills.count()
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        bills = bills[minRank:maxRank]
        
        # END PAGINATION <<<<<<<<<<

        # Bill Formatter

        billsData = []

        for bill in bills:

            billData = UtilsCtrl.getBillTypeCode(bill)

            # ********* TO DOWNLOAD OF APIDIAN ********

            code = 990000000 + int(bill.code)
            pdfCode =  f'FES-SETP{code}.pdf'

            openStatusList = {
                'pending_api',
                'pending_dian',
                'issued',
                'issued_confirm_receipt',
                'issued_receipt_products',
            }

            if bill.status_ei in openStatusList:
                ApiDianCtrl.getBillEvents(bill.id)
                bill = models.Bills.objects.get(id = bill.id)

            # ******** END ********

            billsData.append({
                'id': bill.id,
                'code': billData['billCode'], 
                'third_party': UtilsCtrl.getThirdName(bill.third_party), 
                'date_due': UtilsCtrl.siimpleDateFormatter(bill.date_due,'date') if bill.date_due else '',
                'date_bill': UtilsCtrl.siimpleDateFormatter(bill.date_bill,'date'),
                'seller': bill.seller.name + bill.seller.last_name if bill.seller is not None else '' ,
                'total': UtilsCtrl.moneyFormatter(bill.total, countDecimals),
                'status': BILL_STATES[bill.status],
                'status_ei': ELECTRONIC_INVOICE_STATUS[bill.status_ei] if bill.status_ei != None else '',
                'dian_url': f'https://catalogo-vpfe-hab.dian.gov.co/Document/Details?trackId={bill.uuid_ei}' if bill.uuid_ei else '',
                'pdf_apidian': f'https://45.79.28.120:4030/api/invoice/1136881880/{pdfCode}' if bill.is_electronic_invoice else '',
            })

        rols = models.Rols.objects.filter(name = 'seller',enterprise_id = enterprise_id).first()
        sellers = models.User.objects.filter(rol_id = rols.id,enterprise_id = enterprise_id)
        clients = models.ThirdParties.objects.filter(enterprise_id=enterprise_id,type__icontains='Client')
        
        return render(request,'bill_sale/index.html',{'bills': billsData,'bill_ctrl': 'active','bills_ctrl': 'active', 'status': STATUS,'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters,'sellers': sellers,'clients':clients})

def billSaleListExportCSV(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'saleBills'):
            return redirect('dashboard')

        enterprise_id = request.session['enterpriseId']
        bills = models.Bills.objects.filter(enterprise_id = enterprise_id , type = 'BillSale').exclude(status = 'canceled').order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'start_date': '',
            'end_date': '',
            'start_date_due': '',
            'end_date_due': '',
            'client_id': 0,
            'seller_id': 0,
            'status': '',
            'bill_code': '',
            'show_canceled': '',
        }

        if 'show_canceled' in request.GET:
            show_canceled = request.GET['show_canceled'] 
            bills = models.Bills.objects.filter(enterprise_id = enterprise_id , type = 'BillSale').order_by('-id')
            addedFilters += '&show_canceled='+show_canceled
            filters['show_canceled'] = show_canceled 

        if 'start_date' in request.GET:
            start_date = request.GET['start_date'] 
            bills = bills.filter(date_bill__gte = start_date)
            addedFilters += '&start_date='+start_date
            filters['start_date'] = start_date

        if 'end_date' in request.GET:
            end_date = request.GET['end_date'] 
            bills = bills.filter(date_bill__lte = end_date)
            addedFilters += '&end_date='+end_date

        if 'start_date_due' in request.GET:
            start_date_due = request.GET['start_date_due'] 
            bills = bills.filter(date_due__gte = start_date_due)
            addedFilters += '&start_date_due='+start_date_due
            filters['start_date_due'] = start_date_due

        if 'end_date_due' in request.GET:
            end_date_due = request.GET['end_date_due'] 
            bills = bills.filter(date_due__lte = end_date_due)
            addedFilters += '&end_date_due='+end_date_due
            filters['end_date_due'] = end_date_due   

        if 'client_id' in request.GET:
            clientId = request.GET['client_id'] 
            bills = bills.filter(third_party__id = clientId)
            addedFilters += '&client_id ='+clientId
            filters['client_id'] = int(clientId)

        if 'seller_id' in request.GET:
            sellerId = request.GET['seller_id'] 
            bills = bills.filter(seller__id= sellerId)
            addedFilters += '&seller_id='+sellerId
            filters['seller_id'] = int(sellerId)

        if 'status' in request.GET:
            status = request.GET['status'] 
            bills = bills.filter(status__icontains = status)
            addedFilters += '&status='+status
            filters['status'] = status 

        if 'bill_code' in request.GET:
            billCode = request.GET['bill_code'] 
            bills = bills.filter(code = billCode)
            addedFilters += '&bill_code='+billCode
            filters['bill_code'] = billCode

        # END FILTERS <<<<<<<<<

        columns = [
            'Prefijo',
            'Código',
            'Cliente',
            'Fecha Vencimiento',
            'Fecha Factura',
            'Vendedor',
            'Total',
            'Estado',
            'Fecha creación',
            'Fecha Actualizada'
        ] 
        rows = []

        for bill in bills:
            rows.append([
                bill.prefix.prefix,
                bill.code,
                bill.third_party.business_name,
                "{0:%Y-%m-%d %H:%M}".format(bill.date_due),
                "{0:%Y-%m-%d %H:%M}".format(bill.date_bill),
                bill.seller.name + ' ' + bill.seller.last_name,
                bill.total,
                bill.status,
                "{0:%Y-%m-%d %H:%M}".format(bill.created_at),
                "{0:%Y-%m-%d %H:%M}".format(bill.updated_at)
            ])
        
        response = BillCtrl.exportExcel(title = 'salebills', columns = columns, rows = rows)
    
        return response

def newBillSale(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'},'saleBills'):
            return redirect('saleBills')

        enterprise_id = request.session['enterpriseId']
        consec_bill_sale = models.Consecutives.objects.filter(type_bill=4,enterprise_id = enterprise_id)
        clientsData = UtilsCtrl.getThirdsList(enterpriseId=enterprise_id, thirdType='Client')

        today = date.today()
        todayFormat = str(today.year)+'/'+str(today.month)+'/'+str(today.day)

        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)
        payFormatsSerializer = serializers.PayFormatsSerializer(payFormats, many = True)
        formatsData = []

        for temp in payFormatsSerializer.data:
            pFormat = temp
            pFormat.update({'json':json.dumps(pFormat)})
            formatsData.append(pFormat)

        sellers = models.User.objects.filter(enterprise_id = enterprise_id, rol_id__name='seller') 
        services = models.Services.objects.filter(enterprise_id = enterprise_id).exclude(status = 'disabled')
        taxes = models.Taxes.objects.filter(enterprise_id = enterprise_id) 
        taxesSerializer = serializers.TaxesSerializer(taxes, many = True)
        taxesData = []

        for tax in taxesSerializer.data:
            tax.update({'json': json.dumps(tax)})
            taxesData.append(tax)

        listPrice = models.ListPrices.objects.filter(enterprise_id = enterprise_id)
        listPriceSerializer = serializers.ListPricesSerializer(listPrice, many=True)
        listPriceTemp = []

        for price in listPriceSerializer.data:
            pFormat = price
            pFormat.update({'json':json.dumps(pFormat)})
            listPriceTemp.append(pFormat)

        documentTypes = TYPE_DOCUMENT
        regimen = models.Regimen.objects.filter(enterprise_id = enterprise_id)
        regimenSerializer = serializers.RegimenSerializer(regimen, many = True)
        retentionAgent = RETENTION_AGENT
        rols = models.Rols.objects.filter(name = 'seller',enterprise_id = enterprise_id)
        rolsSerializer = serializers.RolsSerializer(rols, many=True) 
        rolSeller = rolsSerializer.data[0]
        sellers = models.User.objects.filter(rol_id = rolSeller['id'],enterprise_id = enterprise_id)
        sellersSerializer = serializers.UsersSerializer(sellers, many = True)
        userRols = models.Rols.objects.filter(enterprise_id = enterprise_id)
        userRolsSerializer = serializers.RolsSerializer(userRols, many = True)
        warehouses = models.WareHouses.objects.filter(enterprise_id = enterprise_id)
        warehousesSerializer = serializers.WarehousesSerializer(warehouses, many = True)

        if 'bill_id_to_clone' in request.GET:
            bill_id = request.GET['bill_id_to_clone']
            bill = models.Bills.objects.get(id = bill_id)
            billSerializer = serializers.BillsSerializer(bill)

            servicesBill = models.ServiceBills.objects.filter(bill_id = bill_id)
            servicesBillSerializer = serializers.ServiceBillsSerializer(servicesBill, many = True)                

            consec_bill_sale = consec_bill_sale[0]

            if bill.prefix_id:
                consec_bill_sale = models.ResolutionsCodes.objects.get(id = bill.prefix_id)
            

            return render(request,'bill_sale/new.html',{'consec_bill_sale': consec_bill_sale,'clients':clientsData,'date': todayFormat, 'payFormats':formatsData,'sellers': sellers, 'services': services, 'taxes': taxesData, 'list_price': listPriceTemp, 'bill': bill, 'bill_json': json.dumps(billSerializer.data),'services_bill_json': json.dumps(servicesBillSerializer.data), 'services_bill': servicesBill,'documentTypes': documentTypes, 'regimenList': regimenSerializer.data, 'retentionAgent': retentionAgent,'sellers': sellersSerializer.data, 'userRols': userRolsSerializer.data, 'warehouses': warehousesSerializer.data})
        
        if 'sale_referral' in request.GET:
            bill_id = request.GET['sale_referral']
            bill = models.Bills.objects.get(id = bill_id)
            billSerializer = serializers.BillsSerializer(bill)

            servicesBill = models.ServiceBills.objects.filter(bill_id = bill_id)
            servicesBillSerializer = serializers.ServiceBillsSerializer(servicesBill, many = True)                

            return render(request,'bill_sale/new.html',{'clients':clientsData,'date': todayFormat, 'payFormats':formatsData,'sellers': sellers, 'services': services, 'taxes': taxesData, 'list_price': listPriceTemp, 'bill': bill, 'bill_json': json.dumps(billSerializer.data),'services_bill_json': json.dumps(servicesBillSerializer.data), 'services_bill': servicesBill,'documentTypes': documentTypes, 'regimenList': regimenSerializer.data, 'retentionAgent': retentionAgent,'sellers': sellersSerializer.data, 'userRols': userRolsSerializer.data, 'sale_referral': bill.id, 'warehouses': warehousesSerializer.data})

        return render(request,'bill_sale/new.html',{'consec_bill_sale': consec_bill_sale[0],'clients':clientsData,'date': todayFormat, 'payFormats':formatsData,'sellers': sellers, 'services': services, 'taxes': taxesData, 'list_price': listPriceTemp,'documentTypes': documentTypes, 'regimenList': regimenSerializer.data, 'retentionAgent': retentionAgent,'sellers': sellersSerializer.data, 'userRols': userRolsSerializer.data, 'warehouses': warehousesSerializer.data})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'},'saleBills'):
            return redirect('saleBills')

        post_data = request.POST
        enterprise_id = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()

        configResolutions = models.ConfigResolutions.objects.filter(enterprise_id = enterprise_id).first()
        code = 0

        requiredEI = False 
        saveBill = False

        if 'save' in request.GET:
            saveBill = True

        if configResolutions.required == 1:
            if "bill_sale[prefix_id]" in post_data:
                if post_data["bill_sale[prefix_id]"] == '':
                    return JsonResponse({'status': 'error', 'message': 'Debe seleccionar un prefijo'})

            else:
                return JsonResponse({'status': 'error', 'message': 'Debe seleccionar un prefijo'})
            
            resolutionCode = models.ResolutionsCodes.objects.get(id = post_data["bill_sale[prefix_id]"])
            resolution = models.Resolutions.objects.get(id = resolutionCode.resolution.id)

            if resolution.number_resolutions != '01 General' and resolution.date_expiration < now.date():
                return JsonResponse({'status': 'error', 'message': 'La resolución seleccionada ha expirado'})
            
            if resolutionCode != None:
                requiredEI = resolutionCode.required_ei
                code = int(post_data["bill_sale[code]"])

                if requiredEI:
                    code = ApiDianCtrl.getLastConsecutive(1,resolutionCode.prefix)

                if int(resolutionCode.number_end) < code:
                    return JsonResponse({'status': 'error', 'message': 'El número de consecutivo sobrepasa el aprobado para la resolución configurada'})

                billExists = models.Bills.objects.filter(enterprise_id = enterprise_id, prefix_id = post_data["bill_sale[prefix_id]"], code = code).first()

                while billExists != None:
                    code += 1
                    billExists = models.Bills.objects.filter(enterprise_id = enterprise_id, prefix_id = post_data["bill_sale[prefix_id]"], code = code).first()

        else:
            billExists = models.Bills.objects.filter(enterprise_id = enterprise_id, prefix = None, code = post_data["bill_sale[code]"], type = 'BillSale' ).first()
            if billExists != None:
                return JsonResponse({'status': 'error', 'message': 'El número de consecutivo ingresado ya se encuentra registrado.'})
                    
        warehouse = int(post_data["bill_sale[warehouse_id]"]) 

        bill_data = {
            "code" : code,
            "prefix" : post_data["bill_sale[prefix_id]"] if "bill_sale[prefix_id]" in post_data else None,
            "code_auto" : post_data["bill_sale[code_auto]"],
            "third_party" : post_data["bill_sale[third_party_id]"],
            "address" : post_data["bill_sale[address]"],
            "email" : post_data["bill_sale[email]"],
            "date_bill" : datetime.strptime(post_data["bill_sale[date_bill]"],'%Y-%m-%d'),
            "pay_format_id" : post_data["bill_sale[pay_format_id]"],
            "date_due" : post_data["bill_sale[date_due]"],
            "seller" : post_data["bill_sale[seller_id]"],
            "type" : "BillSale",
            "enterprise_id" : enterprise_id, 
            "created_at": now,
            "updated_at": now,
            'status':'outstanding', 
            'message': post_data["bill_sale[message]"],
            'observation': post_data["bill_sale[observation]"],
            'services':None, 
            'list_default_client':None, 
            'type_bill_id':None, 
            'provider_id':None,
            'state': None, 
            'total': post_data["bill_sale[total]"],
            'subtotal': post_data["bill_sale[subtotal]"],
            'discount': post_data["bill_sale[discount]"],
            'total_pay': 0,
            #'taxable_base': post_data["bill_sale[taxable_base]"],
            'taxable_base': post_data["bill_sale[subtotal]"],
            "warehouse": warehouse, 
        }

        i = 1
        try:
            while post_data["bill_sale[service_bills_attributes]["+str(i)+"][service_id]"] != None:
                print("Producto "+ str(i))
                i += 1
        except:
            if i == 1:
                return JsonResponse({'status':'error','message':'no hay datos en la lista'})

        
        billSerializer = serializers.BillsSerializer(data = bill_data)
        if billSerializer.is_valid():

            try:
                billSerializer.save()
            except Exception as e:
                return JsonResponse({'status':'error', 'message':e.args[0]})

            if 'sale_referral_id' in post_data and post_data['sale_referral_id'] != '':
                saleReferralId = int(post_data['sale_referral_id'])
                servicesSaleReferral = models.ServiceBills.objects.filter(bill_id = saleReferralId)
                sale_referral = models.Bills.objects.get( id = saleReferralId)

                for serviceSaleReferral in servicesSaleReferral:
                    StockCtrl.deleteStock(serviceId= serviceSaleReferral.service_id, billId= saleReferralId, warehouseId= warehouse)

                sale_referral.status = 'invoiced'
                sale_referral.bill_id = billSerializer.data['id']
                sale_referral.updated_at = now
                sale_referral.save()

            taxesData = {}

            i = 1

            while f"bill_sale[service_bills_attributes][{str(i)}][service_id]" in post_data:
                param = "bill_sale[service_bills_attributes]["+str(i)+"]"
                service = models.Services.objects.get(id = post_data[param+"[service_id]"])
                tax = models.Taxes.objects.get(id = post_data[param+"[tax_id]"])
                service_data = {
                    'bill': billSerializer.data['id'], 
                    'service': post_data[param+"[service_id]"],
                    'code': service.code,
                    'name': post_data[param+"[name]"],
                    'tax_id': tax.id,
                    'tax_name': tax.name, 
                    'percentage': tax.percentage, 
                    'discount': post_data[param+"[discount]"],
                    'count': post_data[param+"[count]"],
                    'cost_price': post_data[param+"[cost_price]"],
                    'barcode': service.barcode,
                    'row_id': i,
                    'created_at': now, 
                    'updated_at': now, 
                    'cost_price_tax': post_data[param+"[cost_price_tax]"],
                    'total': post_data[param+"[total]"],
                    'sub_total': post_data[param+"[sub_total]"],
                    'cost_price_with_discount': post_data[param+"[cost_price_with_discount]"],
                    'average_price': service.average_price,
                }

                if str(tax.id) in taxesData:
                    taxesData[str(tax.id)] += float(post_data[param+"[total]"]) - float(post_data[param+"[sub_total]"])
                else:
                    taxesData[str(tax.id)] = float(post_data[param+"[total]"]) - float(post_data[param+"[sub_total]"])
                
                serviceBillsSerializer = serializers.ServiceBillsSerializer(data = service_data)

                if serviceBillsSerializer.is_valid():
                    serviceBillsSerializer.save()
                    StockCtrl.comesOutStock(serviceId = service.id,count = int(post_data[param+"[count]"]),billId = billSerializer.data['id'], warehouseId= warehouse)
                else:
                    return JsonResponse({'status':'error','message': serviceBillsSerializer.errors})

                i += 1
            
            i = 1

            while 'bill_sale[retention_bills_attributes]['+str(i)+'][retention_type]' in post_data:

                param = "bill_sale[retention_bills_attributes]["+str(i)+"]"

                try:

                    retention_data = {
                        "retention_type": post_data[param+"[retention_type]"],
                        "retention": post_data[param+"[retention_id]"],
                        "percentaje": post_data[param+"[percentaje]"],
                        "value": post_data[param+"[value]"],
                        "bill": billSerializer.data['id'],
                        "created_at": now,
                        "updated_at": now,
                    }

                    retentionSerializer = serializers.RetentionBillsSerializer(data = retention_data)

                    if retentionSerializer.is_valid():
                        retentionSerializer.save()
                    else:
                        return JsonResponse({'status':'error','message': retentionSerializer.errors})

                except Exception as e:
                    print(e)
                    pass

                i += 1

            if "bill_sale[prefix_id]" in post_data:
                resolutionCode = models.ResolutionsCodes.objects.get(id = post_data["bill_sale[prefix_id]"])
                requiredEI = resolutionCode.required_ei

                if requiredEI:
                    resolutionCode.current_number = code + 1
                else: 
                    resolutionCode.current_number += 1

                resolutionCode.save()

            else :
                consec_bill_sale= models.Consecutives.objects.filter(type_bill=4,enterprise_id = request.session['enterpriseId'])
                consecutive = consec_bill_sale[0]
                consecutive.current_number += 1
                consecutive.save()

            # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

            enterpriseId = request.session['enterpriseId']

            # >>>>>>>>> CLIENTES

            BillCtrl.subaccountMovementRegistry(fullCode = '130505', enterpriseId = enterpriseId, billId = billSerializer.data['id'], valueDebit = post_data["bill_sale[total_pay]"],valueCredit = 0, state = 'registered')


            # >>>>>>>>> IVA GENERADO 

            tempTaxes = models.Taxes.objects.filter(enterprise_id = enterpriseId)

            for tax in tempTaxes:

                if str(tax.id) in taxesData:

                    BillCtrl.subaccountMovementRegistry(fullCode = '240801', enterpriseId = enterpriseId, billId = billSerializer.data['id'], valueDebit = 0,valueCredit = taxesData[str(tax.id)], state = 'registered', concept= f'Impuesto a las ventas cobrado {tax.percentage} %')

            # >>>>>>>>>> MCIA NO FAB

            i = 1

            value = 0

            accountsList = {
                'ingresos': {},
                'inventarios': {},
                'costos': {},
            }

            while "bill_sale[service_bills_attributes]["+str(i)+"][service_id]" in post_data :

                service = models.Services.objects.get(id = post_data["bill_sale[service_bills_attributes]["+str(i)+"][service_id]"])
                predAccountsGroup =  models.AccountsProductGroup.objects.filter(service__id = service.id).first()
                value = 0

                for predAccount in predAccountsGroup.pred_account.all():
                    listKey = ''

                    for key in accountsList.keys():
                        if key in predAccount.movement_type.name.lower(): 
                            listKey = key
                            break

                    if listKey != '':
                        if listKey != 'ingresos':
                            value = service.average_price * float(post_data["bill_sale[service_bills_attributes]["+str(i)+"][count]"])
                        else:
                            subtotal = float(post_data["bill_sale[service_bills_attributes]["+str(i)+"][sub_total]"])
                            value = subtotal

                        if predAccount.aux_account:
                            if predAccount.aux_account.full_code in accountsList[listKey]:
                                accountsList[listKey][predAccount.aux_account.full_code] += value
                            else:
                                accountsList[listKey][predAccount.aux_account.full_code] = value
                        else:
                            if predAccount.sub_account.full_code in accountsList[listKey]:
                                accountsList[listKey][predAccount.sub_account.full_code] += value
                            else:
                                accountsList[listKey][predAccount.sub_account.full_code] = value

                i += 1 

            print(accountsList)

            # >>>>>>>>> REGISTROS CONTABLES

            for key in accountsList.keys():

                for account in accountsList[key].keys():

                    if key == 'costos':
                        BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterpriseId, billId = billSerializer.data['id'], valueDebit = accountsList[key][account], valueCredit = 0, state = 'registered')
                    else:
                        BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterpriseId, billId = billSerializer.data['id'], valueDebit = 0,valueCredit = accountsList[key][account], state = 'registered')

            

            ## >>>>>>>>> CUENTA DE INGRESOS

            #BillCtrl.subaccountMovementRegistry(fullCode = '413595', enterpriseId = enterpriseId, billId = billSerializer.data['id'], valueDebit = 0,valueCredit = float(post_data["bill_sale[subtotal]"]) - float(post_data["bill_sale[discount]"]) , state = 'registered')

            ## >>>>>>>>>> MOVIMIETO CUENTA DE INVENTARIO

            #BillCtrl.subaccountMovementRegistry(fullCode = '143501', enterpriseId = enterpriseId, billId = billSerializer.data['id'], valueDebit = 0,valueCredit = value, state = 'registered')

            ## >>>>>>>>> MOVIMIENTO CUENTA DE COSTOS

            #BillCtrl.subaccountMovementRegistry(fullCode = '613595', enterpriseId = enterpriseId, billId = billSerializer.data['id'], valueDebit = value,valueCredit = 0, state = 'registered')

            # >>>>>>>>>> RETENTIONS

            i = 1

            while 'bill_sale[retention_bills_attributes]['+str(i)+'][retention_type]' in post_data:

                try:

                    account = ''
                    concept = ''
                    value = 0

                    retention = models.Retentions.objects.get(id = post_data['bill_sale[retention_bills_attributes]['+str(i)+'][retention_id]'])

                    # >>>>>>>>> RETE FUENTE

                    if post_data['bill_sale[retention_bills_attributes]['+str(i)+'][retention_type]'] == '0':

                        account = '135515'
                        concept = RETENTION_TYPES[retention.retention_type] + ' ' + retention.short_name
                        value = post_data['bill_sale[retention_bills_attributes]['+str(i)+'][value]']
                    
                    # >>>>>>>>> RETE ICA

                    if post_data['bill_sale[retention_bills_attributes]['+str(i)+'][retention_type]'] == '1':

                        account = '135518'
                        concept = retention.short_name + ' ' + post_data['bill_sale[retention_bills_attributes]['+str(i)+'][percentaje]'] + ' x1000'
                        value = float(post_data['bill_sale[retention_bills_attributes]['+str(i)+'][value]']) 

                    # >>>>>>>>> RETE IVA

                    if post_data['bill_sale[retention_bills_attributes]['+str(i)+'][retention_type]'] == '2':

                        account = '135517'
                        concept = retention.short_name
                        value = post_data['bill_sale[retention_bills_attributes]['+str(i)+'][value]']

                    # >>>>>>>>> AUTO RENTION 

                    if post_data['bill_sale[retention_bills_attributes]['+str(i)+'][retention_type]'] == '3':

                        account = '135595'
                        concept = retention.short_name
                        value = post_data['bill_sale[retention_bills_attributes]['+str(i)+'][value]']

                    BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterpriseId, billId = billSerializer.data['id'], valueDebit = value,valueCredit = 0, state = 'pending', concept=concept)

                except Exception as e :
                    pass

                i += 1

            payFormat = models.PayFormats.objects.get(id = post_data['bill_sale[pay_format_id]']) 

            print(f'requiredEI: {requiredEI}')
            
            if requiredEI:
                bill = models.Bills.objects.get(id = billSerializer.data['id'])
                bill.is_electronic_invoice = True
                bill.save()

                if saveBill == False:
                    ApiDianCtrl.billDataGenerate(bill.id,enterprise_id)

            
            if payFormat.name == 'Contado' and saveBill == False:
                return JsonResponse({'status': 'success','message': 'Factura creada con exito', 'redirect_to': '/clients/incomes/new?client_id='+post_data["bill_sale[third_party_id]"]})

            return JsonResponse({'status': 'success','message': 'Factura creada con exito', 'redirect_to': '/billing/bill_sales'})
            
        return JsonResponse({'status': 'error', 'message': billSerializer.errors})

def deleteBillSale(request,bill_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_delete'},'saleBills'):
            return redirect('saleBills')

        now = UtilsCtrl.getTimeData()
        bill = models.Bills.objects.get(id = bill_id)

        if bill != None:
            if bill.status == 'outstanding':
                bill.status = 'canceled' 
                bill.updated_at = now
                bill.save()

                models.AccountMovements.objects.filter(bill_id = bill_id).delete()

                servicesBill = models.ServiceBills.objects.filter(bill_id = bill_id)

                for serviceBill in servicesBill:
                    StockCtrl.deleteStock(serviceId = serviceBill.service_id,billId = bill_id,warehouseId=bill.warehouse)

                return JsonResponse({'status': 'success', 'message': 'Factura anulada correctamente', 'redirect_to': '/billing/bill_sales'})

            else :
                return  JsonResponse({'status': 'error', 'message': 'Se encontraron pagos asociados a la factura seleccionada, para continuar con la anulación por favor gestionarlos directamente'})
        
        return JsonResponse({'status': 'error', 'message': 'Se ha producido un error en la anulación'})

def getBillSale(request,bill_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'},'saleBills'):
            return redirect('saleBills')

        enterprise_id = request.session['enterpriseId']

        resolutionsCodes = models.ResolutionsCodes.objects.filter(resolution_id__enterprise_id=enterprise_id) 

        consec_bill_sale = models.Consecutives.objects.filter(type_bill=4,enterprise_id = enterprise_id)

        clientsData = UtilsCtrl.getThirdsList(enterpriseId=enterprise_id, thirdType='Client')

        today = date.today()
        todayFormat = str(today.year)+'/'+str(today.month)+'/'+str(today.day)

        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)
        payFormatsSerializer = serializers.PayFormatsSerializer(payFormats, many = True)
        formatsData = []

        for temp in payFormatsSerializer.data:
            pFormat = temp
            pFormat.update({'json':json.dumps(pFormat)})
            formatsData.append(pFormat)

        sellers = models.User.objects.filter(enterprise_id = enterprise_id, rol_id__name='seller') 
        services = models.Services.objects.filter(enterprise_id = enterprise_id) 
        taxes = models.Taxes.objects.filter(enterprise_id = enterprise_id) 
        taxesSerializer = serializers.TaxesSerializer(taxes, many = True)
        taxesData = []

        for tax in taxesSerializer.data:
            tax.update({'json': json.dumps(tax)})
            taxesData.append(tax)

        listPrice = models.ListPrices.objects.filter(enterprise_id = enterprise_id)

        bill = models.Bills.objects.get(id = bill_id)
        billSerializer = serializers.BillsSerializer(bill)

        servicesBill = models.ServiceBills.objects.filter(bill_id = bill_id)
        servicesBillSerializer = serializers.ServiceBillsSerializer(servicesBill, many = True)

        retentionsBill = models.RetentionBills.objects.filter(bill_id = bill_id)
        retentionsBillSerializer = serializers.RetentionBillsSerializer(retentionsBill, many = True)

        accountMovements = models.AccountMovements.objects.filter(bill_id = bill_id)
        pendingMovements = models.AccountMovements.objects.filter(bill_id = bill_id)

        totalDebit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_debit'))
        totalCredit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_credit'))

        incomes = models.Bills.objects.filter( bill_id = bill_id) 
        isEditable = 'false' if incomes.count() > 0 else 'true'

        warehouses = models.WareHouses.objects.filter(enterprise_id = enterprise_id)
        warehousesSerializer = serializers.WarehousesSerializer(warehouses, many = True)

        return render(request,'bill_sale/edit.html',{'consec_bill_sale': consec_bill_sale[0],'clients':clientsData,'date': todayFormat, 'payFormats':formatsData,'sellers': sellers, 'services': services, 'taxes': taxesData, 'list_price': listPrice, 'bill': bill, 'bill_json': json.dumps(billSerializer.data),'services_bill_json': json.dumps(servicesBillSerializer.data), 'services_bill': servicesBill, 'retentions_bill_json': json.dumps(retentionsBillSerializer.data), 'accountMovements': accountMovements, 'pendingMovements': pendingMovements, 'totalDebit': totalDebit,'totalCredit': totalCredit, 'is_editable': isEditable, 'warehouses': warehousesSerializer.data})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_edit'},'saleBills'):
            return redirect('saleBills')
        
        post_data = request.POST
        print(post_data)

        warehouse = int(post_data["bill_sale[warehouse_id]"]) 
        now = UtilsCtrl.getTimeData()
        bill = models.Bills.objects.get(id = bill_id)
        #bill.prefix_id = post_data["bill_sale[prefix_id]"] if "bill_sale[prefix_id]" in post_data else None

        saveBill = False
        if 'save' in request.GET:
            saveBill = True

        bill.third_party_id = int(post_data["bill_sale[third_party_id]"])
        bill.address = post_data["bill_sale[address]"]
        bill.email = post_data["bill_sale[email]"]
        bill.date_bill = datetime.strptime(post_data["bill_sale[date_bill]"],'%Y-%m-%d')
        bill.pay_format_id = post_data["bill_sale[pay_format_id]"]
        bill.date_due = post_data["bill_sale[date_due]"]
        bill.seller_id = post_data["bill_sale[seller_id]"]
        bill.updated_at = now
        bill.message = post_data["bill_sale[message]"]
        bill.observation = post_data["bill_sale[observation]"]
        bill.total = post_data["bill_sale[total]"]
        bill.subtotal = post_data["bill_sale[subtotal]"]
        bill.discount = post_data["bill_sale[discount]"]
        bill.taxable_base = post_data["bill_sale[subtotal]"]
        bill.warehouse_id = warehouse 
        #bill.taxable_base = post_data["bill_sale[taxable_base]"]
        bill.save()

        i = 1

        servicesBill = models.ServiceBills.objects.filter(bill_id = bill_id)

        for temp in servicesBill:
            check = 0
            i = 1
            while 'bill_sale[service_bills_attributes]['+str(i)+'][service_id]' in post_data:
                if temp.service_id == int(post_data['bill_sale[service_bills_attributes]['+str(i)+'][service_id]']) :
                    check = 1
                    break;
                i += 1

            if check == 0:
                StockCtrl.deleteStock(serviceId = temp.service_id,billId = bill_id, warehouseId=warehouse)
                temp.delete()

        i = 1

        taxesData = {}

        while 'bill_sale[service_bills_attributes]['+str(i)+'][service_id]' in post_data:
            try:
                param = "bill_sale[service_bills_attributes]["+str(i)+"]"
                service = models.Services.objects.get(id = post_data[param+"[service_id]"])
                tax = models.Taxes.objects.get(id = post_data[param+"[tax_id]"])
                serviceBill = models.ServiceBills.objects.filter(service_id = service.id,bill_id = bill_id).first()

                if serviceBill != None:
                    serviceBill.bill_id = bill_id 
                    serviceBill.service_id = service.id
                    serviceBill.code = service.code
                    serviceBill.name = service.name
                    serviceBill.tax_id = tax.id
                    serviceBill.tax_name = tax.name 
                    serviceBill.percentage = tax.percentage 
                    serviceBill.discount = post_data[param+"[discount]"]
                    serviceBill.count = post_data[param+"[count]"]
                    serviceBill.cost_price = post_data[param+"[cost_price]"]
                    serviceBill.barcode = service.barcode 
                    serviceBill.row_id = i
                    serviceBill.updated_at = now
                    serviceBill.cost_price_tax = post_data[param+"[cost_price_tax]"]
                    serviceBill.total = post_data[param+"[total]"]
                    serviceBill.sub_total = post_data[param+"[sub_total]"]
                    serviceBill.cost_price_with_discount = post_data[param+"[cost_price_with_discount]"]
                    serviceBill.save()

                    StockCtrl.updateStock(serviceId = service.id, count = int(post_data[param+'[count]']), billId = bill_id, warehouseId=warehouse)
                else :
                    service_data = {
                        'bill': bill_id, 
                        'service': post_data[param+"[service_id]"],
                        'code': service.code,
                        'name': post_data[param+"[name]"],
                        'tax_id': tax.id,
                        'tax_name': tax.name, 
                        'percentage': tax.percentage, 
                        'discount': post_data[param+"[discount]"],
                        'count': post_data[param+"[count]"],
                        'cost_price': post_data[param+"[cost_price]"],
                        'barcode': service.barcode,
                        'row_id': i,
                        'created_at': now, 
                        'updated_at': now, 
                        'cost_price_tax': post_data[param+"[cost_price_tax]"],
                        'total': post_data[param+"[total]"],
                        'sub_total': post_data[param+"[sub_total]"],
                        'cost_price_with_discount': post_data[param+"[cost_price_with_discount]"],
                        'average_price': service.average_price,
                    }

                    if str(tax.id) in taxesData:
                        taxesData[str(tax.id)] += float(post_data[param+"[total]"]) - float(post_data[param+"[sub_total]"])
                    else:
                        taxesData[str(tax.id)] = float(post_data[param+"[total]"]) - float(post_data[param+"[sub_total]"])
                
                    serviceBillsSerializer = serializers.ServiceBillsSerializer(data = service_data)

                    if serviceBillsSerializer.is_valid():
                        serviceBillsSerializer.save()
                        StockCtrl.comesOutStock(serviceId = service.id,count = int(post_data[param+"[count]"]),billId = bill_id, warehouseId= warehouse)
                    else:
                        return JsonResponse({'status':'error','message': serviceBillsSerializer.errors})
                
            except Exception as e:
                print(e)
                pass

            i += 1

        retentionsBill = models.RetentionBills.objects.filter(bill_id = bill_id)

        # RETENTION BILLS COMPARE AND DELETE IF DOES'NT EXISTS IN POST DATA

        for temp in retentionsBill:
            onBill = 0

            i = 1

            while 'bill_sale[retention_bills_attributes]['+str(i)+'][retention_id]' in post_data:

                if int(post_data['bill_sale[retention_bills_attributes]['+str(i)+'][retention_id]']) == temp.retention_id:
                    onBill = 1
                
                i+=1
            
            if onBill == 0:
            
                # >>>>>>>>> RETE FUENTE

                if temp.retention_type == 0:
                    account = '135515'

                # >>>>>>>>> RETE ICA

                if temp.retention_type == 1:
                    account = '135518'

                # >>>>>>>>> RETE IVA

                if temp.retention_type == 2:
                    account = '135517'

                if temp.retention_type == 3:
                    account = '135595'

                models.AccountMovements.objects.filter( puc_sub_account__full_code = account, bill_id = bill_id ).delete()
                temp.delete()

        i = 1

        while 'bill_sale[retention_bills_attributes]['+str(i)+'][retention_type]' in post_data:

            try:

                param = "bill_sale[retention_bills_attributes]["+str(i)+"]"
                retentionBill = models.RetentionBills.objects.filter(bill_id = bill_id, retention_type = post_data[param + '[retention_type]']).first()
                if retentionBill != None:
                    retentionBill.percentaje = post_data[param + '[percentaje]']
                    retentionBill.value = post_data[param + '[value]']
                    retentionBill.updated_at = now
                    retentionBill.save()
                
                else :
                    retentionBill = {
                        'retention': post_data[param + '[retention_id]'],
                        'bill': bill_id,
                        'retention_type': post_data[param + '[retention_type]'],
                        'percentaje': post_data[param + '[percentaje]'],
                        'value': post_data[param + '[value]'],
                        'created_at' : now, 
                        'updated_at' : now,
                    }

                    retentionBillSerializer = serializers.RetentionBillsSerializer(data = retentionBill)

                    if retentionBillSerializer.is_valid():
                        retentionBillSerializer.save()

            except Exception as e:
                pass

            i += 1
        
        # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

        enterpriseId = request.session['enterpriseId']

        # >>>>>>>>> CLIENTES

        BillCtrl.updateAcountMovement(fullCode = '130505', enterpriseId = enterpriseId, billId = bill_id, valueDebit = post_data["bill_sale[total_pay]"],valueCredit = 0, state = 'registered')
        
        # >>>>>>>>> CLIENTES

        BillCtrl.updateAcountMovement(fullCode = '130505', enterpriseId = enterpriseId, billId = bill_id, valueDebit = post_data["bill_sale[total_pay]"],valueCredit = 0, state = 'registered')

        # >>>>>>>>> COMERCIO AL X MAYOR Y MENOR 

        BillCtrl.updateAcountMovement(fullCode = '413595', enterpriseId = enterpriseId, billId = bill_id, valueDebit = 0,valueCredit = float(post_data["bill_sale[subtotal]"]) - float(post_data["bill_sale[discount]"]) , state = 'registered')

        # >>>>>>>>> IVA GENERADO 

        tempTaxes = models.Taxes.objects.filter(enterprise_id = enterpriseId)

        accountMovements = models.AccountMovements.objects.filter(bill_id = bill_id, puc_sub_account__full_code = '240801').delete()

        for tax in tempTaxes:

            if str(tax.id) in taxesData:

                BillCtrl.subaccountMovementRegistry(fullCode = '240801', enterpriseId = enterpriseId, billId = bill_id, valueDebit = 0,valueCredit = taxesData[str(tax.id)], state = 'registered', concept= f'Impuesto a las ventas cobrado {tax.percentage} %')

        # >>>>>>>>>> MCIA NO FAB

        i = 1

        value = 0

        while "bill_sale[service_bills_attributes]["+str(i)+"][service_id]" in post_data :

            service = models.Services.objects.get(id = post_data["bill_sale[service_bills_attributes]["+str(i)+"][service_id]"])
            
            value += service.average_price * float(post_data["bill_sale[service_bills_attributes]["+str(i)+"][count]"])
            
            i += 1 

        BillCtrl.updateAcountMovement(fullCode = '143501', enterpriseId = enterpriseId, billId = bill_id, valueDebit = 0,valueCredit = value, state = 'registered')

        BillCtrl.updateAcountMovement(fullCode = '613595', enterpriseId = enterpriseId, billId = bill_id, valueDebit = value,valueCredit = 0, state = 'registered')
        
        # >>>>>>>>>> RETENTIONS

        i = 1

        while 'bill_sale[retention_bills_attributes]['+str(i)+'][retention_type]' in post_data:

            try:

                account = ''
                value = 0

                # >>>>>>>>> RETE FUENTE

                if post_data['bill_sale[retention_bills_attributes]['+str(i)+'][retention_type]'] == '0':

                    account = '135515'
                    value = post_data['bill_sale[retention_bills_attributes]['+str(i)+'][value]']
                
                # >>>>>>>>> RETE ICA

                if post_data['bill_sale[retention_bills_attributes]['+str(i)+'][retention_type]'] == '1':

                    account = '135518'
                    value = float(post_data['bill_sale[retention_bills_attributes]['+str(i)+'][value]']) 

                # >>>>>>>>> RETE IVA

                if post_data['bill_sale[retention_bills_attributes]['+str(i)+'][retention_type]'] == '2':

                    account = '135517'
                    value = post_data['bill_sale[retention_bills_attributes]['+str(i)+'][value]']

                accountMovement = models.AccountMovements.objects.filter(puc_sub_account__full_code = account, bill_id = bill_id).first()
                
                if accountMovement != None:
                    BillCtrl.updateAcountMovement(fullCode = account, enterpriseId = enterpriseId, billId = bill_id, valueDebit = value,valueCredit = 0, state = 'registered')
                else:
                    BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterpriseId, billId = bill_id, valueDebit = value,valueCredit = 0, state = 'registered')

            except Exception as e:
                pass

            i += 1

        print(f'requiredEI: {bill.is_electronic_invoice}')
            
        if bill.is_electronic_invoice :

            bill.is_electronic_invoice = True
            bill.save()

            if saveBill == False:
                ApiDianCtrl.billDataGenerate(bill.id,enterpriseId)


        return JsonResponse({'status': 'success', 'message': 'Factura actualizada con exito','redirect_to':  '/billing/bill_sales'}) 
        
def showBillSale(request,bill_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_show'},'saleBills'):
            return redirect('saleBills')

        bill = models.Bills.objects.get(id = bill_id)
        serviceBills = models.ServiceBills.objects.filter(bill_id = bill_id)
        units = 0
        for service in serviceBills:
            units += service.count
        
        tax_value = bill.total - bill.taxable_base

        accountMovements = models.AccountMovements.objects.filter(bill_id = bill_id)

        totalDebit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_debit'))
        totalCredit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_credit'))

        retentionsBill = models.RetentionBills.objects.filter(bill_id = bill_id)
        retentionData = []

        for retention in retentionsBill:
            temp = {
                'type':RETENTION_TYPES[retention.retention_type],
                'retention':retention.retention.name,
                'percentage':retention.percentaje,
                'total':retention.value,
            }

            retentionData.append(temp)

        return render(request,'bill_sale/show.html',{'bill': bill, 'serviceBills': serviceBills, 'units': units, 'tax_value': tax_value,'accountMovements': accountMovements,'totalDebit': totalDebit, 'totalCredit': totalCredit, 'retentionsBill': retentionData})
    
def indexBillInvoice(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'invoiceBills'):
            return redirect('dashboard')

        enterprise_id = request.session['enterpriseId']
        bills = models.Bills.objects.filter(enterprise_id = enterprise_id , type = 'BillInvoice').order_by('-id')
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId= enterprise_id)

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'start_date': '',
            'end_date': '',
            'start_date_due': '',
            'end_date_due': '',
            'provider_id': 0,
            'status': '',
            'bill_code': '',
        }

        if 'start_date' in request.GET:
            start_date = request.GET['start_date'] 
            bills = bills.filter(date_bill__gte = start_date)
            addedFilters += '&start_date='+start_date
            filters['start_date'] = start_date

        if 'end_date' in request.GET:
            end_date = request.GET['end_date'] 
            bills = bills.filter(date_bill__lte = end_date)
            addedFilters += '&end_date='+end_date

        if 'start_date_due' in request.GET:
            start_date_due = request.GET['start_date_due'] 
            bills = bills.filter(date_due__gte = start_date_due)
            addedFilters += '&start_date_due='+start_date_due
            filters['start_date_due'] = start_date_due

        if 'end_date_due' in request.GET:
            end_date_due = request.GET['end_date_due'] 
            bills = bills.filter(date_due__lte = end_date_due)
            addedFilters += '&end_date_due='+end_date_due
            filters['end_date_due'] = end_date_due   

        if 'provider_id' in request.GET:
            providerId = request.GET['provider_id'] 
            bills = bills.filter(third_party__id = providerId)
            addedFilters += '&provider_id='+providerId
            filters['provider_id'] = int(providerId)

        if 'status' in request.GET:
            status = request.GET['status'] 
            bills = bills.filter(status__icontains = status)
            addedFilters += '&status='+status
            filters['status'] = status 

        if 'bill_code' in request.GET:
            billCode = request.GET['bill_code'] 
            bills = bills.filter(code = billCode)
            addedFilters += '&bill_code='+billCode
            filters['bill_code'] = billCode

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

        countRows = bills.count()
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        bills = bills[minRank:maxRank]
        
        # END PAGINATION <<<<<<<<<<

        billsData = []

        for bill in bills:

            prefixBill = models.PrefixBill.objects.filter(bill_id = bill.id).first()
            billData = UtilsCtrl.getBillTypeCode(bill)
            data = {
                'id': bill.id,
                'code': billData['billCode'],
                'third_party': UtilsCtrl.getThirdName(bill.third_party), 
                'date_bill': UtilsCtrl.siimpleDateFormatter(bill.date_bill,'date'),
                'date_due': UtilsCtrl.siimpleDateFormatter(bill.date_due,'date'),
                'seller': bill.seller.name + bill.seller.last_name if bill.seller is not None else '' ,
                'total': UtilsCtrl.moneyFormatter(bill.total, countDecimals),
                'status': BILL_STATES[bill.status]
            }

            billsData.append(data)

        providers = models.ThirdParties.objects.filter(enterprise_id=enterprise_id,type__icontains='Provider')
    
        return render(request,'bill_invoice/index.html',{'bills': bills, 'billsData': billsData, 'bill_ctrl': 'active','billi_ctrl': 'active', 'status': STATUS,'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters, 'providers': providers})

def billInvoiceListExportCSV(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'invoiceBills'):
            return redirect('dashboard')

        enterprise_id = request.session['enterpriseId']
        bills = models.Bills.objects.filter(enterprise_id = enterprise_id , type = 'BillInvoice').order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'start_date': '',
            'end_date': '',
            'start_date_due': '',
            'end_date_due': '',
            'provider_id': 0,
            'status': '',
            'bill_code': '',
        }

        if 'start_date' in request.GET:
            start_date = request.GET['start_date'] 
            bills = bills.filter(date_bill__gte = start_date)
            addedFilters += '&start_date='+start_date
            filters['start_date'] = start_date

        if 'end_date' in request.GET:
            end_date = request.GET['end_date'] 
            bills = bills.filter(date_bill__lte = end_date)
            addedFilters += '&end_date='+end_date

        if 'start_date_due' in request.GET:
            start_date_due = request.GET['start_date_due'] 
            bills = bills.filter(date_due__gte = start_date_due)
            addedFilters += '&start_date_due='+start_date_due
            filters['start_date_due'] = start_date_due

        if 'end_date_due' in request.GET:
            end_date_due = request.GET['end_date_due'] 
            bills = bills.filter(date_due__lte = end_date_due)
            addedFilters += '&end_date_due='+end_date_due
            filters['end_date_due'] = end_date_due   

        if 'provider_id' in request.GET:
            providerId = request.GET['provider_id'] 
            bills = bills.filter(third_party__id = providerId)
            addedFilters += '&provider_id='+providerId
            filters['provider_id'] = int(providerId)

        if 'status' in request.GET:
            status = request.GET['status'] 
            bills = bills.filter(status__icontains = status)
            addedFilters += '&status='+status
            filters['status'] = status 

        if 'bill_code' in request.GET:
            billCode = request.GET['bill_code'] 
            bills = bills.filter(code = billCode)
            addedFilters += '&bill_code='+billCode
            filters['bill_code'] = billCode

        # END FILTERS <<<<<<<<<

        columns = [
            'id',
            'Prefijo',
            'Código',
            'Proveedor',
            'Fecha Factura',
            'Fecha de Pago',
            'Total',
            'Estado',
            'Fecha creación',
            'Fecha Actualizada'
        ] 
        rows = []

        for bill in bills:
            prefixBill = models.PrefixBill.objects.filter(bill_id = bill.id).first()
            if prefixBill != None:
                prefix = prefixBill.prefix
            else:
                prefix = ''
            rows.append([
                bill.id,
                prefix,
                bill.code,
                bill.third_party.business_name,
                "{0:%Y-%m-%d %H:%M}".format(bill.date_bill),
                "{0:%Y-%m-%d %H:%M}".format(bill.date_due),
                bill.total,
                bill.status,
                "{0:%Y-%m-%d %H:%M}".format(bill.created_at),
                "{0:%Y-%m-%d %H:%M}".format(bill.updated_at)
            ])

        response = BillCtrl.exportExcel(title = 'invoicebills', columns = columns, rows = rows)

        return response

def newBillInvoice(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'},'invoiceBills'):
            return redirect('invoiceBills')

        enterprise_id = request.session['enterpriseId']

        resolutionsCodes = models.ResolutionsCodes.objects.filter(resolution_id__enterprise_id=enterprise_id)
        resolutionsCodesSerializer = serializers.ResolutionsCodesSerializer(resolutionsCodes, many= True)

        consec_bill_invoice = models.Consecutives.objects.filter(type_bill=6,enterprise_id = enterprise_id)
        consecutiveBillinvoiceSerializer = serializers.ConsecutivesSerializer(consec_bill_invoice,many = True)

        today = date.today()
        todayFormat = str(today.year)+'/'+str(today.month)+'/'+str(today.day)

        providers = models.ThirdParties.objects.filter(enterprise_id=enterprise_id,type__icontains='Provider')
        providersSerializer = serializers.ThirdPartiesSerializer(providers, many=True)
        providerData = UtilsCtrl.getThirdsList(enterpriseId=enterprise_id, thirdType='Provider')

        #providerData = []

        #for temp in providersSerializer.data:
        #    provider = temp 
        #    provider.update({'json':json.dumps(provider)})
        #    providerData.append(provider)

        sellers = models.User.objects.filter(enterprise_id = enterprise_id,rol_id__name='seller')
        sellersSerializer = serializers.UsersSerializer(sellers, many=True)

        services = models.Services.objects.filter(enterprise_id = enterprise_id).exclude(status = 'disabled')
        servicesSerializer = serializers.ServicesSerializer(services, many=True)

        serviceData = []

        for temp in servicesSerializer.data:
            service = temp
            service.update({'json':json.dumps(service)})

            pricesList = models.ListPriceValues.objects.filter(service_id = temp['id'])
            pricesListSerializer = serializers.ListPriceValuesSerializer(pricesList,many=True)

            service.update({'list_price_json':json.dumps(pricesListSerializer.data)})
            serviceData.append(service)

        taxes = models.Taxes.objects.filter(enterprise_id = enterprise_id)
        taxesSerializer = serializers.TaxesSerializer(taxes, many=True)

        taxData = []

        for temp in taxesSerializer.data:
            tax = temp
            tax.update({'json':json.dumps(tax)})
            taxData.append(tax)

        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)
        payFormatsSerializer = serializers.PayFormatsSerializer(payFormats, many = True)
        formatsData = []

        for temp in payFormatsSerializer.data:
            pFormat = temp
            pFormat.update({'json':json.dumps(pFormat)})
            formatsData.append(pFormat)

        # >>>>>>>>>> PROVIDERS HELPER <<<<<<<<<

        documentTypes = TYPE_DOCUMENT
        regimen = models.Regimen.objects.filter(enterprise_id = enterprise_id)
        regimenSerializer = serializers.RegimenSerializer(regimen, many = True)
        retentionAgent = RETENTION_AGENT
        listPrices = models.ListPrices.objects.filter(enterprise_id = enterprise_id)
        listPricesSerializer = serializers.ListPricesSerializer(listPrices, many=True)
        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)
        payFormatsSerializer = serializers.PayFormatsSerializer(payFormats, many = True)
        userRols = models.Rols.objects.filter(enterprise_id = enterprise_id)
        userRolsSerializer = serializers.RolsSerializer(userRols, many = True)
        warehouses = models.WareHouses.objects.filter(enterprise_id = enterprise_id)
        warehousesSerializer = serializers.WarehousesSerializer(warehouses, many = True)

        if 'bill_id_to_clone' in request.GET:
            bill_id = request.GET['bill_id_to_clone']
            bill = models.Bills.objects.get(id = bill_id)
            billSerializer = serializers.BillsSerializer(bill)

            servicesBill = models.ServiceBills.objects.filter(bill_id = bill_id)
            servicesBillSerializer = serializers.ServiceBillsSerializer(servicesBill, many = True)

            consec_bill_invoice = consec_bill_invoice[0]

            if bill.prefix_id:
                consec_bill_invoice = models.ResolutionsCodes.objects.get(id = bill.prefix_id)

            return render(request,'bill_invoice/new.html',{'resolutionsCodes': resolutionsCodesSerializer.data,'consec_bill_invoice': consec_bill_invoice,'date':todayFormat,'providers': providerData,'statusList':STATUS,'sellers': sellersSerializer.data,'services': serviceData,'taxes':taxData, 'payFormats': formatsData, 'bill': bill, 'bill_json': json.dumps(billSerializer.data), 'serviceBills':  servicesBill, 'service_bills_json': json.dumps(servicesBillSerializer.data),'documentTypes': documentTypes, 'regimenList': regimenSerializer.data, 'retentionAgent': retentionAgent,'listPrices': listPricesSerializer.data,'payFormats': formatsData, 'userRols': userRolsSerializer.data,'warehouses': warehousesSerializer.data})

        if 'received_document' in request.GET:
            received_document = request.GET['received_document']
            return render(request,'bill_invoice/new.html',{'resolutionsCodes': resolutionsCodesSerializer.data,'consec_bill_invoice': consecutiveBillinvoiceSerializer.data[0],'date':todayFormat,'providers': providerData,'statusList':STATUS,'sellers': sellersSerializer.data,'services': serviceData,'taxes':taxData, 'payFormats': formatsData,'documentTypes': documentTypes, 'regimenList': regimenSerializer.data, 'retentionAgent': retentionAgent,'listPrices': listPricesSerializer.data,'userRols': userRolsSerializer.data,'warehouses': warehousesSerializer.data, 'received_document': received_document})

        return render(request,'bill_invoice/new.html',{'resolutionsCodes': resolutionsCodesSerializer.data,'consec_bill_invoice': consecutiveBillinvoiceSerializer.data[0],'date':todayFormat,'providers': providerData,'statusList':STATUS,'sellers': sellersSerializer.data,'services': serviceData,'taxes':taxData, 'payFormats': formatsData,'documentTypes': documentTypes, 'regimenList': regimenSerializer.data, 'retentionAgent': retentionAgent,'listPrices': listPricesSerializer.data,'userRols': userRolsSerializer.data,'warehouses': warehousesSerializer.data})

    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'},'invoiceBills'):
            return redirect('invoiceBills')

        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        now = UtilsCtrl.getTimeData()


        # duplicate prefix validation

        billsTemp = models.Bills.objects.filter(third_party_id = post_data["bill_invoice[third_party_id]"], code = post_data["bill_invoice[code]"].strip(),type = 'BillInvoice')

        if billsTemp.count() > 0:
            for billTemp in billsTemp:
                prefix = models.PrefixBill.objects.filter(bill_id = billTemp.id).first()
                if prefix != None:
                    if prefix.prefix == post_data["bill_invoice[prefix]"].upper().strip():
                        return JsonResponse({'status': 'error', 'message': 'Ya se encuentra una factura registrada con el código ' + post_data["bill_invoice[prefix]"].upper().strip() + ' ' +  post_data["bill_invoice[code]"] + ' para el proveedor seleccionado'})

        warehouse = int(post_data["bill_invoice[warehouse_id]"])

        bill = {
            "code": post_data["bill_invoice[code]"].strip(),
            "code_auto": 0,
            "third_party": post_data["bill_invoice[third_party_id]"],
            "date_bill": datetime.strptime(post_data["bill_invoice[date_bill]"],'%Y-%m-%d'),
            "pay_format_id": post_data["bill_invoice[pay_format_id]"],
            "date_due": post_data["bill_invoice[date_due]"], 
            "message": post_data["bill_invoice[message]"], 
            "observation": post_data["bill_invoice[observation]"], 
            "subtotal": post_data["bill_invoice[subtotal]"], 
            "discount": post_data["bill_invoice[discount]"], 
            "total": post_data["bill_invoice[total]"], 
            "taxable_base": float(post_data["bill_invoice[total]"]) - float(float(post_data["bill_invoice[total_taxes]"])), 
            "total_pay": 0, 
            "type" : "BillInvoice",
            "created_at": now,
            "updated_at": now,
            "enterprise_id": enterprise_id,
            "status":"outstanding", 
            "warehouse": warehouse, 
        }

        billSerializer = serializers.BillsSerializer(data = bill)

        if billSerializer.is_valid():
            billSerializer.save()

            consec_bill_invoice = models.Consecutives.objects.filter(type_bill=6,enterprise_id = enterprise_id)
            consec = consec_bill_invoice[0]
            consec.current_number += 1
            consec.save()

            if 'id' in billSerializer.data:

                i = 1

                while 'service['+str(i)+'][select_services]' in post_data:

                    try:

                        service = models.Services.objects.get(id = post_data['service['+str(i)+'][select_services]'])
                        stock = models.Stocks.objects.filter(service_id = service.id, warehouse= warehouse).first()
                        tax = models.Taxes.objects.get(id = post_data['service['+str(i)+'][tax_id]'])
                        serviceBill = {
                            'bill':billSerializer.data['id'],
                            "code": service.code, 
                            "service": service.id, 
                            "tax_id": tax.id, 
                            "discount": post_data['service['+str(i)+'][discount_service]'], 
                            "count": post_data['service['+str(i)+'][count_service]'], 
                            "cost_price_tax": post_data['service['+str(i)+'][price_tax]'], 
                            "cost_price": post_data['service['+str(i)+'][price]'],
                            "total": post_data['service['+str(i)+'][total_price]'],
                            'name': service.name,
                            'tax_name': tax.name, 
                            'percentage': tax.percentage, 
                            'barcode': service.barcode,
                            'row_id': i,
                            'created_at': now, 
                            'updated_at': now,
                            'last_average_price': service.average_price,
                            'last_stock': stock.count if stock != None else 0,
                        }

                        serviceSerializer = serializers.ServiceBillsSerializer(data = serviceBill)

                        if serviceSerializer.is_valid():
                            serviceSerializer.save()
                            resUpdate = ServicesCtrl.updateAveragePrice(serviceId = service.id,count = post_data['service['+str(i)+'][count_service]'],costPrice = post_data['service['+str(i)+'][price]'], bill = billSerializer.data['id'])
                            if resUpdate:
                                StockCtrl.enterStock(serviceId = service.id, count = int(post_data['service['+str(i)+'][count_service]']), billId = billSerializer.data['id'], warehouseId = warehouse)

                    except Exception as e:
                        pass
                    
                    i += 1

                prefix = {
                    'bill' : billSerializer.data['id'], 
                    'type' : "BillInvoice",
                    'prefix' : post_data["bill_invoice[prefix]"].upper().strip(),
                    'created_at' : now, 
                    'updated_at' : now,
                }

                prefixSerializer = serializers.PrefixBillSerializer(data = prefix)

                if prefixSerializer.is_valid():
                    prefixSerializer.save()

                    i = 1

                    while 'bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]' in post_data:

                        try:

                            retentionBill = {
                                'retention': post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_id]'],
                                'bill': billSerializer.data['id'],
                                'retention_type': post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]'],
                                'percentaje': post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][percentaje]'],
                                'value': post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][value]'],
                                'created_at' : now, 
                                'updated_at' : now,
                            }

                            retentionBillSerializer = serializers.RetentionBillsSerializer(data = retentionBill)

                            if retentionBillSerializer.is_valid():
                                retentionBillSerializer.save()

                        except Exception as e:
                            pass

                        i += 1

                else :
                    print(prefixSerializer.errors)

            # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

            # >>>>>>>>> MCIA NO FAB

            BillCtrl.subaccountMovementRegistry(fullCode='143501',enterpriseId=enterprise_id,valueDebit=float(post_data['bill_invoice[subtotal]']) - float(post_data['bill_invoice[discount]']),valueCredit=0,billId=billSerializer.data['id'],state='registered')

            # >>>>>>>>> IVA DESCONTABLE

            BillCtrl.subaccountMovementRegistry(fullCode='240801',enterpriseId=enterprise_id,valueDebit=float(post_data['bill_invoice[total_taxes]']),valueCredit=0,billId=billSerializer.data['id'],state='registered')
            
            # >>>>>>>>> PROVEEDORES

            BillCtrl.subaccountMovementRegistry(fullCode='220501',enterpriseId=enterprise_id,valueDebit=0,valueCredit=float(post_data['bill_invoice[total_pay]']),billId=billSerializer.data['id'],state='registered')

            # >>>>>>>>> RETENCIONES

            i = 1

            while 'bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]' in post_data:

                try:

                    account = ''
                    concept = ''
                    value = 0

                    retention = models.Retentions.objects.get(id = post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_id]'])

                    # >>>>>>>>> RETE FUENTE

                    if post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]'] == '0':

                        account = '236540'
                        concept = RETENTION_TYPES[retention.retention_type] + ' ' + retention.short_name
                        value = post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][value]']
                    
                    # >>>>>>>>> RETE ICA

                    if post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]'] == '1':

                        account = '236801'
                        concept = retention.short_name + ' ' + post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][percentaje]'] + ' x1000'
                        value = post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][value]']

                    # >>>>>>>>> RETE IVA

                    if post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]'] == '2':

                        account = '236701'
                        concept = retention.short_name
                        value = post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][value]']

                    BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterprise_id, billId = billSerializer.data['id'], valueDebit = 0,valueCredit = value, state = 'registered', concept= concept)

                except Exception as e:
                    pass

                i += 1

            return JsonResponse({'status': 'success', 'message': 'Factura creada con exito','redirect_to': '/billing/bill_invoices'})

        return JsonResponse({'status': 'error','message': billSerializer.errors})

def getBillInvoice(request, bill_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'},'invoiceBills'):
            return redirect('invoiceBills')

        enterprise_id = request.session['enterpriseId']

        resolutionsCodes = models.ResolutionsCodes.objects.filter(resolution_id__enterprise_id=enterprise_id)
        resolutionsCodesSerializer = serializers.ResolutionsCodesSerializer(resolutionsCodes, many= True)

        providers = models.ThirdParties.objects.filter(enterprise_id=enterprise_id,type__icontains='Provider')
        providersSerializer = serializers.ThirdPartiesSerializer(providers, many=True)

        providerData = []
        providerData = UtilsCtrl.getThirdsList(enterpriseId=enterprise_id, thirdType='Provider')

        #for temp in providersSerializer.data:
        #    provider = temp 
        #    provider.update({'json':json.dumps(provider)})
        #    providerData.append(provider)

        services = models.Services.objects.filter(enterprise_id = enterprise_id ) 
        servicesSerializer = serializers.ServicesSerializer(services, many=True)

        serviceData = []

        for temp in servicesSerializer.data:
            service = temp 
            service.update({'json':json.dumps(service)})
        
            pricesList = models.ListPriceValues.objects.filter(service_id = temp['id'])
            pricesListSerializer = serializers.ListPriceValuesSerializer(pricesList,many=True)

            service.update({'list_price_json':json.dumps(pricesListSerializer.data)})
            serviceData.append(service)

        taxes = models.Taxes.objects.filter(enterprise_id = enterprise_id) 
        taxesSerializer = serializers.TaxesSerializer(taxes, many=True)

        taxData = []

        for temp in taxesSerializer.data:
            tax = temp 
            tax.update({'json':json.dumps(tax)})
            taxData.append(tax)
        
        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)
        payFormatsSerializer = serializers.PayFormatsSerializer(payFormats, many = True)
        formatsData = []

        for temp in payFormatsSerializer.data:
            pFormat = temp
            pFormat.update({'json':json.dumps(pFormat)})
            formatsData.append(pFormat)
        
        bill = models.Bills.objects.get(id = bill_id)
        billSerializer = serializers.BillsSerializer(bill)
        billJson = json.dumps(billSerializer.data)
        serviceBills = models.ServiceBills.objects.filter(bill_id = bill_id)
        serviceBillsSerializer = serializers.ServiceBillsSerializer(serviceBills, many = True)
        serviceBillsJson = json.dumps(serviceBillsSerializer.data)
        billRetentions = models.RetentionBills.objects.filter(bill_id = bill_id)
        billRetentionsSerializer = serializers.RetentionBillsSerializer(billRetentions, many = True)
        warehouses = models.WareHouses.objects.filter(enterprise_id = enterprise_id)
        warehousesSerializer = serializers.WarehousesSerializer(warehouses, many = True)

        billRetentionsJson = json.dumps(billRetentionsSerializer.data)

        units = 0
        for service in serviceBills:
            units += service.count
        
        prefix = models.PrefixBill.objects.filter(bill_id = bill_id)
        prefixSerializer = serializers.PrefixBillSerializer(prefix[0])

        servicesBill = models.ServiceBills.objects.filter(bill_id = bill_id)
        servicesBillSerializer = serializers.ServiceBillsSerializer(servicesBill, many = True)

        retentionsBill = models.RetentionBills.objects.filter(bill_id = bill_id)
        retentionsBillSerializer = serializers.RetentionBillsSerializer(retentionsBill, many = True)

        accountMovements = models.AccountMovements.objects.filter(bill_id = bill_id)
        pendingMovements = models.AccountMovements.objects.filter(bill_id = bill_id)

        totalDebit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_debit'))
        totalCredit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_credit'))

        incomes = models.Bills.objects.filter( bill_id = bill_id) 
        isEditable = False if incomes.count() > 0 else True

        return render(request,'bill_invoice/edit.html',{'resolutionsCodes': resolutionsCodesSerializer.data,'providers': providerData,'statusList':STATUS,'services': serviceData,'taxes':taxData, 'payFormats': formatsData, 'bill': bill, 'serviceBills': serviceBills, 'bill_json': billJson, 'service_bills_json': serviceBillsJson, 'units': units, 'prefix': prefixSerializer.data['prefix'],'bill_retentions_json': billRetentionsJson, 'accountMovements': accountMovements, 'pendingMovements': pendingMovements, 'totalDebit': totalDebit,'totalCredit': totalCredit, 'is_editable': isEditable, 'warehouses': warehouses})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_edit'},'invoiceBills'):
            return redirect('invoiceBills')

        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        print('>>>>>>>>> POST DATA UPDATE INVOICE <<<<<<<<<')
        print(post_data)
        now = UtilsCtrl.getTimeData()
        
        # duplicate prefix validation

        billsTemp = models.Bills.objects.filter(third_party_id = post_data["bill_invoice[third_party_id]"], code = post_data["bill_invoice[code]"].strip(), type = 'BillInvoice').exclude(id = bill_id)

        if billsTemp.count() > 0:
            for billTemp in billsTemp:
                prefix = models.PrefixBill.objects.filter(bill_id = billTemp.id).first()
                if prefix != None:
                    if prefix.prefix == post_data["bill_invoice[prefix]"].upper().strip():
                        return JsonResponse({'status': 'error', 'message': 'Ya se encuentra una factura registrada con el código ' + post_data["bill_invoice[prefix]"].upper().strip() + ' ' +  post_data["bill_invoice[code]"] + ' para el proveedor seleccionado'})

        warehouse = int(post_data["bill_invoice[warehouse_id]"]) 

        bill = models.Bills.objects.get(id = bill_id) 

        bill.code = post_data["bill_invoice[code]"].strip() 
        bill.code_auto = 0 
        bill.third_party = models.ThirdParties.objects.get(id = post_data["bill_invoice[third_party_id]"])  
        bill.date_bill = datetime.strptime(post_data["bill_invoice[date_bill]"],'%Y-%m-%d') 
        bill.pay_format_id = post_data["bill_invoice[pay_format_id]"] 
        bill.date_due = post_data["bill_invoice[date_due]"] 
        bill.message = post_data["bill_invoice[message]"] 
        bill.observation = post_data["bill_invoice[observation]"] 
        bill.subtotal = post_data["bill_invoice[subtotal]"] 
        bill.discount = post_data["bill_invoice[discount]"] 
        bill.total =  post_data["bill_invoice[total]"] 
        bill.warehouse_id = warehouse 
        bill.taxable_base = float(post_data["bill_invoice[total]"]) - float(float(post_data["bill_invoice[total_taxes]"]))
        bill.updated_at = now
        bill.save()

        i = 1

        servicesBill = models.ServiceBills.objects.filter(bill_id = bill_id)

        for temp in servicesBill:
            check = 0
            while 'service['+str(i)+'][select_services]' in post_data:
                if temp.service_id == int(post_data['service['+str(i)+'][select_services]']) :
                    check = 1
                    break;
                i += 1
            
            if check == 0:
                ServicesCtrl.reverseAveragePrice(serviceId = temp.service_id, bill = bill_id)
                StockCtrl.deleteStock(serviceId = temp.service_id,billId = bill_id, warehouseId= warehouse)
                temp.delete()
        
        i = 1

        while 'service['+str(i)+'][select_services]' in post_data:
            try:

                service = models.Services.objects.get(id = post_data['service['+str(i)+'][select_services]'])
                tax = models.Taxes.objects.get(id = post_data['service['+str(i)+'][tax_id]'])
                serviceBill = models.ServiceBills.objects.filter(service_id = service.id,bill_id = bill_id).first()

                if serviceBill != None:
                    print('######### Service Bill on bill invoice editing #########')
                    print(serializers.ServiceBillsSerializer(serviceBill).data)
                    serviceBill.bill_id = bill_id
                    serviceBill.code = service.code 
                    serviceBill.service_id = service.id 
                    serviceBill.tax_id = tax.id 
                    serviceBill.discount = post_data['service['+str(i)+'][discount_service]'] 
                    serviceBill.count = post_data['service['+str(i)+'][count_service]'] 
                    serviceBill.cost_price_tax = post_data['service['+str(i)+'][price_tax]'] 
                    serviceBill.cost_price = post_data['service['+str(i)+'][price]']
                    serviceBill.total = post_data['service['+str(i)+'][total_price]']
                    serviceBill.name = service.name
                    serviceBill.tax_name = tax.name 
                    serviceBill.percentage = tax.percentage 
                    serviceBill.barcode = service.barcode
                    serviceBill.row_id = i
                    serviceBill.updated_at = now
                    serviceBill.save()
                    ServicesCtrl.updateAveragePrice(serviceId = serviceBill.service_id, count = serviceBill.count, costPrice = serviceBill.cost_price, bill = bill_id)
                    StockCtrl.updateStock(serviceId = service.id, count = int(post_data['service['+str(i)+'][count_service]']), billId = bill_id, warehouseId= warehouse)
                else :
                    stock = models.Stocks.objects.filter(service_id = service.id, warehouse= warehouse).first()
                    tax = models.Taxes.objects.get(id = post_data['service['+str(i)+'][tax_id]'])
                    serviceBill = {
                        'bill': bill.id,
                        "code": service.code, 
                        "service": service.id, 
                        "tax_id": tax.id, 
                        "discount": post_data['service['+str(i)+'][discount_service]'], 
                        "count": post_data['service['+str(i)+'][count_service]'], 
                        "cost_price_tax": post_data['service['+str(i)+'][price_tax]'], 
                        "cost_price": post_data['service['+str(i)+'][price]'],
                        "total": post_data['service['+str(i)+'][total_price]'],
                        'name': service.name,
                        'tax_name': tax.name, 
                        'percentage': tax.percentage, 
                        'barcode': service.barcode,
                        'row_id': i,
                        'created_at': now, 
                        'updated_at': now,
                        'last_average_price': service.average_price,
                        'last_stock': stock.count if stock != None else 0,
                    }

                    serviceSerializer = serializers.ServiceBillsSerializer(data= serviceBill)

                    if serviceSerializer.is_valid():
                        serviceSerializer.save()
                        resUpdate = ServicesCtrl.updateAveragePrice(serviceId = service.id,count = post_data['service['+str(i)+'][count_service]'],costPrice = post_data['service['+str(i)+'][price]'], bill = bill.id)
                        if resUpdate:
                            StockCtrl.enterStock(serviceId = service.id, count = int(post_data['service['+str(i)+'][count_service]']), billId = bill.id, warehouseId = warehouse)

            except Exception as e:
                print(f' !!Exception !! {e}')
                pass
                    
            i += 1

        prefix = models.PrefixBill.objects.get(bill_id = bill_id)
        prefix.prefix = post_data["bill_invoice[prefix]"].upper().strip()
        prefix.updated_at = now
        prefix.save()

        retentionsBill = models.RetentionBills.objects.filter(bill_id = bill_id)

        # RETENTION BILLS COMPARE AND DELETE IF DOES'NT EXISTS IN POST DATA

        for temp in retentionsBill:
            onBill = 0

            i = 1

            while 'bill_invoice[retention_bills_attributes]['+str(i)+'][retention_id]' in post_data:

                if int(post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_id]']) == temp.retention_id:
                    onBill = 1
                
                i+=1
            
            if onBill == 0:
            
                # >>>>>>>>> RETE FUENTE

                if temp.retention_type == 0:
                    account = '236540'

                # >>>>>>>>> RETE ICA

                if temp.retention_type == 1:
                    account = '236801'

                # >>>>>>>>> RETE IVA

                if temp.retention_type == 2:
                    account = '236701'
                
                models.AccountMovements.objects.filter( puc_sub_account__full_code = account, bill_id = bill_id ).delete()
                temp.delete()
            
        i = 1

        while 'bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]' in post_data:

            try:

                retentionBill = models.RetentionBills.objects.filter(bill_id = bill_id, retention_type = post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]']).first()
                
                if retentionBill != None:
                    retentionBill.percentaje = post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][percentaje]']
                    retentionBill.value = post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][value]']
                    retentionBill.updated_at = now
                    retentionBill.save()
                else :
                    retentionBill = {
                        'retention': post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_id]'],
                        'bill': bill_id,
                        'retention_type': post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]'],
                        'percentaje': post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][percentaje]'],
                        'value': post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][value]'],
                        'created_at' : now, 
                        'updated_at' : now,
                    }

                    retentionBillSerializer = serializers.RetentionBillsSerializer(data = retentionBill)

                    if retentionBillSerializer.is_valid():
                        retentionBillSerializer.save()

            except Exception as e:
                pass

            i += 1
            
        # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

        # >>>>>>>>> MCIA NO FAB

        BillCtrl.updateAcountMovement(fullCode='143501',enterpriseId=enterprise_id,valueDebit=float(post_data['bill_invoice[subtotal]']) - float(post_data['bill_invoice[discount]']),valueCredit=0,billId=bill_id,state='registered')

        # >>>>>>>>> IVA DESCONTABLE

        BillCtrl.updateAcountMovement(fullCode='240801',enterpriseId=enterprise_id,valueDebit=float(post_data['bill_invoice[total_taxes]']),valueCredit=0,billId=bill_id,state='registered')
            
        # >>>>>>>>> PROVEEDORES

        BillCtrl.updateAcountMovement(fullCode='220501',enterpriseId=enterprise_id,valueDebit=0,valueCredit=float(post_data['bill_invoice[total_pay]']),billId=bill_id,state='registered')

        # >>>>>>>>> RETENCIONES

        i = 1

        while 'bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]' in post_data:

            try:

                account = ''
                value = 0

                # >>>>>>>>> RETE FUENTE

                if post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]'] == '0':

                    account = '236540'
                    value = post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][value]']
                    
                # >>>>>>>>> RETE ICA

                if post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]'] == '1':

                    account = '236801'
                    value = post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][value]'] 

                # >>>>>>>>> RETE IVA

                if post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][retention_type]'] == '2':

                    account = '236701'
                    value = post_data['bill_invoice[retention_bills_attributes]['+str(i)+'][value]']

                accountMovement = models.AccountMovements.objects.filter(puc_sub_account__full_code = account, bill_id = bill_id).first()

                if accountMovement != None:
                    BillCtrl.updateAcountMovement(fullCode = account, enterpriseId = enterprise_id, billId = bill_id, valueDebit = 0,valueCredit = value, state = 'registered')
                else:
                    BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterprise_id, billId = bill_id, valueDebit = 0,valueCredit = value, state = 'registered')
                
            except Exception as e :
                pass

            i += 1

        return JsonResponse({'status':'success', 'message':'Factura actualizada con exito','redirect_to':'/billing/bill_invoices'})                    

def deleteBillInvoice(request, bill_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_delete'},'invoiceBills'):
            return redirect('invoiceBills')

        now = UtilsCtrl.getTimeData()
        bill = models.Bills.objects.get(id = bill_id)

        if bill != None:
            if bill.status == 'outstanding':
                bill.status = 'canceled' 
                bill.updated_at = now
                bill.save()

                models.AccountMovements.objects.filter(bill_id = bill_id).delete()

                servicesBill = models.ServiceBills.objects.filter(bill_id = bill_id)

                for serviceBill in servicesBill:
                    StockCtrl.deleteStock(serviceId = serviceBill.service_id,billId = bill_id, warehouseId= bill.warehouse)

                return JsonResponse({'status': 'success', 'message': 'Factura anulada correctamente', 'redirect_to': '/billing/bill_sales'})

            else :
                return  JsonResponse({'status': 'error', 'message': 'Se encontraron pagos asociados a la factura seleccionada, para continuar con la anulación por favor gestionarlos directamente'})

        return JsonResponse({'status': 'error', 'message': 'Se ha producido un error en la anulación'})

        #serviceBills = models.ServiceBills.objects.filter(bill_id = bill_id)
        #serviceBills.delete()
        #bill = models.Bills.objects.get(id = bill_id )
        #bill.delete()

        #return redirect('/billing/bill_invoices')

def showBillInvoice(request, bill_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_show'},'invoiceBills'):
            return redirect('invoiceBills')

        bill = models.Bills.objects.get(id = bill_id)
        serviceBills = models.ServiceBills.objects.filter(bill_id = bill_id)
        payFormat = models.PayFormats.objects.get(id = bill.pay_format_id)
        units = 0
        prefixBill = models.PrefixBill.objects.filter(bill_id = bill.id).first()
        if prefixBill != None:
            prefix = prefixBill.prefix
        else:
            prefix = ''
        for service in serviceBills:
            units += service.count
        billData = serializers.BillsSerializer(bill).data
        tax = 0
        billData.update({'tax': tax})

        accountMovements = models.AccountMovements.objects.filter(bill_id = bill_id)
        pendingMovements = models.AccountMovements.objects.filter(bill_id = bill_id)

        totalDebit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_debit'))
        totalCredit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_credit'))

        retentionsBill = models.RetentionBills.objects.filter(bill_id = bill_id)
        retentionData = []

        for retention in retentionsBill:
            temp = {
                'type':RETENTION_TYPES[retention.retention_type],
                'retention':retention.retention.name,
                'percentage':retention.percentaje,
                'total':retention.value,
            }

            retentionData.append(temp)
        
        return render(request,'bill_invoice/show.html',{'bill': billData,'services': serviceBills, 'units': units, 'pay_format': payFormat, 'prefix': prefix,'accountMovements': accountMovements, 'totalDebit': totalDebit, 'totalCredit': totalCredit,'retentionsBill': retentionData})

def showBillQuotation(request,billId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')
    
    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        bill = models.Bills.objects.get(id = billId)
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId= enterpriseId)

        clientName = UtilsCtrl.getThirdName(third = bill.third_party)
        billServices = models.ServiceBills.objects.filter(bill_id = billId)

        billServicesData = []

        units = 0
        taxes = 0
        discount = 0

        for billService in billServices:
            billServicesData.append({
                'name': billService.barcode + ' || ' + billService.name,
                'tax_name': billService.tax_name,
                'discount': str(billService.discount) + ' %',
                'count': int(billService.count),
                'cost_price': UtilsCtrl.moneyFormatter(billService.cost_price, countDecimals),
                'cost_price_tax': UtilsCtrl.moneyFormatter(billService.cost_price_tax, countDecimals),
                'total': UtilsCtrl.moneyFormatter(billService.total, countDecimals),
            })

            units += billService.count
            taxes += (billService.cost_price_tax - billService.cost_price) * billService.count
            discount += (billService.cost_price_tax * discount / 100) * billService.count

        billData = {
            'id': bill.id,
            'prefix': 'CO',
            'code': bill.code,
            'third': clientName,
            'date_bill': "{0:%Y-%m-%d}".format(bill.date_bill),
            'address': bill.third_party.address,
            'date_due': "{0:%Y-%m-%d}".format(bill.date_due),
            'email': bill.third_party.email,
            'units': int(units),
            'count_services': len(billServices),
            'observation': bill.observation,
            'message': bill.message,
            'subtotal': UtilsCtrl.moneyFormatter(bill.subtotal, countDecimals),
            'taxes': UtilsCtrl.moneyFormatter(taxes, countDecimals),
            'discount': UtilsCtrl.moneyFormatter(discount, countDecimals),
            'total': UtilsCtrl.moneyFormatter(bill.total, countDecimals),
        }

        return render(request,'bill_quotation/show.html',{'sreferral_ctrl': 'active', 'bill': billData, 'serviceBills': billServicesData})

def indexBillOrder(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')
    
    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'orderBills'):
            return redirect('dashboard')

        bills = models.Bills.objects.filter(enterprise_id = request.session['enterpriseId'], type = 'BillOrder').order_by('-code')
    
        return render(request,'bill_order/index.html',{'bills': bills, 'bill_ctrl': 'active','billo_ctrl': 'active', 'status': STATUS})

def newBillOrder(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access','on_create'},'orderBills'):
            return redirect('orderBills')

        enterprise_id = request.session['enterpriseId']
        resolutionsCodes = models.ResolutionsCodes.objects.filter(resolution_id__enterprise_id=enterprise_id) 

        consec_bill_order = models.Consecutives.objects.filter(type_bill=7,enterprise_id = enterprise_id)

        clients = models.ThirdParties.objects.filter(enterprise_id=enterprise_id,type__icontains='Client')
        clientsSerializer = serializers.ThirdPartiesSerializer(clients, many=True)
        clientsData = []

        for temp in clientsSerializer.data:
            client = temp     
            client.update({'json':json.dumps(client)})
            clientsData.append(client)
            
        today = date.today()
        todayFormat = str(today.year)+'/'+str(today.month)+'/'+str(today.day)

        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)
        payFormatsSerializer = serializers.PayFormatsSerializer(payFormats, many = True)
        formatsData = []

        for temp in payFormatsSerializer.data:
            pFormat = temp
            pFormat.update({'json':json.dumps(pFormat)})
            formatsData.append(pFormat)

        sellers = models.User.objects.filter(enterprise_id = enterprise_id, rol_id__name='seller') 
        services = models.Services.objects.filter(enterprise_id = enterprise_id) 
        taxes = models.Taxes.objects.filter(enterprise_id = enterprise_id) 
        listPrice = models.ListPrices.objects.filter(enterprise_id = enterprise_id)

        if 'bill_id_to_clone' in request.GET:
            bill_id = request.GET['bill_id_to_clone']
            bill = models.Bills.objects.get(id = bill_id)
            billSerializer = serializers.BillsSerializer(bill)

            servicesBill = models.ServiceBills.objects.filter(bill_id = bill_id)
            servicesBillSerializer = serializers.ServiceBillsSerializer(servicesBill, many = True)                

            consec_bill_order = consec_bill_order[0]

            if bill.prefix_id:
                consec_bill_order = models.ResolutionsCodes.objects.get(id = bill.prefix_id)
            

            return render(request,'bill_order/new.html',{'consec_bill_order': consec_bill_order,'clients':clientsData,'date': todayFormat, 'payFormats':formatsData,'sellers': sellers, 'services': services, 'taxes': taxes, 'list_price': listPrice, 'bill': bill, 'bill_json': json.dumps(billSerializer.data),'services_bill_json': json.dumps(servicesBillSerializer.data), 'services_bill': servicesBill})
        

        return render(request,'bill_order/new.html',{'consec_bill_order': consec_bill_order[0],'clients':clientsData,'date': todayFormat, 'payFormats':formatsData,'sellers': sellers, 'services': services, 'taxes': taxes, 'list_price': listPrice})

def getBillsSaleByClient(request,client_id):

    if request.method == 'GET':
        bills = models.Bills.objects.filter(third_party_id = client_id, type = 'BillSale').exclude(status = 'canceled').order_by('-id')[0:5]

        if 'search' in request.GET:
            search = request.GET['search']
            bills = models.Bills.objects.filter(third_party_id = client_id, type = 'BillSale', code__icontains = search).exclude(status = 'canceled').order_by('-id')[0:5]

        billsSerializer = serializers.BillsSerializer(bills, many = True)
        billsData = []

        for bill in billsSerializer.data:
            servicesBill= models.ServiceBills.objects.filter(bill_id = bill['id'])
            servicesBillSerializer = serializers.ServiceBillsSerializer(servicesBill, many = True)
            billRetentions = models.RetentionBills.objects.filter(bill_id = bill['id'])
            retentions = []

            for billRetention in billRetentions:
                retention = models.Retentions.objects.get(id = billRetention.retention_id)
                if retention.percentage == 0:
                    retention.percentage = billRetention.percentaje
                retentionSerializer = serializers.RetentionsSerializer(retention)
                retentions.append(retentionSerializer.data)
            
            billsData.append({'bill': bill, 'services_bill' : servicesBillSerializer.data, 'retentions_bill' : retentions})
            
        return JsonResponse({'data': billsData, 'status': '200'})

def getBillServices(request,bill_id):

    if request.method == 'GET':
        billServices = models.ServiceBills.objects.filter(bill_id = bill_id)
        billServicesSerializer = serializers.ServiceBillsSerializer(billServices, many = True)

        return JsonResponse({'data': billServicesSerializer.data})
        
def getBillsInvoiceByProvider(request,provider_id):

    if request.method == 'GET':
        bills = models.Bills.objects.filter(third_party_id = provider_id, type = 'BillInvoice').exclude(status = 'canceled').order_by('-id')[0:5]

        if 'search' in request.GET:
            search = request.GET['search']
            bills = models.Bills.objects.filter(third_party_id = provider_id, type = 'BillInvoice', code__icontains = search).exclude(status = 'canceled').order_by('-id')[0:5]

        billsSerializer = serializers.BillsSerializer(bills, many = True)
        billsData = []

        for bill in billsSerializer.data:
            servicesBill= models.ServiceBills.objects.filter(bill_id = bill['id'])
            servicesBillSerializer = serializers.ServiceBillsSerializer(servicesBill, many = True)
            billRetentions = models.RetentionBills.objects.filter(bill_id = bill['id'])
            retentions = []

            for billRetention in billRetentions:
                retention = models.Retentions.objects.get(id = billRetention.retention_id)
                if retention.percentage == 0:
                    retention.percentage = billRetention.percentaje
                retentionSerializer = serializers.RetentionsSerializer(retention)
                retentions.append(retentionSerializer.data)
            
            billsData.append({'bill': bill, 'services_bill' : servicesBillSerializer.data, 'retentions_bill' : retentions})
            
        return JsonResponse({'data': billsData, 'status': '200'})

def getBillHistory(request):

    if request.method == 'GET':

        if 'bill_id' in request.GET:
            billId = request.GET['bill_id']
            enterpriseId = request.session['enterpriseId']
            bills = models.Bills.objects.filter(bill_id = billId).union(models.Bills.objects.filter(type='Income')).union(models.Bills.objects.filter(type='Expense')).order_by('-id')
            data = []
            countDecimals = int(UtilsCtrl.getCountDecimals(enterpriseId))
            
            for bill in bills:
                billData = UtilsCtrl.getBillTypeCode(bill)

                if bill.type == 'Income' or bill.type=='Expense':
                    paymentsBill = models.BillPayments.objects.filter(payment_bill_id = bill.id , bill_id = billId)
                    if len(paymentsBill) > 0:
                        data.append({
                            'date':"{0:%Y-%m-%d}".format(bill.date_bill),
                            'document':billData['billCode'],
                            'type':billData['billType'],
                            'total': UtilsCtrl.moneyFormatter(bill.total,countDecimals) ,
                            'url':billData['billUrl']
                        })
                else:
                    data.append({
                        'date':"{0:%Y-%m-%d}".format(bill.date_bill),
                        'document':billData['billCode'],
                        'type':billData['billType'],
                        'url':billData['billUrl'],
                        'total': UtilsCtrl.moneyFormatter(bill.total,countDecimals) ,
                    })
            
            
            return JsonResponse({'status':'success','data':data})

        else:
            return JsonResponse({'status':'error', 'message':'Debe enviar el campo bill_id'})

def salesReferralIndex(request):

    if request.method == 'GET':
        
        enterpriseId = request.session['enterpriseId']

        # >>>>>>>> FILTERS

        addedFilters = ''

        filtersList = [
            'start_date',
            'end_date',
            'client_id',
            'status',
            'bill_code',
            'page',
            'per_page',
        ]

        filters = {}

        for filterData in filtersList:
            filters[filterData] = request.GET[filterData] if filterData in request.GET else ''
            if addedFilters != '':
                addedFilters += '&' + filterData + '=' + request.GET[filterData] if filterData in request.GET else ''
            else:
                addedFilters += filterData + '=' + request.GET[filterData] if filterData in request.GET else ''

        bills = BillCtrl.getBillsData(enterpriseId = enterpriseId, filters = filters, billType = 'SaleReferral')

        thirds = UtilsCtrl.getThirdsList(enterpriseId = enterpriseId, thirdType = 'Client')

        return render(request,'sales_referral/index.html',{'sreferral_ctrl': 'active', 'filters': filters, 'addedFilters':addedFilters, 'bills': bills, 'thirds': thirds})
    

def salesReferralNew(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        thirds = UtilsCtrl.getThirdsList(enterpriseId = enterpriseId, thirdType='Client')
        saleReferralConsecutive = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 14).first()
        date = UtilsCtrl.getTimeData()
        date = UtilsCtrl.siimpleDateFormatter(date = date, typeDate = 'date')

        billData = {
            'prefix': saleReferralConsecutive.prefix,
            'current_number': saleReferralConsecutive.current_number,
            'date_bill': date,
            'date_due': date,
        }

        paymentFormats = models.PayFormats.objects.filter(enterprise_id = enterpriseId)

        services = models.Services.objects.filter(enterprise_id  = enterpriseId)
        servicesSerializer = serializers.ServicesSerializer(services, many = True)
        warehouses = models.WareHouses.objects.filter(enterprise_id = enterpriseId)
        warehousesSerializer = serializers.WarehousesSerializer(warehouses, many = True)

        servicesData = []

        for service in servicesSerializer.data:
            pricesList = models.ListPriceValues.objects.filter(service_id = service['id']) 
            pricesListSerializer = serializers.ListPriceValuesSerializer(pricesList, many = True)
            pricesListData = []

            for price in pricesListSerializer.data:
                namePriceList = models.ListPrices.objects.get(id = price['list_price']).name
                price.update({'name': namePriceList})
                pricesListData.append(price)
                
            service.update({
                'json': json.dumps(service),
                'prices_list_json': json.dumps(pricesListData)
            })

            servicesData.append(service)
        
        taxes = models.Taxes.objects.filter(enterprise_id = enterpriseId)
        taxesSerializer = serializers.TaxesSerializer(taxes, many = True)

        taxesData = []

        for tax in taxesSerializer.data:
            tax.update({
                'json': json.dumps(tax)
            })

            taxesData.append(tax)

        return render(request,'sales_referral/new.html',{'sreferral_ctrl': 'active','thirds': thirds, 'bill': billData, 'date': date, 'paymentFormats': paymentFormats, 'services': servicesData, 'taxes': taxesData, 'warehouses': warehousesSerializer.data})

    if request.method == 'POST':

        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        postData = request.POST

        warehouse = int(postData["sale_referral[warehouse_id]"]) 

        billData = {
            "code" : postData["sale_referral[code]"],
            "code_auto" : 0,
            "third_party" : postData["sale_referral[third]"],
            "address" : postData["sale_referral[address]"],
            "email" : postData["sale_referral[email]"],
            "date_bill" : datetime.strptime(postData["sale_referral[date_bill]"],'%Y-%m-%d'),
            "pay_format_id" : postData["sale_referrall[payment_format]"],
            "date_due" : postData["sale_referral[date_due]"],
            "type" : "SaleReferral",
            "enterprise_id" : enterpriseId, 
            "created_at": now,
            "updated_at": now,
            'status':'available', 
            'message': postData["sale_referral[message]"],
            'observation': postData["sale_referral[observation]"],
            'total': postData["sale_referral[total]"],
            'subtotal': postData["sale_referral[subtotal]"],
            'discount': postData["sale_referral[discount]"],
            'total_pay': 0,
            'taxable_base': postData["sale_referral[taxable_base]"],
            "warehouse": warehouse, 
        }

        billSerialized = serializers.BillsSerializer(data = billData)

        if billSerialized.is_valid():
            billSerialized.save()

            prefix = {
                'bill' : billSerialized.data['id'], 
                'type' : "SaleReferral",
                'prefix' : postData["sale_referral[prefix]"].upper().strip(),
                'created_at' : now, 
                'updated_at' : now,
            }

            prefixSerializer = serializers.PrefixBillSerializer(data = prefix)

            if prefixSerializer.is_valid():
                prefixSerializer.save()
            
            i = 1

            while 'sale_referral[service_bill][' + str(i) + '][service_id]' in postData:

                service = models.Services.objects.get(id = postData['sale_referral[service_bill][' + str(i) + '][service_id]'] )
                tax = models.Taxes.objects.get(id = postData['sale_referral[service_bill][' + str(i) + '][tax_id]'])

                serviceBill = {
                    'bill':billSerialized.data['id'],
                    "code": service.code, 
                    "service": service.id, 
                    "tax_id": tax.id, 
                    "discount": postData['sale_referral[service_bill]['+str(i)+'][discount]'], 
                    "count": postData['sale_referral[service_bill]['+str(i)+'][count]'], 
                    "cost_price_tax": postData['sale_referral[service_bill]['+str(i)+'][cost_price_tax]'].replace(',',''), 
                    "cost_price": postData['sale_referral[service_bill]['+str(i)+'][cost_price]'].replace(',',''),
                    "total": postData['sale_referral[service_bill]['+str(i)+'][total]'].replace(',',''),
                    'sub_total': postData['sale_referral[service_bill]['+str(i)+'][subtotal]'].replace(',',''),
                    'name': service.name,
                    'tax_name': tax.name, 
                    'percentage': tax.percentage, 
                    'barcode': service.barcode,
                    'row_id': i,
                    'created_at': now, 
                    'updated_at': now,
                    'average_price': service.average_price,
                    'cost_price_with_discount': postData['sale_referral[service_bill]['+str(i)+'][cost_price_to]'].replace(',',''),
                }

                serviceSerializer = serializers.ServiceBillsSerializer(data = serviceBill)

                if serviceSerializer.is_valid():
                    serviceSerializer.save()
                    StockCtrl.comesOutStock(serviceId = service.id,count = int(postData['sale_referral[service_bill]['+str(i)+'][count]']),billId = billSerialized.data['id'], warehouseId=warehouse)
                else:
                    print(serviceSerializer.errors)
                    
                i += 1

            saleReferralConsecutive = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 14).first()

            saleReferralConsecutive.current_number += 1
            saleReferralConsecutive.save()
        
        return JsonResponse({'status': 'success', 'message': 'Remisión de venta creada con exito.', 'redirect_to': '/billing/sales_referral'})

def salesReferralEdit(request,billId):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        thirds = UtilsCtrl.getThirdsList(enterpriseId = enterpriseId, thirdType='Client')
        saleReferralConsecutive = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 14).first()
        date = UtilsCtrl.getTimeData()
        date = UtilsCtrl.siimpleDateFormatter(date = date, typeDate = 'date')

        billData = {
            'prefix': saleReferralConsecutive.prefix,
            'current_number': saleReferralConsecutive.current_number,
            'date_bill': date,
            'date_due': date,
        }

        paymentFormats = models.PayFormats.objects.filter(enterprise_id = enterpriseId)

        services = models.Services.objects.filter(enterprise_id  = enterpriseId)
        servicesSerializer = serializers.ServicesSerializer(services, many = True)

        servicesData = []

        for service in servicesSerializer.data:
            pricesList = models.ListPriceValues.objects.filter(service_id = service['id']) 
            pricesListSerializer = serializers.ListPriceValuesSerializer(pricesList, many = True)
            pricesListData = []

            for price in pricesListSerializer.data:
                namePriceList = models.ListPrices.objects.get(id = price['list_price']).name
                price.update({'name': namePriceList})
                pricesListData.append(price)
                
            service.update({
                'json': json.dumps(service),
                'prices_list_json': json.dumps(pricesListData)
            })

            servicesData.append(service)
        
        taxes = models.Taxes.objects.filter(enterprise_id = enterpriseId)
        taxesSerializer = serializers.TaxesSerializer(taxes, many = True)

        taxesData = []

        for tax in taxesSerializer.data:
            tax.update({
                'json': json.dumps(tax)
            })

            taxesData.append(tax)
        
        bill = models.Bills.objects.get(id = billId)
        billData.update({'warehouse_id': bill.warehouse.id})
        billSerialized = serializers.BillsSerializer(bill)

        servicesBill = models.ServiceBills.objects.filter(bill_id = billId)
        servicesBillSerialized = serializers.ServiceBillsSerializer(servicesBill, many = True)

        billDataTemp = {
            'bill':billSerialized.data,
            'services_bill':servicesBillSerialized.data,
        }

        billDataJson = json.dumps(billDataTemp)

        warehouses = models.WareHouses.objects.filter(enterprise_id = enterpriseId)
        warehousesSerializer = serializers.WarehousesSerializer(warehouses, many = True)

        return render(request,'sales_referral/new.html',{'sreferral_ctrl': 'active','thirds': thirds, 'bill': billData, 'date': date, 'paymentFormats': paymentFormats, 'services': servicesData, 'taxes': taxesData, 'billData': billDataJson, 'warehouses': warehousesSerializer.data})

    if request.method == 'POST':

        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        postData = request.POST

        warehouse = int(postData["sale_referral[warehouse_id]"]) 

        bill = models.Bills.objects.get(id = billId)

        bill.third_party_id = postData["sale_referral[third]"]
        bill.address = postData["sale_referral[address]"]
        bill.email = postData["sale_referral[email]"]
        bill.date_bill = datetime.strptime(postData["sale_referral[date_bill]"],'%Y-%m-%d')
        bill.pay_format_id = postData["sale_referrall[payment_format]"]
        bill.date_due = postData["sale_referral[date_due]"]
        bill.updated_at = now
        bill.status = 'available'
        bill.message = postData["sale_referral[message]"]
        bill.observation = postData["sale_referral[observation]"]
        bill.total = postData["sale_referral[total]"]
        bill.subtotal = postData["sale_referral[subtotal]"]
        bill.discount = postData["sale_referral[discount]"]
        bill.taxable_base = postData["sale_referral[taxable_base]"]
        bill.warehouse_id = warehouse

        bill.save()

        billServices = models.ServiceBills.objects.filter(bill_id = billId)

        for billService in billServices:
            StockCtrl.deleteStock(serviceId = billService.service_id,billId = billId, warehouseId= warehouse)
        
        billServices.delete()

        i = 1

        while 'sale_referral[service_bill][' + str(i) + '][service_id]' in postData:

            service = models.Services.objects.get(id = postData['sale_referral[service_bill][' + str(i) + '][service_id]'] )
            tax = models.Taxes.objects.get(id = postData['sale_referral[service_bill][' + str(i) + '][tax_id]'])

            serviceBill = {
                'bill':billId,
                "code": service.code, 
                "service": service.id, 
                "tax_id": tax.id, 
                "discount": postData['sale_referral[service_bill]['+str(i)+'][discount]'], 
                "count": postData['sale_referral[service_bill]['+str(i)+'][count]'], 
                "cost_price_tax": postData['sale_referral[service_bill]['+str(i)+'][cost_price_tax]'], 
                "cost_price": postData['sale_referral[service_bill]['+str(i)+'][cost_price]'],
                "total": postData['sale_referral[service_bill]['+str(i)+'][total]'],
                "sub_total": postData['sale_referral[service_bill]['+str(i)+'][subtotal]'],
                'name': service.name,
                'tax_name': tax.name, 
                'percentage': tax.percentage, 
                'barcode': service.barcode,
                'row_id': i,
                'created_at': now, 
                'updated_at': now,
                'average_price': service.average_price,
                'cost_price_with_discount': postData['sale_referral[service_bill]['+str(i)+'][cost_price_to]'].replace(',',''),
            }

            serviceSerializer = serializers.ServiceBillsSerializer(data = serviceBill)

            if serviceSerializer.is_valid():
                serviceSerializer.save()
                StockCtrl.comesOutStock(serviceId = service.id,count = int(postData['sale_referral[service_bill]['+str(i)+'][count]']),billId = billId, warehouseId= warehouse)
            
            else:
                print(serviceSerializer.errors)

            i += 1
        
        return JsonResponse({'status': 'success', 'message': 'Remisión de venta editada con exito.', 'redirect_to': '#'})
    
def salesReferralShow(request,billId):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        bill = models.Bills.objects.get(id = billId)
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId= enterpriseId)

        clientName = UtilsCtrl.getThirdName(third = bill.third_party)
        billServices = models.ServiceBills.objects.filter(bill_id = billId)
        
        billServices = models.ServiceBills.objects.filter(bill_id = billId)

        billServicesData = []

        units = 0
        taxes = 0
        discount = 0

        for billService in billServices:
            billServicesData.append({
                'name': billService.barcode + ' || ' + billService.name,
                'tax_name': billService.tax_name,
                'discount': str(billService.discount) + ' %',
                'count': int(billService.count),
                'cost_price': UtilsCtrl.moneyFormatter(billService.cost_price, countDecimals),
                'cost_price_tax': UtilsCtrl.moneyFormatter(billService.cost_price_tax, countDecimals),
                'total': UtilsCtrl.moneyFormatter(billService.total, countDecimals),
            })

            units += billService.count
            taxes += (billService.cost_price_tax - billService.cost_price) * billService.count
            discount += (billService.cost_price_tax * discount / 100) * billService.count

        billData = {
            'id': bill.id,
            'prefix': 'RV',
            'code': bill.code,
            'third': clientName,
            'date_bill': "{0:%Y-%m-%d}".format(bill.date_bill),
            'address': bill.third_party.address,
            'date_due': "{0:%Y-%m-%d}".format(bill.date_due),
            'email': bill.third_party.email,
            'units': int(units),
            'count_services': len(billServices),
            'observation': bill.observation,
            'message': bill.message,
            'subtotal': UtilsCtrl.moneyFormatter(bill.subtotal, countDecimals),
            'taxes': UtilsCtrl.moneyFormatter(taxes, countDecimals),
            'discount': UtilsCtrl.moneyFormatter(discount, countDecimals),
            'total': UtilsCtrl.moneyFormatter(bill.total, countDecimals),
        }

        return render(request,'sales_referral/show.html',{'sreferral_ctrl': 'active', 'bill': billData, 'serviceBills': billServicesData})
    
def salesReferralDelete(request,billId):

    if request.method == 'GET':
        bill = models.Bills.objects.get(id = billId)
        billServices = models.ServiceBills.objects.filter(bill_id = billId)

        for billService in billServices:
            StockCtrl.deleteStock(serviceId = billService.service_id,billId = billId, warehouseId= bill.warehouse.id)

        billServices.delete()
        bill.delete()

        return redirect('/billing/sales_referral')

def salesReferralToBillSale(request,billId):

    if request.method == 'GET':  

        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()

        configResolutions = models.ConfigResolutions.objects.filter(enterprise_id = enterpriseId).first()

        billPrefix = None
        billCode = ''

        if configResolutions.required == 1:
            resolution = models.Resolutions.objects.filter(enterprise_id = enterpriseId, state = 1, required = 1).first()
            resolutionCode = models.ResolutionsCodes.objects.filter(resolution_id = resolution.id).first()
            resolutionCode.current_number += 1
            resolutionCode.updated_at = now
            resolutionCode.save()

            billPrefix = resolutionCode.id
            billCode = resolutionCode.current_number 

        else:
            billSaleConsec = models.Consecutives.objects.filter(type_bill=4,enterprise_id = enterpriseId).first()
            billSaleConsec.current_number += 1
            billSaleConsec.save()

            billCode = billSaleConsec.current_number
        
        saleReferral = models.Bills.objects.get(id = billId)
        bill = models.Bills.objects.get(id = billId)

        bill.id = None
        bill.code = billCode
        bill.prefix_id = billPrefix 
        bill.type = 'BillSale'
        bill.created_at = now
        bill.updated_at = now
        bill.status = 'outstanding' 
        bill.total_pay = 0

        bill.save()

        # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

        # >>>>>>>>> CLIENTES

        BillCtrl.subaccountMovementRegistry(fullCode = '130505', enterpriseId = enterpriseId, billId = bill.id, valueDebit = bill.total,valueCredit = 0, state = 'registered')

        # >>>>>>>>> COMERCIO AL X MAYOR Y MENOR 

        BillCtrl.subaccountMovementRegistry(fullCode = '413595', enterpriseId = enterpriseId, billId = bill.id, valueDebit = 0,valueCredit = bill.taxable_base, state = 'registered')

        # >>>>>>>>> IVA GENERADO 

        BillCtrl.subaccountMovementRegistry(fullCode = '240801', enterpriseId = enterpriseId, billId = bill.id, valueDebit = 0,valueCredit = bill.total - bill.taxable_base, state = 'registered')

        # >>>>>>>>>> MCIA NO FAB

        billServices = models.ServiceBills.objects.filter(bill_id = billId)

        i = 1

        value = 0

        for billService in billServices:

            service = models.Services.objects.get(id = billService.service_id)

            value += service.average_price * billService.count

            billServiceCopy = billService
            billServiceCopy.id = None
            billServiceCopy.bill_id = bill.id
            billServiceCopy.id
            billServiceCopy.save()
            
            #StockCtrl.comesOutStock(serviceId = service.id,count = billService.count,billId = bill.id)

            i += 1 

        BillCtrl.subaccountMovementRegistry(fullCode = '143501', enterpriseId = enterpriseId, billId = bill.id, valueDebit = 0,valueCredit = value, state = 'registered')

        BillCtrl.subaccountMovementRegistry(fullCode = '613595', enterpriseId = enterpriseId, billId = bill.id, valueDebit = value,valueCredit = 0, state = 'registered')

        saleReferral.status = 'invoiced' 
        saleReferral.save()

        return redirect('/billing/bill_sales/'+str(bill.id)+'/edit')
    
def eventBillSale(request, bill_id):

    if request.method == 'GET':
        billId = bill_id 
        enterpriseId = request.session['enterpriseId']
        eventId = request.GET['id']
        rejectType = ''

        if eventId == '2':
            rejectType = request.GET['reject_type']


        res = ApiDianCtrl.sendEvent(billId, enterpriseId, eventId,rejectType)
        if res['status'] == 'success':
            bill = models.Bills.objects.get(id = billId)
            bill.status_ei = Strings.billEventsSipyme[int(eventId)]
            bill.save()

        return JsonResponse(res, safe=True)

def getBillEvents(request, bill_id):

    if request.method == 'GET':
        billId = bill_id
        enterpriseId = request.session['enterpriseId']

        res = ApiDianCtrl.getBillEvents(billId)

        return JsonResponse(res, safe=False)

def getMailData(request):

    if request.method == 'GET':

        data = MailCtrl.getMailData()

        return JsonResponse({'status': 'success', 'message': 'Bandeja de entrada procesada correctamente', 'redirect_to': 'received_documents', 'data': data})

def getReceivedDocuments(request):

    if request.method == 'GET':

        receivedDocuments = models.ReceivedInvoices.objects.filter(enterprise_id = request.session['enterpriseId']).order_by('-date')

        documents = []

        for document in receivedDocuments:
            documents.append({
                'id':document.id,
                'code':document.code,
                'company': document.company,
                'company_id': document.company_id,
                'client': document.client,
                'client_id': document.client_id,
                'date': UtilsCtrl.siimpleDateFormatter(document.date,'dateTime'),
                'status_ei': ELECTRONIC_INVOICE_STATUS[document.status_ei],
                'uuid': document.uuid,
                'dian_url': f'https://catalogo-vpfe-hab.dian.gov.co/Document/Details?trackId={document.uuid}' if document.uuid else '',
            })

        return JsonResponse({'documents': documents, 'status': 'success'})

def eventReceivedDocument(request, document_id):

    if request.method == 'GET':
        documentId= document_id 
        eventId = request.GET['id']
        rejectType = ''

        if eventId == '2':
            rejectType = request.GET['reject_type']
            print(rejectType)

        res = ApiDianCtrl.sendReceivedDocumentEvent(documentId, eventId, rejectType)
        if res['status'] == 'success':
            document = models.ReceivedInvoices.objects.get(id = documentId)
            document.status_ei = Strings.billEventsSipyme[int(eventId)]
            document.save()

        return JsonResponse(res, safe=True)

def getReceivedDocumentEvents(request, document_id):

    if request.method == 'GET':
        documentId = document_id 

        res = ApiDianCtrl.getReceivedDocumentsEvents(documentId)

        return JsonResponse(res, safe=False)

def receivedDocumentsIndex(request):

    if request.method == 'GET':

        data = MailCtrl.getMailData()

        return render(request,'received_documents/index.html',{})

def indexInvoiceSuppDocuments(request):

    if request.method == 'GET':

        return render(request,'invoice_supp_document/index.html',{})

def getInvoiceSuppDocuments(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        invoiceSuppDocuments = models.Bills.objects.filter(enterprise_id = enterpriseId, type="ISDocument").order_by('-id')
        consecutive = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 15).first()
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)
        invoiceSuppDocumentsData = []

        for isDocument in invoiceSuppDocuments:

            invoiceSuppDocumentsData.append({
                'id':isDocument.id,
                'code':f'{consecutive.prefix} - {isDocument.code}',
                'provider':UtilsCtrl.getThirdName(isDocument.third_party) if isDocument.third_party else '',
                'date':UtilsCtrl.siimpleDateFormatter(isDocument.date_bill, 'date'),
                'pay_date':'0000-00-00 00:00',
                'total': UtilsCtrl.moneyFormatter(isDocument.total, countDecimals),
                'status':BILL_STATES[isDocument.status],
                'dian_url': f'https://catalogo-vpfe-hab.dian.gov.co/Document/Details?trackId={isDocument.uuid_ei}' if isDocument.uuid_ei else '',
            })

        return JsonResponse({'status': 'success', 'data':invoiceSuppDocumentsData})

def newInvoiceSuppDocuments(request):

    if request.method == 'GET':
        
        enterprise_id = request.session['enterpriseId']

        resolutionsCodes = models.ResolutionsCodes.objects.filter(resolution_id__enterprise_id=enterprise_id)
        resolutionsCodesSerializer = serializers.ResolutionsCodesSerializer(resolutionsCodes, many= True)

        consec_is_document = models.Consecutives.objects.filter(type_bill=15,enterprise_id = enterprise_id)
        consecutiveIsDocumentSerializer = serializers.ConsecutivesSerializer(consec_is_document ,many = True)

        today = date.today()
        todayFormat = str(today.year)+'/'+str(today.month)+'/'+str(today.day)

        providers = models.ThirdParties.objects.filter(enterprise_id=enterprise_id,type__icontains='Provider')
        providersSerializer = serializers.ThirdPartiesSerializer(providers, many=True)
        providerData = UtilsCtrl.getThirdsList(enterpriseId=enterprise_id, thirdType='Provider')

        sellers = models.User.objects.filter(enterprise_id = enterprise_id,rol_id__name='seller')
        sellersSerializer = serializers.UsersSerializer(sellers, many=True)

        services = models.Services.objects.filter(enterprise_id = enterprise_id).exclude(status = 'disabled')
        servicesSerializer = serializers.ServicesSerializer(services, many=True)

        serviceData = []

        for temp in servicesSerializer.data:
            service = temp
            service.update({'json':json.dumps(service)})

            pricesList = models.ListPriceValues.objects.filter(service_id = temp['id'])
            pricesListSerializer = serializers.ListPriceValuesSerializer(pricesList,many=True)

            service.update({'list_price_json':json.dumps(pricesListSerializer.data)})
            serviceData.append(service)

        taxes = models.Taxes.objects.filter(enterprise_id = enterprise_id)
        taxesSerializer = serializers.TaxesSerializer(taxes, many=True)

        taxData = []

        for temp in taxesSerializer.data:
            tax = temp
            tax.update({'json':json.dumps(tax)})
            taxData.append(tax)

        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)
        payFormatsSerializer = serializers.PayFormatsSerializer(payFormats, many = True)
        formatsData = []

        for temp in payFormatsSerializer.data:
            pFormat = temp
            pFormat.update({'json':json.dumps(pFormat)})
            formatsData.append(pFormat)

        # >>>>>>>>>> PROVIDERS HELPER <<<<<<<<<

        documentTypes = TYPE_DOCUMENT
        regimen = models.Regimen.objects.filter(enterprise_id = enterprise_id)
        regimenSerializer = serializers.RegimenSerializer(regimen, many = True)
        retentionAgent = RETENTION_AGENT
        listPrices = models.ListPrices.objects.filter(enterprise_id = enterprise_id)
        listPricesSerializer = serializers.ListPricesSerializer(listPrices, many=True)
        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)
        payFormatsSerializer = serializers.PayFormatsSerializer(payFormats, many = True)
        userRols = models.Rols.objects.filter(enterprise_id = enterprise_id)
        userRolsSerializer = serializers.RolsSerializer(userRols, many = True)
        warehouses = models.WareHouses.objects.filter(enterprise_id = enterprise_id)
        warehousesSerializer = serializers.WarehousesSerializer(warehouses, many = True)

        return render(request,'invoice_supp_document/new.html',{'resolutionsCodes': resolutionsCodesSerializer.data,'consec_is_document': consecutiveIsDocumentSerializer.data[0],'date':todayFormat,'providers': providerData,'statusList':STATUS,'sellers': sellersSerializer.data,'services': serviceData,'taxes':taxData, 'payFormats': formatsData,'documentTypes': documentTypes, 'regimenList': regimenSerializer.data, 'retentionAgent': retentionAgent,'listPrices': listPricesSerializer.data,'userRols': userRolsSerializer.data,'warehouses': warehousesSerializer.data})

    if request.method == 'POST':

        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        now = UtilsCtrl.getTimeData()

        # duplicate prefix validation

        consec = ApiDianCtrl.getLastConsecutive(11,'SEDS')
        code = int(consec) - 984000000 

        billsTemp = models.Bills.objects.filter(third_party_id = post_data["is_document[third_party_id]"], code = code,type = 'ISDocument')

        if billsTemp.count() > 0:
            for billTemp in billsTemp:
                prefix = models.PrefixBill.objects.filter(bill_id = billTemp.id).first()
                if prefix != None:
                    if prefix.prefix == post_data["is_document[prefix]"].upper().strip():
                        return JsonResponse({'status': 'error', 'message': 'Ya se encuentra una factura registrada con el código ' + post_data["is_document[prefix]"].upper().strip() + ' ' +  post_data["is_document[code]"] + ' para el proveedor seleccionado'})

        warehouse = int(post_data["is_document[warehouse_id]"])

        bill = {
            "code": code,
            "code_auto": 0,
            "third_party": post_data["is_document[third_party_id]"],
            "date_bill": datetime.strptime(post_data["is_document[date_bill]"],'%Y-%m-%d'),
            "pay_format_id": post_data["is_document[pay_format_id]"],
            "date_due": post_data["is_document[date_due]"], 
            "message": post_data["is_document[message]"], 
            "observation": post_data["is_document[observation]"], 
            "subtotal": post_data["is_document[subtotal]"], 
            "discount": post_data["is_document[discount]"], 
            "total": post_data["is_document[total]"], 
            "taxable_base": float(post_data["is_document[total]"]) - float(float(post_data["is_document[total_taxes]"])), 
            "total_pay": 0, 
            "type" : "ISDocument",
            "created_at": now,
            "updated_at": now,
            "enterprise_id": enterprise_id,
            "status":"outstanding", 
            "warehouse": warehouse, 
        }

        billSerializer = serializers.BillsSerializer(data = bill)

        if billSerializer.is_valid():
            billSerializer.save()

            consec = models.Consecutives.objects.filter(type_bill=15,enterprise_id = enterprise_id).first()
            consec.current_number = code + 1
            consec.save()

            if 'id' in billSerializer.data:

                i = 1

                while 'service['+str(i)+'][select_services]' in post_data:

                    try:

                        service = models.Services.objects.get(id = post_data['service['+str(i)+'][select_services]'])
                        stock = models.Stocks.objects.filter(service_id = service.id, warehouse= warehouse).first()
                        tax = models.Taxes.objects.get(id = post_data['service['+str(i)+'][tax_id]'])
                        serviceBill = {
                            'bill':billSerializer.data['id'],
                            "code": service.code, 
                            "service": service.id, 
                            "tax_id": tax.id, 
                            "discount": post_data['service['+str(i)+'][discount_service]'], 
                            "count": post_data['service['+str(i)+'][count_service]'], 
                            "cost_price_tax": post_data['service['+str(i)+'][price_tax]'], 
                            "cost_price": post_data['service['+str(i)+'][price]'],
                            "total": post_data['service['+str(i)+'][total_price]'],
                            'name': service.name,
                            'tax_name': tax.name, 
                            'percentage': tax.percentage, 
                            'barcode': service.barcode,
                            'row_id': i,
                            'created_at': now, 
                            'updated_at': now,
                            'last_average_price': service.average_price,
                            'last_stock': stock.count if stock != None else 0,
                        }

                        serviceSerializer = serializers.ServiceBillsSerializer(data = serviceBill)

                        if serviceSerializer.is_valid():
                            serviceSerializer.save()
                            resUpdate = ServicesCtrl.updateAveragePrice(serviceId = service.id,count = post_data['service['+str(i)+'][count_service]'],costPrice = post_data['service['+str(i)+'][price]'], bill = billSerializer.data['id'])
                            if resUpdate:
                                StockCtrl.enterStock(serviceId = service.id, count = int(post_data['service['+str(i)+'][count_service]']), billId = billSerializer.data['id'], warehouseId = warehouse)

                    except Exception as e:
                        pass
                    
                    i += 1

                prefix = {
                    'bill' : billSerializer.data['id'], 
                    'type' : "BillInvoice",
                    'prefix' : post_data["is_document[prefix]"].upper().strip(),
                    'created_at' : now, 
                    'updated_at' : now,
                }

                prefixSerializer = serializers.PrefixBillSerializer(data = prefix)

                if prefixSerializer.is_valid():
                    prefixSerializer.save()

                    i = 1

                    while 'is_document[retention_bills_attributes]['+str(i)+'][retention_type]' in post_data:

                        try:

                            retentionBill = {
                                'retention': post_data['is_document[retention_bills_attributes]['+str(i)+'][retention_id]'],
                                'bill': billSerializer.data['id'],
                                'retention_type': post_data['is_document[retention_bills_attributes]['+str(i)+'][retention_type]'],
                                'percentaje': post_data['is_document[retention_bills_attributes]['+str(i)+'][percentaje]'],
                                'value': post_data['is_document[retention_bills_attributes]['+str(i)+'][value]'],
                                'created_at' : now, 
                                'updated_at' : now,
                            }

                            retentionBillSerializer = serializers.RetentionBillsSerializer(data = retentionBill)

                            if retentionBillSerializer.is_valid():
                                retentionBillSerializer.save()

                        except Exception as e:
                            pass

                        i += 1

                else :
                    print(prefixSerializer.errors)

            # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

            # >>>>>>>>> MCIA NO FAB

            BillCtrl.subaccountMovementRegistry(fullCode='143501',enterpriseId=enterprise_id,valueDebit=float(post_data['is_document[subtotal]']) - float(post_data['is_document[discount]']),valueCredit=0,billId=billSerializer.data['id'],state='registered')

            # >>>>>>>>> IVA DESCONTABLE

            BillCtrl.subaccountMovementRegistry(fullCode='240801',enterpriseId=enterprise_id,valueDebit=float(post_data['is_document[total_taxes]']),valueCredit=0,billId=billSerializer.data['id'],state='registered')
            
            # >>>>>>>>> PROVEEDORES

            BillCtrl.subaccountMovementRegistry(fullCode='220501',enterpriseId=enterprise_id,valueDebit=0,valueCredit=float(post_data['is_document[total_pay]']),billId=billSerializer.data['id'],state='registered')

            # >>>>>>>>> RETENCIONES

            i = 1

            while 'is_document[retention_bills_attributes]['+str(i)+'][retention_type]' in post_data:

                try:

                    account = ''
                    concept = ''
                    value = 0

                    retention = models.Retentions.objects.get(id = post_data['is_document[retention_bills_attributes]['+str(i)+'][retention_id]'])

                    # >>>>>>>>> RETE FUENTE

                    if post_data['is_document[retention_bills_attributes]['+str(i)+'][retention_type]'] == '0':

                        account = '236540'
                        concept = RETENTION_TYPES[retention.retention_type] + ' ' + retention.short_name
                        value = post_data['is_document[retention_bills_attributes]['+str(i)+'][value]']
                    
                    # >>>>>>>>> RETE ICA

                    if post_data['is_document[retention_bills_attributes]['+str(i)+'][retention_type]'] == '1':

                        account = '236801'
                        concept = retention.short_name + ' ' + post_data['is_document[retention_bills_attributes]['+str(i)+'][percentaje]'] + ' x1000'
                        value = post_data['is_document[retention_bills_attributes]['+str(i)+'][value]']

                    # >>>>>>>>> RETE IVA

                    if post_data['is_document[retention_bills_attributes]['+str(i)+'][retention_type]'] == '2':

                        account = '236701'
                        concept = retention.short_name
                        value = post_data['is_document[retention_bills_attributes]['+str(i)+'][value]']

                    BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterprise_id, billId = billSerializer.data['id'], valueDebit = 0,valueCredit = value, state = 'registered', concept= concept)

                except Exception as e:
                    pass

                i += 1

            ApiDianCtrl.invoiceSuppDocumentGenerate(documentId=billSerializer.data['id'])

            return JsonResponse({'status': 'success', 'message': 'Documento soporte creada con exito','redirect_to': '/billing/invoice_supp_documents'})

        return JsonResponse({'status': 'error','message': billSerializer.errors})

def showInvoiceSuppDocument(request, bill_id):

    if request.method == 'GET':

        bill = models.Bills.objects.get(id = bill_id)
        serviceBills = models.ServiceBills.objects.filter(bill_id = bill_id)
        payFormat = models.PayFormats.objects.get(id = bill.pay_format_id)
        units = 0
        prefixBill = models.PrefixBill.objects.filter(bill_id = bill.id).first()
        if prefixBill != None:
            prefix = prefixBill.prefix
        else:
            prefix = ''
        for service in serviceBills:
            units += service.count
        billData = serializers.BillsSerializer(bill).data
        tax = 0
        billData.update({'tax': tax})

        accountMovements = models.AccountMovements.objects.filter(bill_id = bill_id)
        pendingMovements = models.AccountMovements.objects.filter(bill_id = bill_id)

        totalDebit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_debit'))
        totalCredit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_credit'))

        retentionsBill = models.RetentionBills.objects.filter(bill_id = bill_id)
        retentionData = []

        for retention in retentionsBill:
            temp = {
                'type':RETENTION_TYPES[retention.retention_type],
                'retention':retention.retention.name,
                'percentage':retention.percentaje,
                'total':retention.value,
            }

            retentionData.append(temp)
        
        return render(request,'invoice_supp_document/show.html',{'bill': billData,'services': serviceBills, 'units': units, 'pay_format': payFormat, 'prefix': prefix,'accountMovements': accountMovements, 'totalDebit': totalDebit, 'totalCredit': totalCredit,'retentionsBill': retentionData})

def receivedDocumentToBill(request, document_id):

    if request.method == 'GET':

        data = BillCtrl.getXmlBIll(document_id) 

        return JsonResponse(data, status = 200)

def showReceivedDocument(request, document_id):

    if request.method == 'GET':

        return JsonResponse({'message': 'Halo mine freund'}, status = 200)

def getReceivedDocument(request, document_id):

    if request.method == 'GET':

        data = BillCtrl.getXmlBIll(document_id) 

        return JsonResponse(data, status = 200)

def deleteReceivedDocument(request, document_id):

    if request.method == 'GET':

        received_document = models.ReceivedInvoices.objects.get(id = document_id)

        received_document.delete()

        return JsonResponse(
            {
                'message': 'Documento eliminado.',
                'redirect_to': '/billing/received_documents'
            }, 
            status = 200
        )

def downloadZipReceivedDocument(request, document_id):

    if request.method == 'GET':

        received_document = models.ReceivedInvoices.objects.get(id = document_id)

        xml_encoded = received_document.file_encode 
        xml_decoded = base64.b64decode(xml_encoded)

        response = HttpResponse(xml_decoded, content_type='application/xml')
        response['Content-Disposition'] = f'attachment; filename={received_document.file_name}'

        return response
