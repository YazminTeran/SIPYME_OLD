from multiprocessing.connection import Client
from apidian.controllers import ApiDianCtrl
from django.shortcuts import render, redirect
from data import models, serializers
from django.http import HttpResponse, JsonResponse
from datetime import date, datetime
from sipymes.settings import  TYPE_DOCUMENT, RETENTION_AGENT, NOTE_CONCEPTS,PAYMENT_METHODS, RETENTION_TYPES, BILL_STATES, ELECTRONIC_INVOICE_STATUS
import json
from billing.controllers import BillCtrl 
from django.db.models import Sum

from utils.controllers import UtilsCtrl
from stock.controllers import StockCtrl
from users.controllers import UsersCtrl
from clients.controllers import ClientCtrl 

# Create your views here.

def getPermissions(request,permissionsList,moduleCode = 'clientsModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

# index page for a clients list
def index(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'clients'):
            return redirect('dashboard')

        return render(request,'clients/index.html',{'clients_ctrl': 'active','clients_clients_ctrl': 'active'})


# endpoint that return the clients list for an enterprise id 
def getClients(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        getData = request.GET

        data = ClientCtrl.getClients(enterpriseId, getData)

        return JsonResponse({'data': data, 'status': '200'})

def exportCSV(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'clients'):
            return redirect('dashboard')

        clients = models.ThirdParties.objects.filter(enterprise_id = request.session['enterpriseId'], type__icontains = 'Client').order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'business_name': '',
            'email': '',
            'per_page': 10,
        }

        if 'business_name' in request.GET:
            businessName = request.GET['business_name'] 
            clients = clients.filter(business_name__icontains = businessName)
            addedFilters += '&businessname ='+businessName
            filters['business_name'] = businessName 

        if 'email' in request.GET:
            email = request.GET['email'] 
            clients = clients.filter(email__icontains = email)
            addedFilters += '&email='+email
            filters['email'] = email 

        # END FILTERS <<<<<<<<<

        columns = [
            'Nombre','Apellido','Ciudad','Razón social','Email','Celular','Fecha creación','Fecha Actualizado'
        ]
        rows = []

        for client in clients:

            rows.append([
                client.first_name,
                client.last_name,
                'ciudad',
                client.business_name,
                client.email,
                client.phone_1,
                "{0:%Y-%m-%d %H:%M}".format(client.created_at),
                "{0:%Y-%m-%d %H:%M}".format(client.updated_at),
            ])
        
        response = BillCtrl.exportExcel(title = 'clients', columns = columns, rows = rows)
    
        return response

def create(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'},'clients'):
            return redirect('clients')

        documentTypes = TYPE_DOCUMENT
        enterprise_id = request.session['enterpriseId']
        regimen = models.Regimen.objects.filter(enterprise_id = enterprise_id)
        regimenSerializer = serializers.RegimenSerializer(regimen, many = True)
        retentionAgent = RETENTION_AGENT
        listPrices = models.ListPrices.objects.filter(enterprise_id = enterprise_id)
        listPricesSerializer = serializers.ListPricesSerializer(listPrices, many=True)
        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)
        payFormatsSerializer = serializers.PayFormatsSerializer(payFormats, many = True)
        rols = models.Rols.objects.filter(name = 'seller',enterprise_id = enterprise_id).first()
        rolsSerializer = serializers.RolsSerializer(rols)
        rolSeller = rolsSerializer.data
        sellers = models.User.objects.filter(rol_id = rolSeller['id'],enterprise_id = enterprise_id)
        sellersSerializer = serializers.UsersSerializer(sellers, many = True)
        userRols = models.Rols.objects.filter(enterprise_id = enterprise_id)
        userRolsSerializer = serializers.RolsSerializer(userRols, many = True)
        departments = models.Departments.objects.all().order_by('name')
        departmentsSerializer = serializers.DepartmentsSerializer(departments, many = True)
        taxLiabilities = models.TaxLiabilities.objects.all()
        taxLiabilitiesSerializer = serializers.TaxLiabilitiesSerializer(taxLiabilities, many=True)
        taxObligations = models.TaxObligations.objects.all()
        taxObligationsSerializer = serializers.TaxObligationsSerializer(taxObligations, many=True)

        return render(request,'clients/new.html',{'documentTypes': documentTypes, 'regimenList': regimenSerializer.data, 'retentionAgent': retentionAgent,'listPrices': listPricesSerializer.data,'payFormats':payFormatsSerializer.data,'sellers': sellersSerializer.data, 'userRols': userRolsSerializer.data, 'departments': departmentsSerializer.data, 'tax_liabilities': taxLiabilitiesSerializer.data, 'tax_obligations': taxObligationsSerializer.data})

def save(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'POST':

        if not getPermissions(request,{'on_access','on_create'},'clients'):
            return redirect('clients')

        post_data = request.POST
        enterpriseId = request.session['enterpriseId']

        # ********* DATA FORM VALIDATE ********

        # Validating if document number exists

        clientValidate = models.ThirdParties.objects.filter(number_doc = post_data['client[number_doc]'], enterprise_id = enterpriseId).first()

        if clientValidate != None:
            return JsonResponse({'status': 'error', 'message': 'El número de documento ya se encuentra registrado'})
        
        # Validating if email exists

        clientValidate = models.ThirdParties.objects.filter(email = post_data['client[email]'], enterprise_id = enterpriseId).first()

        if clientValidate != None:
            return JsonResponse({'status': 'error', 'message': 'El email ya se encuentra registrado'})

        # New client registry
        

        client = models.ThirdParties()
        client.first_name = post_data['client[first_name]']
        client.name_2 = post_data['client[name_2]']
        client.last_name= post_data['client[last_name]']
        client.last_2 = post_data['client[last_2]']
        client.type_doc= post_data['client[type_doc]']
        client.number_doc= post_data['client[number_doc]']
        client.verification_digit = post_data['client[verification_digit]']
        client.phone_1= post_data['client[phone_1]']
        client.phone_2= post_data['client[phone_2]']
        client.cellphone = post_data['client[cellphone]']
        client.email= post_data['client[email]']
        client.business_name= post_data['client[business_name]']
        client.trade_name = post_data['client[trade_name]'] if post_data['client[trade_name]'] != '' else client.first_name + ' ' + client.last_name
        client.observation = post_data['client[observation]']
        client.city_id = post_data['client[city_id]']
        client.retention_agent_id = post_data['client[retention_agent_id]']
        client.regimen_id = post_data['client[regimen_id]']
        client.list_price_id = post_data['client[list_price_id]']

        if 'client[seller_id]' in post_data :
            client.seller_id =  post_data['client[seller_id]']

        client.pay_format_id =  post_data['client[pay_format_id]']
        client.credit_coupe =  post_data['client[credit_coupe]'] or 0
        client.webpage=  post_data['client[webpage]']
        client.twitter=  post_data['client[twitter]']
        client.facebook=  post_data['client[facebook]']
        client.address=  post_data['client[address]']
        client.enterprise_id= request.session['enterpriseId'] 
        client.created_at = UtilsCtrl.getTimeData() 
        client.updated_at = UtilsCtrl.getTimeData()
        client.type = 'Client/Provider' if 'client[is_provider]' in post_data else 'Client'
        client.is_available = True if 'client[is_available]' in post_data else False
        client.legal_status = post_data['client[legal_status]']
        client.tax_liability_id = post_data['client[tax_liability]']
        client.save()

        if 'client[tax_obligations]' in request.POST:
            taxObligations = post_data.getlist('client[tax_obligations]')
            client.tax_obligations.add(*taxObligations)
            client.save()

        return JsonResponse({'status': 'success', 'message': 'Cliente creado con exito', 'redirect_to': '/clients'})

def edit(request,client_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'},'clients'):
            return redirect('clients')

        documentTypes = TYPE_DOCUMENT
        enterprise_id = request.session['enterpriseId']
        regimen = models.Regimen.objects.filter(enterprise_id = enterprise_id)
        regimenSerializer = serializers.RegimenSerializer(regimen, many = True)
        retentionAgent = RETENTION_AGENT
        listPrices = models.ListPrices.objects.filter(enterprise_id = enterprise_id)
        listPricesSerializer = serializers.ListPricesSerializer(listPrices, many=True)
        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)
        payFormatsSerializer = serializers.PayFormatsSerializer(payFormats, many = True)
        rols = models.Rols.objects.filter(name = 'seller',enterprise_id = enterprise_id)
        rolsSerializer = serializers.RolsSerializer(rols, many=True) 
        rolSeller = rolsSerializer.data[0]
        sellers = models.User.objects.filter(rol_id = rolSeller['id'],enterprise_id = enterprise_id)
        sellersSerializer = serializers.UsersSerializer(sellers, many = True)
        userRols = models.Rols.objects.filter(enterprise_id = enterprise_id)
        userRolsSerializer = serializers.RolsSerializer(userRols, many = True)

        client = models.ThirdParties.objects.get(id = client_id)
        clientSerializer = serializers.ThirdPartiesSerializer(client)    

        departments = models.Departments.objects.all().order_by('name')
        departmentsSerializer = serializers.DepartmentsSerializer(departments, many = True)

        city = models.Cities.objects.get(id = client.city_id)

        cities = models.Cities.objects.filter(department_id = city.department_id )
        citiesSerializer = serializers.CitiesSerializer(cities,many = True)
        taxLiabilities = models.TaxLiabilities.objects.all()
        taxLiabilitiesSerializer = serializers.TaxLiabilitiesSerializer(taxLiabilities, many=True)
        taxObligations = models.TaxObligations.objects.all()
        taxObligationsSerializer = serializers.TaxObligationsSerializer(taxObligations, many=True)

        return render(request,'clients/new.html',{'documentTypes': documentTypes, 'regimenList': regimenSerializer.data, 'retentionAgent': retentionAgent,'listPrices': listPricesSerializer.data,'payFormats':payFormatsSerializer.data,'sellers': sellersSerializer.data, 'userRols': userRolsSerializer.data, 'client':clientSerializer.data, 'departments': departmentsSerializer.data, 'cities': citiesSerializer.data, 'depSelected': city.department_id, 'citSelected': city.id, 'tax_liabilities': taxLiabilitiesSerializer.data, 'tax_obligations': taxObligationsSerializer.data})

def update(request, client_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'POST':

        if not getPermissions(request,{'on_access','on_edit'},'clients'):
            return redirect('clients')

        post_data = request.POST
        client = models.ThirdParties.objects.get(id = client_id)
        client.first_name = post_data['client[first_name]']
        client.name_2 = post_data['client[name_2]']
        client.last_name= post_data['client[last_name]']
        client.last_2 = post_data['client[last_2]']
        client.type_doc= post_data['client[type_doc]']
        client.number_doc= post_data['client[number_doc]']
        client.verification_digit = post_data['client[verification_digit]']
        client.phone_1= post_data['client[phone_1]']
        client.phone_2= post_data['client[phone_2]']
        client.cellphone = post_data['client[cellphone]']
        client.email= post_data['client[email]']
        client.business_name= post_data['client[business_name]']
        client.trade_name = post_data['client[trade_name]'] if post_data['client[trade_name]'] != '' else client.first_name + ' ' + client.last_name
        client.observation = post_data['client[observation]']
        client.city_id = post_data['client[city_id]']
        client.retention_agent_id = post_data['client[retention_agent_id]']
        client.regimen_id = post_data['client[regimen_id]']
        client.list_price_id = post_data['client[list_price_id]']

        if 'client[seller_id]' in post_data :
            client.seller_id =  post_data['client[seller_id]']

        client.pay_format_id =  post_data['client[pay_format_id]']
        client.credit_coupe =  post_data['client[credit_coupe]']
        client.webpage=  post_data['client[webpage]']
        client.twitter=  post_data['client[twitter]']
        client.facebook=  post_data['client[facebook]']
        client.address=  post_data['client[address]']
        client.enterprise_id= request.session['enterpriseId'] 
        client.created_at = UtilsCtrl.getTimeData() 
        client.updated_at = UtilsCtrl.getTimeData()
        client.type = 'Client/Provider' if 'client[is_provider]' in post_data else 'Client'
        client.is_available = True if 'client[is_available]' in post_data else False
        client.legal_status =  post_data['client[legal_status]']
        client.tax_liability_id = post_data['client[tax_liability]']
        client.save()

        if 'client[tax_obligations]' in request.POST:
            client.tax_obligations.clear()
            taxObligations = post_data.getlist('client[tax_obligations]')
            client.tax_obligations.add(*taxObligations)
            client.save()

        return JsonResponse({'status': 'success', 'message': 'Cliente actualizado con exito', 'redirect_to': '/clients'})

def delete(request, client_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access','on_delete'},'clients'):
            return redirect('clients')

        client = models.ThirdParties.objects.get(id = client_id)
        client.delete()

        return redirect('/clients')

def newThird(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'POST':

        print(request.POST)
        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        third = models.ThirdParties()
        third.first_name = post_data['third[first_name]']
        third.last_name= post_data['third[last_name]']
        third.type_doc= post_data['third[type_doc]']
        third.number_doc= post_data['third[number_doc]']
        third.phone_1= post_data['third[phone_1]']
        third.phone_2= post_data['third[phone_2]']
        third.cellphone = post_data['third[cellphone]']
        third.email= post_data['third[email]']
        third.business_name= post_data['third[business_name]']
        third.observation = post_data['third[observation]']

        if 'third[seller_id]' in post_data:
            if post_data['third[seller_id]'] != "":
                third.seller_id =  post_data['third[seller_id]']

        third.pay_format_id =  post_data['third[pay_format_id]']
        third.credit_coupe =  post_data['third[credit_coupe]']
        third.webpage=  post_data['third[webpage]']
        third.twitter=  post_data['third[twitter]']
        third.facebook=  post_data['third[facebook]']
        third.address=  post_data['third[address]']
        third.enterprise_id= request.session['enterpriseId'] 
        third.created_at = UtilsCtrl.getTimeData() 
        third.updated_at = UtilsCtrl.getTimeData()
        third.type = post_data['third[type]']
        third.save()

        thirdSerializer = serializers.ThirdPartiesSerializer(third)

        thirds = models.ThirdParties.objects.filter(enterprise_id = enterprise_id, type = post_data['third[type]'])
        thirdsSerializer = serializers.ThirdPartiesSerializer(thirds, many = True)


        return JsonResponse({'state': 'success','thirds': thirdsSerializer.data, 'third_created': thirdSerializer.data })

def incomesNew(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'},'incomes'):
            return redirect('incomes')

        enterpriseId = request.session['enterpriseId']
        today = date.today()
        todayFormat = str(today.year)+'/'+str(today.month)+'/'+str(today.day)

        clients= UtilsCtrl.getThirdsList(enterpriseId = enterpriseId, thirdType='Client')
        payFormats = models.PayFormats.objects.filter(enterprise_id = enterpriseId)

        billId = 0
        clientId = 0

        if 'bill' in request.GET:

            bill = models.Bills.objects.get(id = request.GET['bill'])
            clientId = bill.third_party.id
            billId = bill.third_party.id

            return render(request,'incomes/new.html',{'date': todayFormat, 'clients': clients, 'payFormats': payFormats,'clients_ctrl': 'active','clients_incomes_ctrl': 'active','selectedClient': int(clientId), 'selectedBill': bill.id})

        if 'third' in request.GET:

            clientId = request.GET['third']

            return render(request,'incomes/new.html',{'date': todayFormat, 'clients': clients, 'payFormats': payFormats,'clients_ctrl': 'active','clients_incomes_ctrl': 'active','selectedClient': int(clientId)})

        return render(request,'incomes/new.html',{'date': todayFormat, 'clients': clients, 'payFormats': payFormats,'clients_ctrl': 'active','clients_incomes_ctrl': 'active'})

    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'},'incomes'):
            return redirect('incomes')

        enterpriseId = request.session['enterpriseId']
        post_data = request.POST
        total = float(post_data['subtotal_incomes']) #payment value
        consecutive = models.Consecutives.objects.filter(type_bill = 10, enterprise_id = enterpriseId).first()
        now = UtilsCtrl.getTimeData()
        bill_id = 0
        countDecimals = int(UtilsCtrl.getCountDecimals(enterpriseId))

        if 'account_payment_method_1' not in post_data:
            return JsonResponse({'status': 'error', 'message': 'Debes registrar una caja o banco en configuración'})

        i = 1

        bill = models.Bills()
        income = models.Bills.objects.create(
                code = consecutive.current_number,
                third_party_id = post_data['income_third_party_id'],
                status = 'available',
                date_bill = post_data['income_date_due'],
                enterprise_id = enterpriseId,
                type_bill_id = 10,
                created_at = now,
                updated_at = now,
                type = 'Income',
                total = post_data['subtotal_incomes'],
                subtotal = post_data['subtotal_incomes'],
                total_pay = post_data['subtotal_incomes'],
                taxable_base = post_data['subtotal_incomes'],
            )

        i = 1

        while 'income_payment_method_'+str(i) in post_data:
            models.Payments.objects.create(
                method_id = post_data['income_payment_method_'+str(i)],
                transaction_number = post_data['pay_number_payment_method_'+str(i)] if 'pay_number_payment_method_'+str(i) in post_data and  post_data['pay_number_payment_method_'+str(i)] != '' else None,
                account = post_data['account_payment_method_'+str(i)],
                ammount = post_data['total_pay_payment_method_'+str(i)],
                bill_id = income.id,
                created_at = now,
                updated_at = now
            )
            BillCtrl.thirdaccountMovementRegistry(fullCode=post_data['account_payment_method_'+str(i)],enterpriseId=enterpriseId,valueDebit=float(post_data['total_pay_payment_method_'+str(i)]),valueCredit=0,billId=income.id,state='registered')
            i += 1

        totalTemp = total

        countBills = 0
        i = 1
        
        while 'bill_id_'+str(i) in post_data:
            countBills += 1
            i += 1

        i = countBills

        retentionValues = {0:0,1:0,2:0,3:0}

        while i > 0:
            if post_data['bill_ckeck_value_'+str(i)] == '1':
                bill = models.Bills.objects.get(id = post_data['bill_id_'+str(i)])
                bill_id = post_data['bill_id_'+str(i)]
                billTotalRetention = 0
                row = 1

                if totalTemp > 0:
                    while 'bill_retention_' + str(i) + '_row_' + str(row) + '[reference]' in post_data:
                        baseName = 'bill_retention_' + str(i) + '_row_' + str(row)
                        if post_data[baseName + '[reference]'] == 'income':

                            models.RetentionBills.objects.create(
                                retention_id = post_data[baseName + '[id]'],
                                bill_id = income.id, 
                                bill_reference_id = bill_id,
                                retention_type = post_data[baseName + '[type]'],
                                percentaje = post_data[baseName + '[percentage]'],
                                value = post_data[baseName + '[total]'],
                                created_at = now,
                                updated_at = now,
                            )

                            retentionValues[int(post_data[baseName + '[type]'])] += float(post_data[baseName + '[total]'])
                            billTotalRetention += float(post_data[baseName + '[total]'])

                        row += 1

                    pending = round(float(post_data['bill_pending_'+str(i)]) - billTotalRetention,countDecimals)
                    value = 0

                    print(totalTemp,' : ',pending)

                    if  totalTemp >= pending:
                        bill.total_pay = bill.total_pay + pending
                        bill.status= 'paid'
                        totalTemp -= pending
                        value = pending
                    else:
                        bill.total_pay = bill.total_pay + totalTemp
                        bill.status= 'part-payment'
                        value = totalTemp
                        totalTemp = 0 
                    
                    billPayment = models.BillPayments.objects.create(
                        payment_bill_id = income.id ,
                        bill_id = bill.id ,
                        value = value, 
                        pending = pending, 
                        created_at = now, 
                        updated_at = now
                    )

                    total += billTotalRetention 

                bill.save()

            i -= 1
        
        print('****** RETENTION VALUES ******')
        print(retentionValues)

        BillCtrl.subaccountMovementRegistry(fullCode='130505',enterpriseId=enterpriseId,valueDebit=0,valueCredit=total,billId=income.id,state='registered')

        # >>>>>>>>> RETE FUENTE

        if retentionValues[0] > 0:
            BillCtrl.subaccountMovementRegistry(fullCode = '135515', enterpriseId = enterpriseId, billId = income.id, valueDebit = retentionValues[0],valueCredit = 0, state = 'pending')

        # >>>>>>>>> RETE ICA

        if retentionValues[1] > 0:
            BillCtrl.subaccountMovementRegistry(fullCode = '135518', enterpriseId = enterpriseId, billId = income.id, valueDebit = retentionValues[1],valueCredit = 0, state = 'pending')

        # >>>>>>>>> RETE IVA

        if retentionValues[2] > 0:
            BillCtrl.subaccountMovementRegistry(fullCode = '135517', enterpriseId = enterpriseId, billId = income.id, valueDebit = retentionValues[2],valueCredit = 0, state = 'pending')

        # >>>>>>>>> AUTO RENTION 

        if retentionValues[3] > 0:
            BillCtrl.subaccountMovementRegistry(fullCode = '135595', enterpriseId = enterpriseId, billId = income.id, valueDebit = retentionValues[3],valueCredit = 0, state = 'pending')

        consecutive.current_number += 1
        consecutive.updated_at = now
        consecutive.save()

        return JsonResponse({'status': 'success', 'message': 'Comprobante de ingreso registrado con exito', 'redirect_to': '/clients/incomes'})

def creditNotes(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'clientsCreditNotes'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        notes = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'CreditNote').order_by('-id')
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId= enterpriseId)

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'start_date': '',
            'end_date': '',
            'client_id': 0,
            'concept_id': 0,
            'bill_code': '',
            'note_code': '',
        }

        if 'start_date' in request.GET:
            start_date = request.GET['start_date']
            notes = notes.filter(date_bill__gte = start_date)
            addedFilters += '&start_date='+start_date
            filters['start_date'] = start_date

        if 'end_date' in request.GET:
            end_date = request.GET['end_date']
            notes = notes.filter(date_bill__lte = end_date)
            addedFilters += '&end_date='+end_date

        if 'client_id' in request.GET:
            clientId = request.GET['client_id']
            notes = notes.filter(third_party__id = clientId)
            addedFilters += '&client_id='+clientId
            filters['client_id'] = int(clientId)

        if 'concept_id' in request.GET:
            conceptId = request.GET['concept_id']
            notes = notes.filter(concept_id = conceptId)
            addedFilters += '&concept_id='+conceptId
            filters['concept_id'] = int(conceptId)

        if 'bill_code' in request.GET:
            billCode = request.GET['bill_code']
            notes = notes.filter(bill_id = billCode)
            addedFilters += '&bill_code='+billCode
            filters['bill_code'] = billCode

        if 'note_code' in request.GET:
            noteCode = request.GET['note_code']
            notes = notes.filter(code = noteCode)
            addedFilters += '&note_code='+noteCode
            filters['note_code'] = noteCode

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

        countRows = notes.count()
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        notes = notes[minRank:maxRank]
        
        # END PAGINATION <<<<<<<<<<

        notesData = []

        for note in notes:
            bill = models.Bills.objects.filter(id = note.bill_id).first()
            concept = ''

            if bill != None:

                for noteConcept in NOTE_CONCEPTS:
                    if noteConcept['id'] == note.concept_id:
                        concept = noteConcept['name']

                noteData = UtilsCtrl.getBillTypeCode(note)
                billData = UtilsCtrl.getBillTypeCode(bill)

                # ********* TO DOWNLOAD OF APIDIAN ********

                code = note.code
                pdfCode =  f'NCS-NC{code}.pdf'

                # ******** END ********

                data = {
                    'id': note.id,
                    'date_bill': UtilsCtrl.siimpleDateFormatter(note.date_bill,'date'),
                    'code': noteData['billCode'],
                    'bill': billData['billCode'],
                    'concept': concept,
                    'third_party': UtilsCtrl.getThirdName(note.third_party), 
                    'value': UtilsCtrl.moneyFormatter(note.total, countDecimals),
                    'status': BILL_STATES[note.status],
                    'status_ei': ELECTRONIC_INVOICE_STATUS[note.status_ei] if note.status_ei else '' ,
                    'dian_url': f'https://catalogo-vpfe-hab.dian.gov.co/Document/Details?trackId={note.uuid_ei}' if note.uuid_ei else '',
                    'pdf_apidian': f'http://45.79.28.120:4020/api/invoice/1136881880/{pdfCode}' if note.is_electronic_invoice else '',
                }

                notesData.append(data)
        
        clients = models.ThirdParties.objects.filter(type__icontains = 'Client', enterprise_id = enterpriseId)

        return render(request,'credit_notes/index.html',{'clients_ctrl': 'active','clients_credit_notes_ctrl': 'active', 'notes': notesData, 'clients': clients, 'concepts': NOTE_CONCEPTS,'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters})

def newCreditNote(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'},'clientsCreditNotes'):
            return redirect('clientsCreditNotes')

        enterpriseId = request.session['enterpriseId']
        #ApiDianCtrl.creditNoteGenerate(79,enterpriseId)

        noteConcepts = NOTE_CONCEPTS
        clients = UtilsCtrl.getThirdsList(enterpriseId= enterpriseId, thirdType='Client') 
        today = date.today()
        todayFormat = str(today.year)+'/'+str(today.month)+'/'+str(today.day)

        return render(request,'credit_notes/new.html',{'note_concepts' : noteConcepts, 'clients': clients, 'date': todayFormat})

    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'},'clientsCreditNotes'):
            return redirect('clientsCreditNotes')

        post_data = request.POST
        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()

        i = 1
        while 'note_bill_'+str(i)+'[id]' in post_data:
            if post_data['note_bill_'+str(i)+'[checked]'] == 'true':
                billId = int(post_data['note_bill_'+str(i)+'[id]'])
                concept = int(post_data['note[concept]'])
                bill = models.Bills.objects.get(id = billId)

                # ********* LAST CONSECUTIVE APIDIAN *********

                code = post_data['note[current_number]']

                if bill.is_electronic_invoice:
                    code = ApiDianCtrl.getLastConsecutive(4, "NC" )

                # ********* NOTE REGISTRY *********

                note = models.Bills.objects.create(
                    code = code,
                    code_auto = 1,
                    third_party_id = int(post_data['note[third]']),
                    status = 'active',
                    observation = post_data['note[observations]'],
                    date_bill = post_data['note[date]'],
                    enterprise_id = enterpriseId,
                    type_bill_id = 8,
                    bill_id = billId,
                    created_at = now,
                    updated_at = now,
                    type = 'CreditNote' ,
                    total = float(post_data['note[value]']),
                    concept_id = concept,
                    warehouse_id = bill.warehouse.id
                )

                # ********** UPDATE CONSECUTIVE *********

                consec = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 8).first()
                consec.current_number += 1
                consec.updated_at = now
                consec.save()

                # ********** CANCEL BILL *********

                if concept == 1:
                    accountMovements = models.AccountMovements.objects.filter(bill_id = billId)

                    for movement in accountMovements:
                        if movement.puc_sub_account.full_code == '413595':
                            BillCtrl.accountMovementRegistry(
                                fullCode = '4175', 
                                enterpriseId = enterpriseId,
                                valueDebit = movement.value_credit,
                                valueCredit = 0,
                                billId = note.id,
                                state = movement.state
                            )

                        else:
                            newMovement = models.AccountMovements.objects.create(
                                puc_class = movement.puc_class,
                                puc_group = movement.puc_group,
                                puc_account = movement.puc_account,
                                puc_sub_account = movement.puc_sub_account,
                                puc_third_account = movement.puc_third_account,
                                value_debit = movement.value_credit,
                                value_credit = movement.value_debit,
                                bill_id =  note.id,
                                enterprise_id = enterpriseId,
                                state = movement.state,
                                created_at = now,
                                updated_at = now
                            )

                    stockMovements = models.stockMovements.objects.filter(bill = billId)


                    for movement in stockMovements:
                        StockCtrl.enterStock(serviceId = movement.stock.service.id, count = movement.comes_out,billId = note.id, warehouseId=note.warehouse.id)

                    bill.status = 'canceled'
                    bill.save()

                # ********* BILL SPECIAL DISCOUNT *********

                if concept == 2:
                    BillCtrl.subaccountMovementRegistry(
                        fullCode = '130505', 
                        enterpriseId = enterpriseId,
                        valueDebit = 0,
                        valueCredit = note.total,
                        billId = note.id,
                        state = 'registered' 
                    )
                    BillCtrl.subaccountMovementRegistry(
                        fullCode = '530535', 
                        enterpriseId = enterpriseId,
                        valueDebit = note.total,
                        valueCredit = 0,
                        billId = note.id,
                        state = 'registered' 
                    )

                    bill.status = 'part-payment'
                    bill.total_pay = bill.total_pay + note.total
                    bill.save()

                # ********* BILL RETURNS *********

                if concept == 3:

                    # ******** SERVICES BILL REGISTRY ********

                    j = 1

                    while "note_bill_service_"+str(j)+"[id]" in post_data :

                        serviceBill = models.ServiceBills.objects.create(
                            bill_id = note.id,
                            service_id = post_data["note_bill_service_"+str(j)+"[service_id]"],
                            code = post_data["note_bill_service_"+str(j)+"[code]"],
                            name = post_data["note_bill_service_"+str(j)+"[name]"],
                            count = post_data["note_bill_service_"+str(j)+"[new_count]"],
                            cost_price = post_data["note_bill_service_"+str(j)+"[price]"],
                            created_at = now,
                            updated_at = now,
                            cost_price_tax = post_data["note_bill_service_"+str(j)+"[tax_price]"],
                            total = post_data["note_bill_service_"+str(j)+"[total_tax]"],
                            sub_total = post_data["note_bill_service_"+str(j)+"[total_price]"],
                        )

                        j += 1

                    # ********* STOCK UPDATE ********

                    j = 1

                    while "note_bill_service_"+str(j)+"[id]" in post_data :

                        StockCtrl.enterStock(serviceId = post_data["note_bill_service_"+str(j)+"[service_id]"],count = int(post_data["note_bill_service_"+str(j)+"[new_count]"]),billId = note.id, warehouseId=note.warehouse.id)

                        j += 1

                    # >>>>>>>>> CLIENTES

                    BillCtrl.subaccountMovementRegistry(fullCode = '130505', enterpriseId = enterpriseId, billId = note.id, valueDebit = 0,valueCredit = note.total, state = 'registered')

                    # >>>>>>>>> COMERCIO AL X MAYOR Y MENOR 

                    BillCtrl.subaccountMovementRegistry(fullCode = '413595', enterpriseId = enterpriseId, billId = note.id, valueDebit = post_data['note[taxable_base]'],valueCredit = 0, state = 'registered')

                    # >>>>>>>>> IVA GENERADO 

                    BillCtrl.subaccountMovementRegistry(fullCode = '240801', enterpriseId = enterpriseId, billId = note.id, valueDebit = post_data['note[tax_price]'],valueCredit = 0, state = 'registered')

                    # >>>>>>>>>> MCIA NO FAB

                    j = 1

                    value = 0

                    while "note_bill_service_"+str(j)+"[id]" in post_data :

                        service = models.Services.objects.get(id = post_data["note_bill_service_"+str(j)+"[service_id]"])

                        value += service.cost_price * float(post_data["note_bill_service_"+str(j)+"[new_count]"])

                        j += 1 

                    BillCtrl.subaccountMovementRegistry(fullCode = '143501', enterpriseId = enterpriseId, billId = note.id, valueDebit = value,valueCredit = 0, state = 'registered')

                    BillCtrl.subaccountMovementRegistry(fullCode = '613595', enterpriseId = enterpriseId, billId = note.id, valueDebit = 0,valueCredit = value, state = 'registered')

                    # >>>>>>>>>> RETENTIONS

                    j = 0

                    while 'note_retention_'+str(j)+'[id]' in post_data:

                        account = ''
                        value = 0
                        retention = models.RetentionBills.objects.filter( retention_id = post_data['note_retention_'+str(j)+'[id]'], bill_id = billId ).first()

                        # >>>>>>>>> RETE FUENTE

                        if retention.retention_type == 0:

                            account = '135515'
                            value = post_data['note_retention_'+str(j)+'[value]']

                        # >>>>>>>>> RETE ICA

                        if retention.retention_type == 1:

                            account = '135518'
                            value = post_data['note_retention_'+str(j)+'[value]']

                        # >>>>>>>>> RETE IVA

                        if retention.retention_type == 2:

                            account = '135517'
                            value = post_data['note_retention_'+str(j)+'[value]']

                        BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterpriseId, billId = note.id, valueDebit = 0,valueCredit = value, state = 'registered')

                        j += 1    

                    bill.status = 'part-payment'
                    bill.total_pay = bill.total_pay + note.total
                    bill.save()

                print(f'Is EI : {bill.is_electronic_invoice}')
                print(f'EnterpriseId: {enterpriseId}')
                if bill.is_electronic_invoice:
                    ApiDianCtrl.creditNoteGenerate(note.id,enterpriseId)

            i += 1

        return JsonResponse({'status': 'success', 'message': 'Nota crédito registrada con exito.', 'redirect_to': '/clients/credit_notes'})

def creditNotesCSV(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'clientsCreditNotes'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        notes = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'CreditNote').order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'start_date': '',
            'end_date': '',
            'client_id': 0,
            'concept_id': 0,
            'bill_code': '',
            'note_code': '',
        }

        if 'start_date' in request.GET:
            start_date = request.GET['start_date'] 
            notes = notes.filter(date_bill__gte = start_date)
            addedFilters += '&start_date='+start_date
            filters['start_date'] = start_date

        if 'end_date' in request.GET:
            end_date = request.GET['end_date'] 
            notes = notes.filter(date_bill__lte = end_date)
            addedFilters += '&end_date='+end_date

        if 'client_id' in request.GET:
            clientId = request.GET['client_id'] 
            notes = notes.filter(third_party__id = clientId)
            addedFilters += '&client_id='+clientId
            filters['client_id'] = int(clientId)

        if 'concept_id' in request.GET:
            conceptId = request.GET['concept_id'] 
            notes = notes.filter(concept_id = conceptId)
            addedFilters += '&concept_id='+conceptId
            filters['concept_id'] = int(conceptId)

        if 'bill_code' in request.GET:
            billCode = request.GET['bill_code'] 
            notes = notes.filter(bill_id = billCode)
            addedFilters += '&bill_code='+billCode
            filters['bill_code'] = billCode

        if 'note_code' in request.GET:
            noteCode = request.GET['note_code'] 
            notes = notes.filter(code = noteCode)
            addedFilters += '&note_code='+noteCode
            filters['note_code'] = noteCode 

        # END FILTERS <<<<<<<<<

        columns = [
            'Fecha','Nota Credito No.','Concepto','Factura','Cliente','Valor','Fecha creación','Fecha Actualizado'
        ]
        rows = []

        for note in notes:
            bill = models.Bills.objects.get(id = note.bill_id)
            concept = ''

            for noteConcept in NOTE_CONCEPTS:
                if noteConcept['id'] == note.concept_id:
                    concept = noteConcept['name']

            rows.append([
                "{0:%Y-%m-%d}".format(note.date_bill),
                'NC ' + str(note.code),
                concept,
                bill.code,
                note.third_party.business_name,
                note.total,
                "{0:%Y-%m-%d %H:%M}".format(note.created_at),
                "{0:%Y-%m-%d %H:%M}".format(note.updated_at)
            ]) 
        
        response = BillCtrl.exportExcel(title = 'credit_notes', columns = columns, rows = rows)
    
        return response

def showCreditNote(request,noteId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_show'},'clientsCreditNotes'):
            return redirect('clientsCreditNotes')

        note = models.Bills.objects.get(id = noteId)

        concept = ''
        
        for noteConcept in NOTE_CONCEPTS:
            if note.concept_id == noteConcept['id']:
                concept = noteConcept['name']

        noteData = {
            'id': note.id,
            'code': 'NC - ' + str(note.code),
            'client': UtilsCtrl.getThirdName(note.third_party),
            'date': "{0:%Y-%m-%d}".format(note.date_bill),
            'concept': concept,
            'observation': note.observation,
            'subtotal': note.taxable_base,
            'total': note.total,
        }

        bill = models.Bills.objects.get(id = note.bill_id)

        billData = {
            'code': bill.prefix.prefix + ' - ' + bill.code if bill.prefix != None else bill.code,
            'date': "{0:%Y-%m-%d}".format(bill.date_bill),
            'total': bill.total
        }

        servicesBill = models.ServiceBills.objects.filter(bill_id = note.id)

        servicesData = []

        for serviceBill in servicesBill:
            data = {
                'barcode': serviceBill.code,
                'name': serviceBill.name,
                'bill_count': int(serviceBill.count),
                'price': serviceBill.cost_price,
                'price_tax': serviceBill.cost_price_tax,
                'total': serviceBill.total
            }

            servicesData.append(data)
        
        accountMovements = models.AccountMovements.objects.filter(bill_id = note.id)
        pendingMovements = models.AccountMovements.objects.filter(bill_id = note.id)

        totalDebit = models.AccountMovements.objects.filter(bill_id = note.id).aggregate(total = Sum('value_debit'))
        totalCredit = models.AccountMovements.objects.filter(bill_id = note.id).aggregate(total = Sum('value_credit'))

        return render(request,'credit_notes/show.html',{'note':noteData, 'bill': billData,'servicesBill': servicesData,'accountMovements': accountMovements, 'pendingMovements': pendingMovements, 'totalDebit': totalDebit,'totalCredit': totalCredit})

def incomesIndex(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'incomes'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        incomes = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'Income').order_by('-id')
        incomesData = []
        consecutive = models.Consecutives.objects.filter(type_bill=10, enterprise_id = enterpriseId).first()
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId= enterpriseId)

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'per_page': 10,
            'bill_id': '',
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

        if 'bill_id' in request.GET:
            billId = int(request.GET['bill_id'])
            incomes = incomes.filter(bill_id = billId)
            addedFilters += '&bill_id='+str(billId)
            filters['bill_id'] = billId

        maxRank = page * perPage
        minRank = maxRank - perPage

        countRows = incomes.count()
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        incomes = incomes[minRank:maxRank]
        
        # END PAGINATION <<<<<<<<<<

        for income in incomes:
            paymentBill = models.BillPayments.objects.filter(payment_bill_id = income.id).first()

            if income.status == 'canceled':
                billData = {'billCode': ''}

            else:
                if paymentBill != None:
                    bill = models.Bills.objects.get(id = paymentBill.bill_id)
                else:
                    bill = models.Bills.objects.get(id = income.bill_id)

                billData = UtilsCtrl.getBillTypeCode(bill)

            incomeData = UtilsCtrl.getBillTypeCode(income)

            data = {
                'id': income.id,
                'code': incomeData['billCode'],
                'third_party': UtilsCtrl.getThirdName(income.third_party), 
                'date_bill': UtilsCtrl.siimpleDateFormatter(income.date_bill,'date'),
                'bill': billData['billCode'],
                'amount': UtilsCtrl.moneyFormatter(income.total, countDecimals),
                'status': BILL_STATES[income.status]
            }

            incomesData.append(data)

        return render(request,'incomes/index.html',{'incomes_expenses_ctrl': 'active','clients_incomes_ctrl': 'active', 'incomes': incomesData, 'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters})


def incomeEdit(request, incomeId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'},'incomes'):
            return redirect('incomes')

        enterpriseId = request.session['enterpriseId']
        income = models.Bills.objects.get(id = incomeId)
        incomeSerializer = serializers.BillsSerializer(income)
        payments = models.Payments.objects.filter(bill_id = incomeId)
        paymentsData = []

        for payment in payments:
            paymentSerializer = serializers.PaymentsSerializer(payment)
            paymentsData.append(paymentSerializer.data)

        client = models.ThirdParties.objects.get(id = income.third_party.id)
        clientSerializer = serializers.ThirdPartiesSerializer(client)

        #clients = models.ThirdParties.objects.filter(type__icontains = 'Client', enterprise_id = enterpriseId)
        clients= UtilsCtrl.getThirdsList(enterpriseId = enterpriseId, thirdType='Client')

        billData = []
        paymentBills = models.BillPayments.objects.filter(payment_bill_id = income.id)

        for paymentBill in paymentBills:

            bill = models.Bills.objects.get(id = paymentBill.bill_id)
            data = {
                'id': bill.id,
                'prefix': bill.prefix.prefix if bill.prefix != None else '',
                'code': bill.code,
                'date_due': "{0:%Y-%m-%d %H:%M}".format(bill.date_due),
                'total': bill.total,
                'ballance': paymentBill.pending,
                'client': bill.third_party.business_name,
                'json': json.dumps(serializers.BillsSerializer(bill).data),
            }

            retentionsBill = models.RetentionBills.objects.filter(bill_id = bill.id).union(models.RetentionBills.objects.filter(bill_reference_id = bill.id))
            retentionsData = []

            accountMovements= models.AccountMovements.objects.filter(bill_id = income.id)
            pendingMovements = models.AccountMovements.objects.filter(bill_id = income.id)

            totalDebit = models.AccountMovements.objects.filter(bill_id = income.id).aggregate(total = Sum('value_debit'))
            totalCredit = models.AccountMovements.objects.filter(bill_id = income.id).aggregate(total = Sum('value_credit'))

            servicesBill = models.ServiceBills.objects.filter(bill_id = bill.id, tax_name__icontains = 'Iva')

            totalIva = 0

            for serviceBill in servicesBill:
                serviceCostPrice = serviceBill.cost_price - (serviceBill.cost_price * serviceBill.discount / 100)
                totalIva += serviceBill.count * serviceCostPrice * serviceBill.percentage / 100

            data.update({'total_iva': totalIva})

            totalRetentions = 0

            for retentionBill in retentionsBill:
                retention = models.Retentions.objects.get(id = retentionBill.retention_id)
                retentionsData.append(
                    {
                        'id': retention.id,
                        'name': retention.name,
                        'value': retentionBill.value,
                        'percentage': retentionBill.percentaje,
                        'type': retentionBill.retention_type,
                    }
                )
                totalRetentions += retentionBill.value
        
            data.update({'ballance': data['ballance'] - totalRetentions})

            if retentionsBill.count() == 0:
                incomesBill = models.Bills.objects.filter(bill_id = bill.id, type = 'Income')

                for incomeBill in incomesBill:
                    retentionsBill = models.RetentionBills.objects.filter(bill_id = incomeBill.id)

                    if income.id != incomeBill.id:

                        for retentionBill in retentionsBill:
                            retention = models.Retentions.objects.get(id = retentionBill.retention_id)
                            retentionsData.append(
                                {
                                    'name': retention.name,
                                    'value': retentionBill.value
                                }
                            )

            data.update({'retentions': json.dumps(retentionsData)})

            billData.append(data)
        
        else:
            accountMovements = []
            pendingMovements = []
            totalDebit = ''
            totalCredit = ''


        retentionsIncome = models.RetentionBills.objects.filter(bill_id = income.id)
        retentionsIncomeSerializer = serializers.RetentionBillsSerializer(retentionsIncome, many=True)

        return render(request, 'incomes/new.html',{'clients_ctrl': 'active','clients_incomes_ctrl': 'active', 'incomeEdit': True, 'income': incomeSerializer.data, 'payments': json.dumps(paymentsData), 'clientData': clientSerializer.data, 'clientId': client.id, 'clients': clients, 'bills': billData, 'accountMovements': accountMovements, 'pendingMovements': pendingMovements, 'totalDebit': totalDebit,'totalCredit': totalCredit, 'retentionsIncome': json.dumps(retentionsIncomeSerializer.data),'income_json':json.dumps(incomeSerializer.data)})

    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_edit'},'incomes'):
            return redirect('incomes')

        enterpriseId = request.session['enterpriseId']
        post_data = request.POST

        total = float(post_data['subtotal_incomes'])
        now = UtilsCtrl.getTimeData()
        countDecimals = int(UtilsCtrl.getCountDecimals(enterpriseId))

        income = models.Bills.objects.get(id = incomeId)

        income.status = 'available'
        income.date_bill = post_data['income_date_due']
        income.updated_at = now
        income.total = post_data['subtotal_incomes']
        income.subtotal = post_data['subtotal_incomes']
        income.total_pay = post_data['subtotal_incomes']
        income.taxable_base = post_data['subtotal_incomes']

        income.save()

        models.Payments.objects.filter(bill_id = income.id).delete()
        models.AccountMovements.objects.filter(bill_id = income.id).delete()
        models.RetentionBills.objects.filter(bill_id = income.id).delete()

        i = 1

        while 'income_payment_method_'+str(i) in post_data:
            models.Payments.objects.create(
                method_id = post_data['income_payment_method_'+str(i)],
                transaction_number = post_data['pay_number_payment_method_'+str(i)] if 'pay_number_payment_method_'+str(i) in post_data and  post_data['pay_number_payment_method_'+str(i)] != '' else None,
                account = post_data['account_payment_method_'+str(i)],
                ammount = post_data['total_pay_payment_method_'+str(i)],
                bill_id = income.id,
                created_at = now,
                updated_at = now
            )
            BillCtrl.thirdaccountMovementRegistry(fullCode=post_data['account_payment_method_'+str(i)],enterpriseId=enterpriseId,valueDebit=float(post_data['total_pay_payment_method_'+str(i)]),valueCredit=0,billId=income.id,state='registered')
            i += 1
                
        totalTemp = total

        paymentBills = models.BillPayments.objects.filter(payment_bill_id = income.id)

        for paymentBill in paymentBills:
            bill = models.Bills.objects.get(id = paymentBill.bill_id)
            bill.total_pay = bill.total_pay - paymentBill.value
            bill.save()
        
        paymentBills.delete()
        
        countBills = 0
        i = 1
        
        while 'bill_id_'+str(i) in post_data:
            countBills += 1
            i += 1

        i = countBills

        retentionValues = {0:0,1:0,2:0,3:0}

        while i > 0:
            if post_data['bill_ckeck_value_'+str(i)] == '1':
                bill = models.Bills.objects.get(id = post_data['bill_id_'+str(i)])
                bill_id = post_data['bill_id_'+str(i)]
                billTotalRetention = 0
                row = 1

                if totalTemp > 0:
                    while 'bill_retention_' + str(i) + '_row_' + str(row) + '[reference]' in post_data:
                        print('bill_retention_' + str(i) + '_row_' + str(row) + '[reference]')
                        baseName = 'bill_retention_' + str(i) + '_row_' + str(row)
                        if post_data[baseName + '[reference]'] == 'income':

                            models.RetentionBills.objects.create(
                                retention_id = post_data[baseName + '[id]'],
                                bill_id = income.id, 
                                bill_reference_id = bill_id,
                                retention_type = post_data[baseName + '[type]'],
                                percentaje = post_data[baseName + '[percentage]'],
                                value = post_data[baseName + '[total]'],
                                created_at = now,
                                updated_at = now,
                            )

                            retentionValues[int(post_data[baseName + '[type]'])] += float(post_data[baseName + '[total]'])
                            billTotalRetention += float(post_data[baseName + '[total]'])

                        row += 1

                    pending = round(float(post_data['bill_pending_'+str(i)]) - billTotalRetention,countDecimals)
                    value = 0

                    if  totalTemp >= pending:
                        bill.total_pay = bill.total_pay + pending
                        bill.status= 'paid'
                        totalTemp -= pending
                        value = pending
                    else:
                        bill.total_pay = bill.total_pay + totalTemp
                        bill.status= 'part-payment'
                        value = totalTemp
                        totalTemp = 0 
                    
                    billPayment = models.BillPayments.objects.create(
                        payment_bill_id = income.id ,
                        bill_id = bill.id ,
                        value = value, 
                        pending = pending, 
                        created_at = now, 
                        updated_at = now
                    )

                    total += billTotalRetention 

                bill.save()

            i -= 1
        
        print('****** RETENTION VALUES ******')
        print(retentionValues)

        BillCtrl.subaccountMovementRegistry(fullCode='130505',enterpriseId=enterpriseId,valueDebit=0,valueCredit=total,billId=income.id,state='registered')

        # >>>>>>>>> RETE FUENTE

        if retentionValues[0] > 0:
            BillCtrl.subaccountMovementRegistry(fullCode = '135515', enterpriseId = enterpriseId, billId = income.id, valueDebit = retentionValues[0],valueCredit = 0, state = 'pending')

        # >>>>>>>>> RETE ICA

        if retentionValues[1] > 0:
            BillCtrl.subaccountMovementRegistry(fullCode = '135518', enterpriseId = enterpriseId, billId = income.id, valueDebit = retentionValues[1],valueCredit = 0, state = 'pending')

        # >>>>>>>>> RETE IVA

        if retentionValues[2] > 0:
            BillCtrl.subaccountMovementRegistry(fullCode = '135517', enterpriseId = enterpriseId, billId = income.id, valueDebit = retentionValues[2],valueCredit = 0, state = 'pending')

        # >>>>>>>>> AUTO RENTION 

        if retentionValues[3] > 0:
            BillCtrl.subaccountMovementRegistry(fullCode = '135595', enterpriseId = enterpriseId, billId = income.id, valueDebit = retentionValues[3],valueCredit = 0, state = 'pending')

        return JsonResponse({'status': 'success', 'message': 'Comprobante de ingreso actualizado con exito', 'redirect_to': '/clients/incomes'})


def incomeDelete(request, incomeId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_delete'},'incomes'):
            return redirect('incomes')

        now = UtilsCtrl.getTimeData()

        income = models.Bills.objects.get(id = incomeId)
        paymentBills = models.BillPayments.objects.filter(payment_bill_id = income.id)

        for paymentBill in paymentBills:

            bill = models.Bills.objects.get(id = paymentBill.bill_id)
            bill.total_pay -= paymentBill.value
            
            if bill.total_pay == 0:
                bill.status= 'outstanding'
            else:
                bill.status= 'part-payment'

            bill.save()

        paymentBills.delete()

        income.status = 'canceled'
        income.updated_at = now

        income.save()


        models.Payments.objects.filter(bill_id = income.id).delete()
        models.AccountMovements.objects.filter(bill_id = income.id).delete()
        models.RetentionBills.objects.filter(bill_id = income.id).delete()

        return JsonResponse({'status': 'success', 'message': 'Se ha anulado el comprobante de ingreso', 'redirect_to': '/clients/incomes'})


def incomeExportCSV(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'incomes'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        incomes = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'Income').exclude( status = 'canceled' ).order_by('-id')
        consecutive = models.Consecutives.objects.filter(type_bill=10, enterprise_id = enterpriseId).first()

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'per_page': 10,
        }

        # END FILTERS <<<<<<<<<

        columns = [
            'Numero de cobro','Cliente','Fecha Cobro','Factura Asociada','Valor','Estado','Fecha creación','Fecha Actualizado'
        ]
        rows = []

        for income in incomes:
            bill = models.Bills.objects.get(id = income.bill_id)

            rows.append([
                consecutive.prefix + str(income.code),
                income.third_party.business_name,
                "{0:%Y-%m-%d}".format(income.date_bill),
                bill.prefix.prefix + ' ' + str(bill.code) if bill.prefix != None else str(bill.code),
                income.total,
                income.status,
                "{0:%Y-%m-%d %H:%M}".format(income.created_at),
                "{0:%Y-%m-%d %H:%M}".format(income.updated_at),
            ])

        response = BillCtrl.exportExcel(title = 'incomes', columns = columns, rows = rows)

        return response

def incomesByBill(request,bill_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        paymentsBill = models.BillPayments.objects.filter(bill_id = bill_id)
        incomes = [] 

        for paymentBill in paymentsBill:
            incomes.append(models.Bills.objects.get(id = paymentBill.payment_bill_id))

        incomesData = []
        consecutive = models.Consecutives.objects.filter(type_bill=10, enterprise_id = enterpriseId).first()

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

        countRows = len(incomes)
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        incomes = incomes[minRank:maxRank]

        # END PAGINATION <<<<<<<<<<

        total = 0
        pending = 0

        bill = models.Bills.objects.get(id = bill_id)
        total = bill.total_pay
        pending = bill.total - bill.total_pay
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)
        total = UtilsCtrl.moneyFormatter(total, countDecimals)
        pending = UtilsCtrl.moneyFormatter(pending, countDecimals)

        for income in incomes:
            data = {
                'id': income.id,
                'code': consecutive.prefix + str(income.code),
                'client': income.third_party.business_name,
                'date': "{0:%Y-%m-%d}".format(income.date_bill),
                'bill': bill.prefix.prefix + ' ' + str(bill.code) if bill.prefix != None else str(bill.code),
                'amount': income.total,
                'status': income.status,
            }

            incomesData.append(data)

        return render(request,'incomes/by-bill.html',{'clients_ctrl': 'active','clients_incomes_ctrl': 'active', 'incomes': incomesData, 'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters, 'total': total, 'pending': pending})


def incomeShow(request,incomeId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_show'},'incomes'):
            return redirect('incomes')

        enterpriseId = request.session['enterpriseId']
        income = models.Bills.objects.get(id = incomeId)
        paymentBills = models.BillPayments.objects.filter(payment_bill_id = income.id)
        billsData = []
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId= enterpriseId)

        for paymentBill in paymentBills:
            bill = models.Bills.objects.get(id = paymentBill.bill_id)
            billCode = UtilsCtrl.getBillTypeCode(bill)
            data = {
                'id': bill.id,
                'code': billCode['billCode'],
                'date_due': "{0:%Y-%m-%d %H:%M}".format(bill.date_due),
                'total': UtilsCtrl.moneyFormatter(value=bill.total,countDecimals=countDecimals),
                'ballance': paymentBill.pending,
                'client': bill.third_party.business_name,
                'json': json.dumps(serializers.BillsSerializer(bill).data)
            }

            billsData.append(data)

        paymentMethods = models.Payments.objects.filter(bill_id = incomeId)
        paymentsData = []

        for payment in paymentMethods:
            name = ''

            for paymentName in PAYMENT_METHODS:
                if paymentName['id'] == payment.method_id:
                    name = paymentName['name']

            data = {
                'method': name,
                'ammount': payment.ammount,
                'tnumber': payment.transaction_number if payment.transaction_number != None else '',
            }

            paymentsData.append(data)

        totalRetentions = 0
        retentions = models.RetentionBills.objects.filter(bill_id = incomeId)

        for retention in retentions:
            totalRetentions += retention.value

        accountMovements= models.AccountMovements.objects.filter(bill_id = income.id)
        pendingMovements = models.AccountMovements.objects.filter(bill_id = income.id)

        totalDebit = models.AccountMovements.objects.filter(bill_id = income.id).aggregate(total = Sum('value_debit'))
        totalCredit = models.AccountMovements.objects.filter(bill_id = income.id).aggregate(total = Sum('value_credit'))

        retentionsBill = models.RetentionBills.objects.filter(bill_id = incomeId)
        retentionData = []

        for retention in retentionsBill:
            billReference = models.Bills.objects.get(id = retention.bill_reference.id)
            billReferenceData= UtilsCtrl.getBillTypeCode(billReference)
            temp = {
                'type':RETENTION_TYPES[retention.retention_type],
                'bill':billReferenceData['billCode'],
                'retention':retention.retention.name,
                'percentage':retention.percentaje,
                'total':retention.value,
            }

            retentionData.append(temp)

        return render(request,'incomes/show.html',{'income': income, 'prefix': 'CI', 'bills': billsData, 'paymentMethods': paymentsData,'totalRetentions':totalRetentions,'accountMovements': accountMovements,'totalDebit': totalDebit,'totalCredit':totalCredit, 'retentionsBill': retentionData})

def toPayBills(request, clientId):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        bills = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'BillSale', status = 'outstanding', third_party_id = clientId) | models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'BillSale', status = 'part-payment', third_party_id = clientId)
        bills = bills.order_by('-id')

        billData = []
        income = { 'total':0, }
        countDecimals = int(UtilsCtrl.getCountDecimals(enterpriseId))
        
        for bill in bills:
            data = {
                'id': bill.id,
                'prefix': bill.prefix.prefix if bill.prefix != None else '',
                'code': bill.code,
                'date_due': "{0:%Y-%m-%d %H:%M}".format(bill.date_due) if bill.date_due else '',
                'total': bill.total,
                'ballance': round(bill.total - bill.total_pay,countDecimals),
                'client': bill.third_party.business_name,
                'status': bill.status,
                'json': json.dumps(serializers.BillsSerializer(bill).data)
            }

            retentionsBill = models.RetentionBills.objects.filter(bill_id = bill.id).union(models.RetentionBills.objects.filter(bill_reference_id = bill.id))
            retentionsData = []
            totalRetentions = 0

            for retentionBill in retentionsBill:
                retention = models.Retentions.objects.get(id = retentionBill.retention_id)
                retentionsData.append(
                    {
                        'id': retention.id,
                        'name': retention.name,
                        'value': retentionBill.value,
                        'percentage': retentionBill.percentaje,
                        'type': retentionBill.retention_type
                    }
                )

                totalRetentions += retentionBill.value
            
            data.update({'ballance': data['ballance'] - totalRetentions})

            if retentionsBill.count() == 0:
                incomesBill = models.Bills.objects.filter(bill_id = bill.id, type = 'Income')

                for incomeBill in incomesBill:
                    retentionsBill = models.RetentionBills.objects.filter(bill_id = incomeBill.id)

                    for retentionBill in retentionsBill:
                        retention = models.Retentions.objects.get(id = retentionBill.retention_id)
                        retentionsData.append(
                            {
                                'name': retention.name,
                                'value': retentionBill.value
                            }
                        )

            data.update({'retentions': json.dumps(retentionsData)})

            income['total'] += data['ballance']

            servicesBill = models.ServiceBills.objects.filter(bill_id = bill.id, tax_name__icontains = 'Iva')

            totalIva = 0

            for serviceBill in servicesBill:
                serviceCostPrice = serviceBill.cost_price - (serviceBill.cost_price * serviceBill.discount / 100)
                totalIva += serviceBill.count * serviceCostPrice * serviceBill.percentage / 100

            data.update({'total_iva': totalIva})

            billData.append(data)

        return JsonResponse({'bills': billData}) 

def incomeBills(request, incomeId):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']

        paymentBills = models.BillPayments.objects.filter(payment_bill_id = incomeId)
        billData = []
        income = { 'total':0, }
        countDecimals = int(UtilsCtrl.getCountDecimals(enterpriseId))
        
        for paymentBill in paymentBills:
            bill = models.Bills.objects.get(id = paymentBill.bill.id)
            countPaymentsBill = models.BillPayments.objects.filter(bill_id = bill.id).count()
            data = {
                'id': bill.id,
                'prefix': bill.prefix.prefix if bill.prefix != None else '',
                'code': bill.code,
                'date_due': "{0:%Y-%m-%d %H:%M}".format(bill.date_due),
                'total': bill.total,
                'ballance': round(paymentBill.pending,countDecimals),
                'client': bill.third_party.business_name,
                'json': json.dumps(serializers.BillsSerializer(bill).data),
                'status': bill.status,
                'value': round(paymentBill.value,countDecimals),
                'count_payments': countPaymentsBill,
            }

            retentionsBill = models.RetentionBills.objects.filter(bill_id = bill.id).union(models.RetentionBills.objects.filter(bill_reference_id = bill.id).exclude(bill_id = incomeId))
            retentionsData = []
            totalRetentions = 0

            for retentionBill in retentionsBill:
                retention = models.Retentions.objects.get(id = retentionBill.retention_id)
                retentionsData.append(
                    {
                        'id': retention.id,
                        'name': retention.name,
                        'value': retentionBill.value,
                        'percentage': retentionBill.percentaje,
                        'type': retentionBill.retention_type
                    }
                )

            data.update({'retentions': json.dumps(retentionsData)})

            retentionsBillIncome = models.RetentionBills.objects.filter(bill_id = incomeId, bill_reference_id = bill.id)

            servicesBill = models.ServiceBills.objects.filter(bill_id = bill.id, tax_name__icontains = 'Iva')
            retentionsIncomeData = []
            
            for retentionBillIncome in retentionsBillIncome:
                retention = models.Retentions.objects.get(id = retentionBillIncome.retention_id)
                retentionsIncomeData.append(
                    {
                        'id': retention.id,
                        'name': retention.name,
                        'value': retentionBillIncome.value,
                        'percentage': retentionBillIncome.percentaje,
                        'type': retentionBillIncome.retention_type
                    }
                )
                totalRetentions += retentionBillIncome.value

            data.update({'ballance': data['ballance'] + totalRetentions})

            income['total'] += data['ballance']

            data.update({'retentions_income': json.dumps(retentionsIncomeData)})

            totalIva = 0

            for serviceBill in servicesBill:
                serviceCostPrice = serviceBill.cost_price - (serviceBill.cost_price * serviceBill.discount / 100)
                totalIva += serviceBill.count * serviceCostPrice * serviceBill.percentage / 100

            data.update({'total_iva': totalIva})

            billData.append(data)

        return JsonResponse({'bills': billData})

def debitNotes(request):

    if request.method == 'GET':

        return render(request,'debit_notes/index.html',{'clients_ctrl': 'active','clients_debit_notes_ctrl': 'active'})

def newDebitNote(request):

    if request.method == 'GET':

        return render(request,'debit_notes/new.html',{'clients_ctrl': 'active','clients_debit_notes_ctrl': 'active'})
    
    if request.method == 'POST':

        postData = request.POST
        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        warehouse = int(postData["debit_note[warehouse_id]"])

        code = postData["debit_note[code]"]

        # ****** CONSECUTIVE NOTE ELECTRONIC *********

        bill = models.Bills.objects.get(id = postData["debit_note[bill_id]"])

        if bill.is_electronic_invoice:
            code = ApiDianCtrl.getLastConsecutive(5, "ND" )

        # ********** END *********

        noteData = {
            "code" : code,
            "third_party" : postData["debit_note[third_id]"],
            "address" : postData["debit_note[address]"],
            "email" : postData["debit_note[email]"],
            "date_bill" : datetime.strptime(postData["debit_note[date]"],'%Y-%m-%d'),
            "seller" : postData["debit_note[seller_id]"],
            "type" : "DebitNote",
            "enterprise_id" : enterpriseId, 
            "created_at": now,
            "updated_at": now,
            'status':'outstanding', 
            'observation': postData["debit_note[observation]"],
            'services':None, 
            'list_default_client':None, 
            'type_bill_id':None, 
            'provider_id':None,
            'state': None, 
            'total': postData["debit_note[total]"],
            'subtotal': postData["debit_note[subtotal]"],
            'discount': postData["debit_note[discount]"],
            'total_pay': 0,
            'taxable_base': postData["debit_note[taxable_base]"],
            "warehouse": warehouse, 
            'bill_id': postData["debit_note[bill_id]"],
        }

        noteSerializer = serializers.BillsSerializer(data = noteData)
        if noteSerializer.is_valid():
            noteSerializer.save()
            
            i = 1
            value = 0

            while "debit_note[service_bills_attributes]["+str(i)+"][service_id]" in postData:
                param = "debit_note[service_bills_attributes]["+str(i)+"]"
                service = models.Services.objects.get(id = postData[param+"[service_id]"])
                tax = models.Taxes.objects.get(id = postData[param+"[tax_id]"])
                service_data = {
                    'bill':noteSerializer.data['id'], 
                    'service': postData[param+"[service_id]"],
                    'code': service.code,
                    'name': postData[param+"[name]"],
                    'tax_id': tax.id,
                    'tax_name': tax.name, 
                    'percentage': tax.percentage, 
                    'discount': postData[param+"[discount]"],
                    'count': postData[param+"[count]"],
                    'cost_price': postData[param+"[cost_price]"],
                    'barcode': service.barcode,
                    'row_id': i,
                    'created_at': now, 
                    'updated_at': now, 
                    'cost_price_tax': postData[param+"[cost_price_tax]"],
                    'total': postData[param+"[total]"],
                    'sub_total': postData[param+"[sub_total]"],
                    'cost_price_with_discount': postData[param+"[cost_price_with_discount]"],
                    'average_price': service.average_price,
                }

                serviceBillsSerializer = serializers.ServiceBillsSerializer(data = service_data)

                if serviceBillsSerializer.is_valid():
                    serviceBillsSerializer.save()
                    StockCtrl.comesOutStock(serviceId = service.id,count = int(postData[param+"[count]"]),billId = noteSerializer.data['id'], warehouseId= warehouse)
                else:
                    return JsonResponse({'status':'error','message': serviceBillsSerializer.errors})
                
                value += service.average_price * float(postData[param+"[count]"])

                i += 1
        
            consecutive = models.Consecutives.objects.filter(type_bill=9,enterprise_id = enterpriseId).first()
            consecutive.current_number += 1
            consecutive.save()
        
            # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

            enterpriseId = request.session['enterpriseId']

            # >>>>>>>>> CLIENTES

            BillCtrl.subaccountMovementRegistry(fullCode = '130505', enterpriseId = enterpriseId, billId = noteSerializer.data['id'], valueDebit = postData["debit_note[total_pay]"],valueCredit = 0, state = 'registered')

            # >>>>>>>>> COMERCIO AL X MAYOR Y MENOR 

            BillCtrl.subaccountMovementRegistry(fullCode = '413595', enterpriseId = enterpriseId, billId = noteSerializer.data['id'], valueDebit = 0,valueCredit = postData["debit_note[taxable_base]"], state = 'registered')

            # >>>>>>>>> IVA GENERADO 

            BillCtrl.subaccountMovementRegistry(fullCode = '240801', enterpriseId = enterpriseId, billId = noteSerializer.data['id'], valueDebit = 0,valueCredit = float(postData["debit_note[total]"]) - float(postData["debit_note[taxable_base]"]), state = 'registered')

            # >>>>>>>>>> MCIA NO FAB

            BillCtrl.subaccountMovementRegistry(fullCode = '143501', enterpriseId = enterpriseId, billId = noteSerializer.data['id'], valueDebit = 0,valueCredit = value, state = 'registered')

            BillCtrl.subaccountMovementRegistry(fullCode = '613595', enterpriseId = enterpriseId, billId = noteSerializer.data['id'], valueDebit = value,valueCredit = 0, state = 'registered')

            retentionsBill = models.RetentionBills.objects.filter(bill_id = postData["debit_note[bill_id]"])

            for retention in retentionsBill:

                if 'debit_note[retention]['+str(retention.retention_type)+'][value]' in postData:
                    
                    retention_data = {
                        "retention_type": retention.retention_type,
                        "retention": retention.retention.id,
                        "percentaje": retention.percentaje,
                        "value": postData['debit_note[retention]['+str(retention.retention_type)+'][value]'],
                        "bill": noteSerializer.data['id'],
                        "created_at": now,
                        "updated_at": now,
                    }

                    retentionSerializer = serializers.RetentionBillsSerializer(data = retention_data)

                    if retentionSerializer.is_valid():
                        retentionSerializer.save()
                    else:
                        return JsonResponse({'status':'error','message': retentionSerializer.errors})

                    value = float(postData['debit_note[retention][' + str(retention.retention_type) + '][value]'])

                    # >>>>>>>>> RETE FUENTE

                    if retention.retention_type == 0:
                        account = '135515'
            
                    # >>>>>>>>> RETE ICA

                    if retention.retention_type == 1:
                        account = '135518'

                    # >>>>>>>>> RETE IVA

                    if retention.retention_type == 2:
                        account = '135517'

                    # >>>>>>>>> AUTO RENTION 
                    if retention.retention_type == 3:
                        account = '135595'

                    BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterpriseId, billId = noteSerializer.data['id'], valueDebit = value,valueCredit = 0, state = 'registered')
            
            bill = models.Bills.objects.get(id = noteSerializer.data['bill_id'])
            print(f'Is EI : {bill.is_electronic_invoice}')
            print(f'EnterpriseId: {enterpriseId}')
            if bill.is_electronic_invoice:
                ApiDianCtrl.debitNoteGenerate(noteSerializer.data['id'],enterpriseId)
            
            return JsonResponse({'status': 'success', 'message': 'Nota débito creada con exito', 'redirect_to': '/clients/debit_notes'})

        return JsonResponse({'status': 'error', 'message': noteSerializer.errors})
    
def getDebitNotes(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        debitNotes = models.Bills.objects.filter(enterprise_id = enterpriseId,type = 'DebitNote' ).order_by('-id')
        countDecimals =  UtilsCtrl.getCountDecimals(enterpriseId)
        debitNotesData = []
        for debitNote in debitNotes:
            noteCode = UtilsCtrl.getBillTypeCode(bill=debitNote)

            billCode= {
                'billCode': 'N/A'
            }

            if debitNote.bill_id != None:
                bill = models.Bills.objects.get(id = debitNote.bill_id)
                billCode = UtilsCtrl.getBillTypeCode(bill=bill)


            # ********* TO DOWNLOAD OF APIDIAN ********

            code = debitNote.code
            pdfCode =  f'NDS-ND{code}.pdf'

            # ******** END ********

            debitNotesData.append({
                'id': debitNote.id,
                'code': noteCode['billCode'],
                'third': UtilsCtrl.getThirdName(third=debitNote.third_party),
                'third_id': debitNote.third_party.id,
                'date': UtilsCtrl.siimpleDateFormatter(date=debitNote.date_bill,typeDate='date'),
                'seller': debitNote.seller.name + ' ' + debitNote.seller.last_name,
                'seller_id': debitNote.seller.id,
                'total': UtilsCtrl.moneyFormatter(debitNote.total, countDecimals),
                'status': BILL_STATES[debitNote.status],
                'status_ei': ELECTRONIC_INVOICE_STATUS[debitNote.status_ei] if debitNote.status_ei else '',
                'dian_url': f'https://catalogo-vpfe-hab.dian.gov.co/Document/Details?trackId={debitNote.uuid_ei}' if debitNote.uuid_ei else '',
                'pdf_apidian': f'http://45.79.28.120:4020/api/invoice/1136881880/{pdfCode}' if debitNote.is_electronic_invoice else '',
                'bill': billCode['billCode'],
            })
        
        return JsonResponse({'debit_notes': debitNotesData})

def editDebitNote(request, debitNoteId):

    if request.method == 'GET':

        return render(request,'debit_notes/new.html',{'clients_ctrl': 'active','clients_debit_notes_ctrl': 'active', 'debit_note_id':debitNoteId})

    if request.method == 'POST':
        postData = request.POST
        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        warehouse = int(postData["debit_note[warehouse_id]"])

        note = models.Bills.objects.get(id = debitNoteId)

        note.code = postData["debit_note[code]"]
        note.third_party_id = postData["debit_note[third_id]"]
        note.address = postData["debit_note[address]"]
        note.email = postData["debit_note[email]"]
        note.date_bill = datetime.strptime(postData["debit_note[date]"],'%Y-%m-%d')
        note.seller_id = postData["debit_note[seller_id]"]
        note.enterprise_id = enterpriseId 
        note.updated_at = now
        note.observation = postData["debit_note[observation]"]
        note.total = postData["debit_note[total]"]
        note.subtotal = postData["debit_note[subtotal]"]
        note.discount = postData["debit_note[discount]"]
        note.taxable_base = postData["debit_note[taxable_base]"]
        note.warehouse_id = warehouse 
        note.bill_id = postData["debit_note[bill_id]"]

        note.save()


        noteServices = models.ServiceBills.objects.filter(bill_id = note.id)
        
        for temp in noteServices:
            check = 0
            i=1

            while 'debit_note[service_bills_attributes]['+str(i)+'][service_id]' in postData:
                if temp.service_id == int(postData['debit_note[service_bills_attributes]['+str(i)+'][service_id]']) :
                    check = 1
                    break;
                i += 1

            if check == 0:
                StockCtrl.deleteStock(serviceId = temp.service_id,billId = note.id, warehouseId=warehouse)
                temp.delete()


        i = 1
        value = 0

        while "debit_note[service_bills_attributes]["+str(i)+"][service_id]" in postData:
            param = "debit_note[service_bills_attributes]["+str(i)+"]"
            service = models.Services.objects.get(id = postData[param+"[service_id]"])
            tax = models.Taxes.objects.get(id = postData[param+"[tax_id]"])

            noteService = models.ServiceBills.objects.filter(service_id = service.id, bill_id = note.id).first()

            if noteService != None:
                noteService.bill_id = note.id 
                noteService.service_id = postData[param+"[service_id]"]
                noteService.code = service.code
                noteService.name = postData[param+"[name]"]
                noteService.tax_id = tax.id
                noteService.tax_name = tax.name 
                noteService.percentage = tax.percentage 
                noteService.discount = postData[param+"[discount]"]
                noteService.count = postData[param+"[count]"]
                noteService.cost_price = postData[param+"[cost_price]"]
                noteService.barcode = service.barcode
                noteService.row_id = i
                noteService.updated_at = now 
                noteService.cost_price_tax = postData[param+"[cost_price_tax]"]
                noteService.total = postData[param+"[total]"]
                noteService.sub_total = postData[param+"[sub_total]"]
                noteService.cost_price_with_discount = postData[param+"[cost_price_with_discount]"]
                noteService.average_price = service.average_price

                noteService.save()

                StockCtrl.updateStock(serviceId = service.id, count = int(postData[param+'[count]']), billId = note.id, warehouseId=warehouse)
            
            else:

                service_data = {
                    'bill':note.id, 
                    'service': postData[param+"[service_id]"],
                    'code': service.code,
                    'name': postData[param+"[name]"],
                    'tax_id': tax.id,
                    'tax_name': tax.name, 
                    'percentage': tax.percentage, 
                    'discount': postData[param+"[discount]"],
                    'count': postData[param+"[count]"],
                    'cost_price': postData[param+"[cost_price]"],
                    'barcode': service.barcode,
                    'row_id': i,
                    'created_at': now, 
                    'updated_at': now, 
                    'cost_price_tax': postData[param+"[cost_price_tax]"],
                    'total': postData[param+"[total]"],
                    'sub_total': postData[param+"[sub_total]"],
                    'cost_price_with_discount': postData[param+"[cost_price_with_discount]"],
                    'average_price': service.average_price,
                }

                serviceBillsSerializer = serializers.ServiceBillsSerializer(data = service_data)

                if serviceBillsSerializer.is_valid():
                    serviceBillsSerializer.save()
                    StockCtrl.comesOutStock(serviceId = service.id,count = int(postData[param+"[count]"]),billId = note.id, warehouseId= warehouse)
                else:
                    return JsonResponse({'status':'error','message': serviceBillsSerializer.errors})
            
            value += service.average_price * float(postData[param+"[count]"])

            i += 1
            
        # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

        enterpriseId = request.session['enterpriseId']

        # >>>>>>>>> CLIENTES

        BillCtrl.updateAcountMovement(fullCode = '130505', enterpriseId = enterpriseId, billId = note.id, valueDebit = postData["debit_note[total_pay]"],valueCredit = 0, state = 'registered')

        # >>>>>>>>> COMERCIO AL X MAYOR Y MENOR 

        BillCtrl.updateAcountMovement(fullCode = '413595', enterpriseId = enterpriseId, billId = note.id, valueDebit = 0,valueCredit = postData["debit_note[taxable_base]"], state = 'registered')

        # >>>>>>>>> IVA GENERADO 

        BillCtrl.updateAcountMovement(fullCode = '240801', enterpriseId = enterpriseId, billId = note.id, valueDebit = 0,valueCredit = float(postData["debit_note[total]"]) - float(postData["debit_note[taxable_base]"]), state = 'registered')

        # >>>>>>>>>> MCIA NO FAB

        BillCtrl.updateAcountMovement(fullCode = '143501', enterpriseId = enterpriseId, billId = note.id, valueDebit = 0,valueCredit = value, state = 'registered')

        BillCtrl.updateAcountMovement(fullCode = '613595', enterpriseId = enterpriseId, billId = note.id, valueDebit = value,valueCredit = 0, state = 'registered')

        retentionsBill = models.RetentionBills.objects.filter(bill_id = note.id)

        # RETENTION BILLS COMPARE AND DELETE IF DOES'NT EXISTS IN POST DATA

        retentionsBill = models.RetentionBills.objects.filter(bill_id = postData["debit_note[bill_id]"])

        for retention in retentionsBill:

            if 'debit_note[retention]['+str(retention.retention_type)+'][value]' in postData:

                retentionBill = models.RetentionBills.objects.filter(bill_id = note.id, retention_type = retention.retention_type).delete()

                retention_data = {
                    "retention_type": retention.retention_type,
                    "retention": retention.retention.id,
                    "percentaje": retention.percentaje,
                    "value": postData['debit_note[retention]['+str(retention.retention_type)+'][value]'],
                    "bill": note.id,
                    "created_at": now,
                    "updated_at": now,
                }

                retentionSerializer = serializers.RetentionBillsSerializer(data = retention_data)

                if retentionSerializer.is_valid():
                    retentionSerializer.save()
                else:
                    return JsonResponse({'status':'error','message': retentionSerializer.errors})

                value = float(postData['debit_note[retention][' + str(retention.retention_type) + '][value]'])

                # >>>>>>>>> RETE FUENTE

                if retention.retention_type == 0:
                    account = '135515'
        
                # >>>>>>>>> RETE ICA

                if retention.retention_type == 1:
                    account = '135518'

                # >>>>>>>>> RETE IVA

                if retention.retention_type == 2:
                    account = '135517'

                # >>>>>>>>> AUTO RENTION 
                if retention.retention_type == 3:
                    account = '135595'

                models.AccountMovements.objects.filter( puc_sub_account__full_code = account, bill_id = note.id).delete()
                BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterpriseId, billId = note.id, valueDebit = value,valueCredit = 0, state = 'registered')


        return JsonResponse({'status': 'success', 'message': 'Nota débito creada con exito', 'redirect_to': '/clients/debit_notes'})

def getDebitNote(request, debitNoteId):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        debitNote = models.Bills.objects.get(id = debitNoteId)
        debitNoteSerializer = serializers.BillsSerializer(debitNote)
        debitNoteServices = models.ServiceBills.objects.filter(bill_id = debitNote.id)
        debitNoteServicesSerializer = serializers.ServiceBillsSerializer(debitNoteServices, many = True)
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)
        debitNoteRetentions = models.RetentionBills.objects.filter(bill_id = debitNote.id)

        noteCode = UtilsCtrl.getBillTypeCode(debitNote)
        toShowServices = []
        toShowRetentions = []

        toShowData = {
            'code': noteCode['billCode'],
            'third': UtilsCtrl.getThirdName(debitNote.third_party),
            'third_address': debitNote.third_party.address,
            'third_email': debitNote.third_party.email,
            'date': UtilsCtrl.siimpleDateFormatter(debitNote.date_bill, 'date'),
            'seller': debitNote.seller.name + ' ' + debitNote.seller.last_name,
            'observation': debitNote.observation,
            'subtotal': UtilsCtrl.moneyFormatter(debitNote.subtotal,countDecimals) ,
            'taxes': UtilsCtrl.moneyFormatter(debitNote.total - debitNote.subtotal,countDecimals) ,
            'discount': UtilsCtrl.moneyFormatter(debitNote.discount,countDecimals) ,
            'total': UtilsCtrl.moneyFormatter(debitNote.total,countDecimals) ,
        }

        for serviceNote in debitNoteServices:
            toShowServices.append({
                'name': serviceNote.code + ' | ' + serviceNote.name,
                'tax': serviceNote.tax_name,
                'count': serviceNote.count,
                'discount': UtilsCtrl.moneyFormatter(serviceNote.discount, countDecimals) ,
                'cost_price': UtilsCtrl.moneyFormatter(serviceNote.cost_price_tax,countDecimals),
                'total': UtilsCtrl.moneyFormatter(serviceNote.total,countDecimals),
            })

        for retention in debitNoteRetentions:

            toShowRetentions.append({
                'type': RETENTION_TYPES[retention.retention_type],
                'name': retention.retention.name,
                'percentage': retention.percentaje,
                'total': UtilsCtrl.moneyFormatter(retention.value,countDecimals),
            })

        return JsonResponse({'data': debitNoteSerializer.data,'services': debitNoteServicesSerializer.data, 'toshow':{'note':toShowData,'services':toShowServices, 'retentions': toShowRetentions}})

def showDebitNote(request, debitNoteId):

    if request.method == 'GET':

        return render(request,'debit_notes/show.html',{'clients_ctrl': 'active','clients_debit_notes_ctrl': 'active', 'debit_note_id':debitNoteId})
    
def deleteDebitNote(request, debitNoteId):

    if request.method == 'GET':

        now = UtilsCtrl.getTimeData()
        note = models.Bills.objects.get(id = debitNoteId)

        if note != None:
            if note.status == 'outstanding':
                note.status = 'canceled' 
                note.bill_id = None
                note.updated_at = now
                note.save()

                models.AccountMovements.objects.filter(bill_id = debitNoteId).delete()

                servicesBill = models.ServiceBills.objects.filter(bill_id = debitNoteId)

                for serviceBill in servicesBill:
                    StockCtrl.deleteStock(serviceId = serviceBill.service_id,billId = debitNoteId,warehouseId=note.warehouse)

                return JsonResponse({'status': 'success', 'message': 'Nota anulada correctamente', 'redirect_to': '/clients/debit_notes'})

            else :
                return  JsonResponse({'status': 'error', 'message': 'Se encontraron pagos asociados a la nota seleccionada, para continuar con la anulación por favor gestionarlos directamente'})
        
        return JsonResponse({'status': 'error', 'message': 'Se ha producido un error en la anulación'})

def eventCreditNote(request, noteId):

    if request.method == 'GET':
        billId = noteId 
        enterpriseId = request.session['enterpriseId']
        eventId = request.GET['id']

        res = ApiDianCtrl.sendEvent(billId, enterpriseId, eventId)

        return JsonResponse(res, safe=True)

def eventDebitNote(request, debitNoteId):

    if request.method == 'GET':
        billId = debitNoteId
        enterpriseId = request.session['enterpriseId']
        eventId = reqeust.GET['id']

        res = ApiDianCtrl.sendEvent(billId, enterpriseId, eventId)

        return JsonResponse(res, safe=True)
