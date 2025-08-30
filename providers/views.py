from django.db.models.aggregates import Sum
from billing.controllers import BillCtrl
from django.shortcuts import render, redirect
from data import models, serializers
from django.http import HttpResponse, JsonResponse
from datetime import date, datetime
from sipymes.settings import  NOTE_CONCEPTS, TYPE_DOCUMENT, RETENTION_AGENT, PAYMENT_METHODS, RETENTION_TYPES, BILL_STATES
import json
from utils.controllers import UtilsCtrl
from stock.controllers import StockCtrl
from users.controllers import UsersCtrl
from services.controllers import ServicesCtrl 
from providers.controllers import ProviderCtrl

# Create your views here.

def getPermissions(request,permissionsList,moduleCode = 'providersModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def index(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'providers'):
            return redirect('dashboard')

        return render(request,'providers/index.html',{'providers_ctrl': 'active'})

# endpoint that return the providers list for an enterprise id 
def getProviders(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        getData = request.GET

        data = ProviderCtrl.getProviders(enterpriseId, getData)

        return JsonResponse({'data': data, 'status': '200'})

def exportCSV(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'providers'):
            return redirect('dashboard')

        providers = models.ThirdParties.objects.filter(enterprise_id = request.session['enterpriseId'], type__icontains = 'Provider').order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'business_name': '',
            'email': '',
            'per_page': 10,
        }

        if 'business_name' in request.GET:
            businessName = request.GET['business_name'] 
            providers = providers.filter(business_name__icontains = businessName)
            addedFilters += '&businessname ='+businessName
            filters['business_name'] = businessName 

        if 'email' in request.GET:
            email = request.GET['email'] 
            providers = providers.filter(email__icontains = email)
            addedFilters += '&email='+email
            filters['email'] = email 

        # END FILTERS <<<<<<<<<

        columns = [
            'Nombre','Apellido','Ciudad','Razón social','Email','Celular','Fecha creación','Fecha Actualizado'
        ]
        rows = []

        for provider in providers:

            rows.append([
                provider.first_name,
                provider.last_name,
                'ciudad',
                provider.business_name,
                provider.email,
                provider.phone_1,
                "{0:%Y-%m-%d %H:%M}".format(provider.created_at),
                "{0:%Y-%m-%d %H:%M}".format(provider.updated_at),
            ])

        response = BillCtrl.exportExcel(title = 'providers', columns = columns, rows = rows)
    
        return response
        

def create(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'},'providers'):
            return redirect('providers')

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
        departments = models.Departments.objects.all().order_by('name')
        departmentsSerializer = serializers.DepartmentsSerializer(departments, many = True)
        taxLiabilities = models.TaxLiabilities.objects.all()
        taxLiabilitiesSerializer = serializers.TaxLiabilitiesSerializer(taxLiabilities, many=True)
        taxObligations = models.TaxObligations.objects.all()
        taxObligationsSerializer = serializers.TaxObligationsSerializer(taxObligations, many=True)

        return render(request,'providers/new.html',{'documentTypes': documentTypes, 'regimenList': regimenSerializer.data, 'retentionAgent': retentionAgent,'listPrices': listPricesSerializer.data,'payFormats':payFormatsSerializer.data,'sellers': sellersSerializer.data, 'userRols': userRolsSerializer.data, 'departments': departmentsSerializer.data, 'tax_liabilities': taxLiabilitiesSerializer.data, 'tax_obligations': taxObligationsSerializer.data})

def save(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'},'providers'):
            return redirect('providers')

        post_data = request.POST
        enterpriseId = request.session['enterpriseId']

        # ********* DATA FORM VALIDATE ********

        # Validating if document number exists

        providerValidate = models.ThirdParties.objects.filter(number_doc = post_data['provider[number_doc]'], enterprise_id = enterpriseId).first()

        if providerValidate != None:
            return JsonResponse({'status': 'error', 'message': 'El número de documento ya se encuentra registrado'})

        # Validating if email exists

        providerValidate = models.ThirdParties.objects.filter(email = post_data['provider[email]'], enterprise_id = enterpriseId).first()

        if providerValidate != None:
            return JsonResponse({'status': 'error', 'message': 'El email ya se encuentra registrado'})

        # New provider registry

        provider = models.ThirdParties()
        provider.first_name = post_data['provider[first_name]']
        provider.name_2 = post_data['provider[name_2]']
        provider.last_name= post_data['provider[last_name]']
        provider.last_2 = post_data['provider[last_2]']
        provider.type_doc= post_data['provider[type_doc]']
        provider.number_doc= post_data['provider[number_doc]']
        provider.verification_digit = post_data['provider[verification_digit]']
        provider.phone_1= post_data['provider[phone_1]']
        provider.phone_2= post_data['provider[phone_2]']
        provider.cellphone = post_data['provider[cellphone]']
        provider.email= post_data['provider[email]']
        provider.business_name= post_data['provider[business_name]']
        provider.trade_name = post_data['provider[trade_name]']
        provider.observation = post_data['provider[observation]']
        provider.city_id = post_data['provider[city_id]']
        provider.retention_agent_id = post_data['provider[retention_agent_id]']
        provider.regimen_id = post_data['provider[regimen_id]']
        provider.list_price_id = post_data['provider[list_price_id]']

        if 'provider[seller_id]' in post_data:
            provider.seller_id =  post_data['provider[seller_id]']
        
        provider.pay_format_id =  post_data['provider[pay_format_id]']
        provider.credit_coupe =  post_data['provider[credit_coupe]'] or 0
        provider.webpage=  post_data['provider[webpage]']
        provider.twitter=  post_data['provider[twitter]']
        provider.facebook=  post_data['provider[facebook]']
        provider.address=  post_data['provider[address]']
        provider.enterprise_id= request.session['enterpriseId'] 
        provider.created_at = UtilsCtrl.getTimeData() 
        provider.updated_at = UtilsCtrl.getTimeData()
        provider.type = 'Client/Provider' if 'provider[is_client]' in post_data else 'Provider'
        provider.is_available = True if 'provider[is_available]' in post_data else False
        provider.legal_status =  post_data['provider[legal_status]']
        provider.tax_liability_id = post_data['provider[tax_liability]']
        provider.save()

        if 'provider[tax_obligations]' in request.POST:
            taxObligations = post_data.getlist('provider[tax_obligations]')
            provider.tax_obligations.add(*taxObligations)
            provider.save()

        return JsonResponse({'status': 'success', 'message': 'Proveedor creado con exito', 'redirect_to': '/providers'})

def edit(request,provider_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'},'providers'):
            return redirect('providers')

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

        provider = models.ThirdParties.objects.get(id = provider_id)
        providerSerializer = serializers.ThirdPartiesSerializer(provider)    

        departments = models.Departments.objects.all().order_by('name')
        departmentsSerializer = serializers.DepartmentsSerializer(departments, many = True)

        city = models.Cities.objects.get(id = provider.city_id)

        cities = models.Cities.objects.filter(department_id = city.department_id )
        citiesSerializer = serializers.CitiesSerializer(cities,many = True)
        taxLiabilities = models.TaxLiabilities.objects.all()
        taxLiabilitiesSerializer = serializers.TaxLiabilitiesSerializer(taxLiabilities, many=True)
        taxObligations = models.TaxObligations.objects.all()
        taxObligationsSerializer = serializers.TaxObligationsSerializer(taxObligations, many=True)

        return render(request,'providers/new.html',{'documentTypes': documentTypes, 'regimenList': regimenSerializer.data, 'retentionAgent': retentionAgent,'listPrices': listPricesSerializer.data,'payFormats':payFormatsSerializer.data,'sellers': sellersSerializer.data, 'userRols': userRolsSerializer.data, 'provider':providerSerializer.data, 'departments': departmentsSerializer.data, 'cities': citiesSerializer.data, 'depSelected': city.department_id, 'citSelected': city.id, 'tax_liabilities': taxLiabilitiesSerializer.data, 'tax_obligations': taxObligationsSerializer.data})

def update(request, provider_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_edit'},'providers'):
            return redirect('providers')

        post_data = request.POST
        provider = models.ThirdParties.objects.get(id = provider_id)
        provider.first_name = post_data['provider[first_name]']
        provider.name_2 = post_data['provider[name_2]']
        provider.last_name= post_data['provider[last_name]']
        provider.last_2 = post_data['provider[last_2]']
        provider.type_doc= post_data['provider[type_doc]']
        provider.number_doc= post_data['provider[number_doc]']
        provider.verification_digit = post_data['provider[verification_digit]']
        provider.phone_1= post_data['provider[phone_1]']
        provider.phone_2= post_data['provider[phone_2]']
        provider.cellphone = post_data['provider[cellphone]']
        provider.email= post_data['provider[email]']
        provider.business_name= post_data['provider[business_name]']
        provider.trade_name = post_data['provider[trade_name]']
        provider.observation = post_data['provider[observation]']
        provider.city_id = post_data['provider[city_id]']
        provider.retention_agent_id = post_data['provider[retention_agent_id]']
        provider.regimen_id = post_data['provider[regimen_id]']
        provider.list_price_id = post_data['provider[list_price_id]']

        if 'provider[seller_id]' in post_data :
            provider.seller_id =  post_data['provider[seller_id]'] or None

        provider.pay_format_id =  post_data['provider[pay_format_id]']
        provider.credit_coupe =  post_data['provider[credit_coupe]']
        provider.webpage=  post_data['provider[webpage]']
        provider.twitter=  post_data['provider[twitter]']
        provider.facebook=  post_data['provider[facebook]']
        provider.address=  post_data['provider[address]']
        provider.enterprise_id= request.session['enterpriseId'] 
        provider.created_at = UtilsCtrl.getTimeData() 
        provider.updated_at = UtilsCtrl.getTimeData()
        provider.type = 'Client/Provider' if 'provider[is_client]' in post_data else 'Provider'
        provider.is_available = True if 'provider[is_available]' in post_data else False
        provider.legal_status =  post_data['provider[legal_status]']
        provider.tax_liability_id = post_data['provider[tax_liability]']
        provider.save()

        if 'provider[tax_obligations]' in request.POST:
            provider.tax_obligations.clear()
            taxObligations = post_data.getlist('provider[tax_obligations]')
            provider.tax_obligations.add(*taxObligations)
            provider.save()

        return JsonResponse({'status': 'success', 'message': 'Proveedor actualizado con exito', 'redirect_to': '/providers'})

def delete(request, provider_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_delete'},'providers'):
            return redirect('providers')

        provider = models.ThirdParties.objects.get(id = provider_id)
        provider.delete()

        return redirect('/providers')

def creditNotes(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'providersCreditNotes'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        notes = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'CreditNoteProvider').order_by('-id')
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId= enterpriseId)

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'start_date': '',
            'end_date': '',
            'provider_id': 0,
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

        if 'provider_id' in request.GET:
            providerId = request.GET['provider_id'] 
            notes = notes.filter(third_party__id = providerId)
            addedFilters += '&provider_id='+providerId
            filters['provider_id'] = int(providerId)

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
            bill = models.Bills.objects.get(id = note.bill_id)
            concept = ''

            for noteConcept in NOTE_CONCEPTS:
                if noteConcept['id'] == note.concept_id:
                    concept = noteConcept['name']
            
            noteData = UtilsCtrl.getBillTypeCode(note)
            billData = UtilsCtrl.getBillTypeCode(bill)

            data = {
                'id': note.id,
                'date_bill': UtilsCtrl.siimpleDateFormatter(note.date_bill,'date'),
                'code': noteData['billCode'],
                'concept': concept,
                'bill': billData['billCode'],
                'third_party': UtilsCtrl.getThirdName(note.third_party), 
                'value': UtilsCtrl.moneyFormatter(note.total, countDecimals),
                'status': BILL_STATES[note.status]
            }

            notesData.append(data)
        
        providers = models.ThirdParties.objects.filter(type__icontains = 'Provider', enterprise_id = enterpriseId)

        return render(request,'credit_notes_provider/index.html',{'providers_ctrl': 'active','providers_credit_notes_ctrl': 'active', 'notes': notesData, 'providers': providers, 'concepts': NOTE_CONCEPTS,'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters})

def creditNotesCSV(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'providersCreditNotes'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        notes = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'CreditNoteProvider').order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'start_date': '',
            'end_date': '',
            'provider_id': 0,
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

        if 'provider_id' in request.GET:
            providerId = request.GET['provider_id'] 
            notes = notes.filter(third_party__id = providerId)
            addedFilters += '&provider_id='+providerId
            filters['provider_id'] = int(providerId)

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
            'Fecha','Nota Credito No.','Concepto','Factura','Proveedor','Valor','Fecha creación','Fecha Actualizado'
        ]
        rows = []

        for note in notes:
            bill = models.Bills.objects.get(id = note.bill_id)
            concept = ''

            for noteConcept in NOTE_CONCEPTS:
                if noteConcept['id'] == note.concept_id:
                    concept = noteConcept['name']

            prefixBill = models.PrefixBill.objects.filter(bill_id = note.id).first()
            prefix = ''

            if prefixBill != None:
                prefix = prefixBill.prefix

            rows.append([
                "{0:%Y-%m-%d}".format(note.date_bill),
                prefix + ' - ' + str(note.code) if prefix != '' else str(note.code),
                concept,
                bill.code,
                note.third_party.business_name,
                note.total,
                "{0:%Y-%m-%d %H:%M}".format(note.created_at),
                "{0:%Y-%m-%d %H:%M}".format(note.updated_at)
            ]) 
        
        response = BillCtrl.exportExcel(title = 'credit_notes_provider', columns = columns, rows = rows)
    
        return response

def newCreditNote(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'},'providersCreditNotes'):
            return redirect('providersCreditNotes')

        enterpriseId = request.session['enterpriseId']
        noteConcepts = NOTE_CONCEPTS
        providers = UtilsCtrl.getThirdsList(enterpriseId= enterpriseId, thirdType= 'Provider')

        today = date.today()
        todayFormat = str(today.year)+'/'+str(today.month)+'/'+str(today.day)

        return render(request,'credit_notes_provider/new.html',{'note_concepts' : noteConcepts, 'providers': providers, 'date': todayFormat})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'},'providersCreditNotes'):
            return redirect('providersCreditNotes')

        post_data = request.POST
        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()

        findNote = models.Bills.objects.filter(code = post_data['note[consec]'], third_party_id = post_data['note[third]'], type = 'CreditNoteProvider').first()

        if findNote:
            if post_data['note[prefix]'] != '':
                findPrefix = models.PrefixBill.objects.filter(bill_id = findNote.id).first()
                if findPrefix.prefix == post_data['note[prefix]']:
                    return JsonResponse({'status': 'error', 'message': 'El código ingresado se encuentra registrado para este proveedor'})
            else:
                return JsonResponse({'status': 'error', 'message': 'El código ingresado se encuentra registrado para este proveedor'})

        i = 1
        while 'note_bill_'+str(i)+'[id]' in post_data:
            if post_data['note_bill_'+str(i)+'[checked]'] == 'true':
                billId = int(post_data['note_bill_'+str(i)+'[id]'])
                concept = int(post_data['note[concept]'])
                bill = models.Bills.objects.get(id = billId)
                # ********* NOTE REGISTRY *********

                note = models.Bills.objects.create(
                    code = post_data['note[consec]'] ,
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
                    type = 'CreditNoteProvider' ,
                    total = float(post_data['note[value]']),
                    concept_id = concept ,
                    warehouse_id = bill.warehouse.id
                )

                if post_data['note[prefix]'] != '':
                    models.PrefixBill.objects.create(
                        bill_id = note.id, 
                        type = 'CreditNoteProvider' ,
                        prefix = post_data['note[prefix]'],
                        created_at = now,
                        updated_at = now, 
                    )

                # ********** CANCEL BILL *********

                if concept == 1:
                    accountMovements = models.AccountMovements.objects.filter(bill_id = billId)

                    for movement in accountMovements:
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
                        StockCtrl.comesOutStock(serviceId = movement.stock.service.id, count = movement.comes_out,billId = note.id, warehouseId= note.warehouse.id)
                    
                    bill.status = 'canceled'
                    bill.save()

                # ********* BILL SPECIAL DISCOUNT *********
                
                if concept == 2:

                    BillCtrl.subaccountMovementRegistry(
                        fullCode = '220501', 
                        enterpriseId = enterpriseId,
                        valueDebit = note.total,
                        valueCredit = 0,
                        billId = note.id,
                        state = 'registered' 
                    )
                    BillCtrl.subaccountMovementRegistry(
                        fullCode = '421040', 
                        enterpriseId = enterpriseId,
                        valueDebit = 0,
                        valueCredit = note.total,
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
                        print('**** ANTES DEL ERROR *****')
                        print(post_data["note_bill_service_"+str(j)+"[id]"])

                        serviceBill = models.ServiceBills.objects.create(
                            bill_id = note.id,
                            service_id = int(post_data["note_bill_service_"+str(j)+"[service_id]"]),
                            code = post_data["note_bill_service_"+str(j)+"[code]"],
                            name = post_data["note_bill_service_"+str(j)+"[name]"],
                            count = post_data["note_bill_service_"+str(j)+"[new_count]"],
                            cost_price = post_data["note_bill_service_"+str(j)+"[price]"],
                            created_at = now,
                            updated_at = now,
                            cost_price_tax = post_data["note_bill_service_"+str(j)+"[tax_price]"],
                            total = post_data["note_bill_service_"+str(j)+"[total_tax]"],
                            sub_total = post_data["note_bill_service_"+str(j)+"[total_price]"],
                            average_price = post_data["note_bill_service_"+str(j)+"[price]"]
                        )

                        j += 1

                    # ********* STOCK UPDATE ********

                    j = 1

                    while "note_bill_service_"+str(j)+"[id]" in post_data :

                        StockCtrl.comesOutStock(serviceId = post_data["note_bill_service_"+str(j)+"[service_id]"],count = int(post_data["note_bill_service_"+str(j)+"[new_count]"]),billId = note.id, warehouseId= note.warehouse.id)
                        
                        j += 1

                    # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

                    # >>>>>>>>> MCIA NO FAB

                    BillCtrl.subaccountMovementRegistry(fullCode='143501',enterpriseId= enterpriseId,valueDebit=0,valueCredit=post_data['note[taxable_base]'],billId=note.id,state='registered')

                    # >>>>>>>>> IVA DESCONTABLE

                    BillCtrl.subaccountMovementRegistry(fullCode='240802',enterpriseId=enterpriseId,valueDebit=0,valueCredit=post_data['note[tax_price]'],billId=note.id,state='registered')
            
                    # >>>>>>>>> PROVEEDORES

                    BillCtrl.subaccountMovementRegistry(fullCode='220501',enterpriseId=enterpriseId,valueDebit=post_data['note[value]'],valueCredit=0,billId=note.id,state='registered')

                    # >>>>>>>>>> RETENTIONS

                    j = 0

                    while 'note_retention_'+str(j)+'[id]' in post_data:

                        account = ''
                        value = 0
                        retention = models.RetentionBills.objects.filter( retention_id = post_data['note_retention_'+str(j)+'[id]'], bill_id = billId ).first()

                        # >>>>>>>>> RETE FUENTE

                        if retention.retention_type == 0:

                            account = '236540'
                            value = post_data['note_retention_'+str(j)+'[value]']
                
                        # >>>>>>>>> RETE ICA

                        if retention.retention_type == 1:

                            account = '236801'
                            value = post_data['note_retention_'+str(j)+'[value]']

                        # >>>>>>>>> RETE IVA

                        if retention.retention_type == 2:

                            account = '236701'
                            value = post_data['note_retention_'+str(j)+'[value]']

                        BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterpriseId, billId = note.id, valueDebit = value,valueCredit = 0, state = 'registered')

                        j += 1    

                    bill.status = 'part-payment'
                    bill.total_pay = bill.total_pay + note.total
                    bill.save()

            i += 1

        return JsonResponse({'status': 'success', 'message': 'Nota crédito registrada con exito.', 'redirect_to': '/providers/credit_notes'})

def showCreditNote(request,noteId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_show'},'providersCreditNotes'):
            return redirect('providersCreditNotes')

        note = models.Bills.objects.get(id = noteId)

        concept = ''
        
        for noteConcept in NOTE_CONCEPTS:
            if note.concept_id == noteConcept['id']:
                concept = noteConcept['name']

        noteData = {
            'id': note.id,
            'code': str(note.code),
            'provider': UtilsCtrl.getThirdName(note.third_party),
            'date': "{0:%Y-%m-%d}".format(note.date_bill),
            'concept': concept,
            'observation': note.observation,
            'subtotal': note.taxable_base,
            'total': note.total,
        }

        bill = models.Bills.objects.get(id = note.bill_id)

        billData = {
            'code': bill.code,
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

        return render(request,'credit_notes_provider/show.html',{'note':noteData, 'bill': billData,'servicesBill': servicesData,'accountMovements': accountMovements, 'pendingMovements': pendingMovements, 'totalDebit': totalDebit,'totalCredit': totalCredit})

def expensesIndex(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'expenses'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        expenses = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'Expense').order_by('-id')
        expensesData = []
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
            expenses = expenses.filter(bill_id = billId)
            addedFilters += '&bill_id='+str(billId)
            filters['bill_id'] = billId

        maxRank = page * perPage
        minRank = maxRank - perPage

        countRows = expenses.count()
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        expenses = expenses[minRank:maxRank]

        # END PAGINATION <<<<<<<<<<

        for expense in expenses:

            prefix = models.PrefixBill.objects.filter(bill_id = expense.id).first()
            expenseData = UtilsCtrl.getBillTypeCode(expense)
            bill = models.Bills.objects.get(id = expense.bill_id) if expense.bill_id != None else None
            billData = UtilsCtrl.getBillTypeCode(bill) if bill != None else []
            paymentBill = models.BillPayments.objects.filter(payment_bill_id = expense.id).first()

            if expense.status == 'canceled':
                billData = {'billCode': ''}

            else:
                if paymentBill != None:
                    bill = models.Bills.objects.get(id = paymentBill.bill_id)
                else:
                    bill = models.Bills.objects.get(id = expense.bill_id)

                billData = UtilsCtrl.getBillTypeCode(bill)

            data = {
                'id': expense.id,
                'code': expenseData['billCode'],
                'third_party': UtilsCtrl.getThirdName(expense.third_party), 
                'date_bill': UtilsCtrl.siimpleDateFormatter(expense.date_bill,'date'),
                'bill': billData['billCode'] if 'billCode' in billData else 'N/A',
                'amount': UtilsCtrl.moneyFormatter(expense.total, countDecimals),
                'status': BILL_STATES[expense.status]
            }

            expensesData.append(data)

        return render(request,'expenses/index.html',{'providers_ctrl': 'active','providers_expenses_ctrl': 'active', 'expenses': expensesData, 'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters})

def expenseEdit(request, expenseId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'},'expenses'):
            return redirect('expenses')

        enterpriseId = request.session['enterpriseId']
        expense = models.Bills.objects.get(id = expenseId)
        expenseSerializer = serializers.BillsSerializer(expense)
        payments = models.Payments.objects.filter(bill_id = expenseId)
        paymentsData = []
        provider = models.ThirdParties()
        providerSerializer = serializers.ThirdPartiesSerializer(provider)
        count_decimals = int(models.Configs.objects.filter(type_config = 1, enterprise_id = enterpriseId).first().value)

        for payment in payments:
            paymentSerializer = serializers.PaymentsSerializer(payment)
            paymentsData.append(paymentSerializer.data)

        if expense.third_party != None:

            provider = models.ThirdParties.objects.get(id = expense.third_party.id)
            providerSerializer = serializers.ThirdPartiesSerializer(provider)

        providers = models.ThirdParties.objects.filter(type__icontains = 'Provider', enterprise_id = enterpriseId)

        billData = []

        paymentsBill = models.BillPayments.objects.filter(payment_bill_id = expense.id)

        if len(paymentsBill) > 0:

            for paymentBill in paymentsBill:

                bill = models.Bills.objects.get(id = paymentBill.bill_id)
                prefix = models.PrefixBill.objects.filter(bill_id = bill.id).first()
                data = {
                    'id': bill.id,
                    'prefix': prefix.prefix if prefix != None else '',
                    'code': bill.code,
                    'date_due': "{0:%Y-%m-%d %H:%M}".format(bill.date_due),
                    'total': bill.total,
                    'ballance': paymentBill.pending,
                    'provider': bill.third_party.business_name,
                    'json': json.dumps(serializers.BillsSerializer(bill).data)
                }

                retentionsBill = models.RetentionBills.objects.filter(bill_id = bill.id)

                retentionsData = []

                accountMovements= models.AccountMovements.objects.filter(bill_id = expense.id)
                pendingMovements = models.AccountMovements.objects.filter(bill_id = expense.id)

                totalDebit = models.AccountMovements.objects.filter(bill_id = expense.id).aggregate(total = Sum('value_debit'))
                totalCredit = models.AccountMovements.objects.filter(bill_id = expense.id).aggregate(total = Sum('value_credit'))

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
                            'name': retention.name,
                            'value': retentionBill.value
                        }
                    )
                    totalRetentions += retentionBill.value
            
                data.update({'ballance': data['ballance'] - totalRetentions})

                if retentionsBill.count() == 0:
                    expensesBill = models.Bills.objects.filter(bill_id = bill.id, type = 'Expense')

                    for expenseBill in expensesBill:
                        retentionsBill = models.RetentionBills.objects.filter(bill_id = expenseBill.id)

                        if expense.id != expenseBill.id:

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

            retentionsExpense = models.RetentionBills.objects.filter(bill_id = expense.id)
            retentionsExpenseSerializer = serializers.RetentionBillsSerializer(retentionsExpense, many=True)

            providers = UtilsCtrl.getThirdsList(enterpriseId = enterpriseId, thirdType='Provider')

            return render(request, 'expenses/new.html',{'providers_ctrl': 'active','provider_expenses_ctrl': 'active', 'expenseEdit': True, 'expense': expenseSerializer.data, 'payments': json.dumps(paymentsData), 'providerData': providerSerializer.data, 'providerId': provider.id, 'providers': providers, 'bills': billData, 'accountMovements': accountMovements, 'pendingMovements': pendingMovements, 'totalDebit': totalDebit,'totalCredit': totalCredit, 'retentionsExpense': json.dumps(retentionsExpenseSerializer.data),'hasBill':'1','expense_json':json.dumps(expenseSerializer.data)})


        else :
            retentionsData = []

            accountMovements= models.AccountMovements.objects.filter(bill_id = expense.id)
            pendingMovements = models.AccountMovements.objects.filter(bill_id = expense.id)

            totalDebit = models.AccountMovements.objects.filter(bill_id = expense.id).aggregate(total = Sum('value_debit'))
            totalCredit = models.AccountMovements.objects.filter(bill_id = expense.id).aggregate(total = Sum('value_credit'))

            totalRetentions = 0
            expenseTaxes = 0

            retentionsExpense = models.RetentionBills.objects.filter(bill_id = expense.id)

            for retention in retentionsExpense:
                totalRetentions += retention.value

            expenseTaxes = expense.total + totalRetentions - expense.taxable_base

            retentionsExpenseSerializer = serializers.RetentionBillsSerializer(retentionsExpense, many=True)

            # ********** EXPENSES ACCOUNTS ********

            expensesAccounts = []

            pucClass = models.PucClasses.objects.filter(enterprise_id = enterpriseId, code = '5').first()
            groups = models.Groups.objects.filter(puc_class_id = pucClass.id)

            for group in groups:
                accounts = models.Accounts.objects.filter(group_id = group.id)

                for account in accounts:
                    expensesSubAccounts = []
                    subAccounts = models.SubAccounts.objects.filter(account_id = account.id)

                    for subAccount in subAccounts:
                        expensesSubAccounts.append({
                            'id': subAccount.id,
                            'account': subAccount.full_code,
                            'name': subAccount.name,
                        })

                    expensesAccounts.append({
                        'id': account.id,
                        'account': account.full_code,
                        'subAccounts': expensesSubAccounts,
                        'name': account.name,
                    })

            accountsExpense = models.AccountMovements.objects.filter(bill_id = expense.id)
            selectedExpense = 0

            for accountExpense in accountsExpense:
                if accountExpense.puc_sub_account.full_code[0] == "5":
                    selectedExpense = accountExpense.puc_sub_account.full_code
                    break

            providers = UtilsCtrl.getThirdsList(enterpriseId = enterpriseId, thirdType='Provider')

            return render(request, 'expenses/new.html',{'providers_ctrl': 'active','provider_expenses_ctrl': 'active', 'expenseEdit': True, 'expense': expenseSerializer.data, 'payments': json.dumps(paymentsData), 'providerData': providerSerializer.data, 'providerId': provider.id, 'providers': providers, 'accountMovements': accountMovements, 'pendingMovements': pendingMovements, 'totalDebit': totalDebit,'totalCredit': totalCredit, 'retentionsExpense': json.dumps(retentionsExpenseSerializer.data), 'hasBill': '0', 'expenseTaxes': round(expenseTaxes,count_decimals), 'expenseAccounts': expensesAccounts,'selectedExpense': selectedExpense})

    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_edit'},'expenses'):
            return redirect('expenses')

        enterpriseId = request.session['enterpriseId']
        post_data = request.POST

        total = float(post_data['subtotal_expenses'])
        now = UtilsCtrl.getTimeData()
        countDecimals = int(UtilsCtrl.getCountDecimals(enterpriseId))
        print(post_data)

        expense = models.Bills.objects.get(id = expenseId)

        paymentsBill = models.BillPayments.objects.filter(payment_bill_id = expenseId )

        if len(paymentsBill) > 0:

            expense.status = 'available'
            expense.date_bill = post_data['expense_date_due']
            expense.updated_at = now
            expense.total = post_data['subtotal_expenses']
            expense.subtotal = post_data['subtotal_expenses']
            expense.total_pay = post_data['subtotal_expenses']
            expense.taxable_base = post_data['subtotal_expenses']

            expense.save()

        else :
            expense.third_party_id = post_data['expense_third_party_id'] if 'expense_third_party_id' in post_data else None
            expense.status = 'available'
            expense.date_bill = post_data['expense_date_due']
            expense.updated_at = now
            expense.total = post_data['subtotal_expenses']
            expense.subtotal = post_data['subtotal_expenses']
            expense.total_pay = post_data['subtotal_expenses']
            expense.taxable_base = post_data['expense[taxable_base]']

            expense.save()

        # ** Restart expense data **

        models.Payments.objects.filter(bill_id = expense.id).delete()
        models.AccountMovements.objects.filter(bill_id = expense.id).delete()
        models.RetentionBills.objects.filter(bill_id = expense.id).delete()

        i = 1

        while 'expense_payment_method_'+str(i) in post_data:
            models.Payments.objects.create(
                method_id = post_data['expense_payment_method_'+str(i)],
                transaction_number = post_data['pay_number_payment_method_'+str(i)] if 'pay_number_payment_method_'+str(i) in post_data and post_data['pay_number_payment_method_'+str(i)] != '' else None,
                account = post_data['account_payment_method_'+str(i)],
                ammount = post_data['total_pay_payment_method_'+str(i)],
                bill_id = expense.id,
                created_at = now,
                updated_at = now
            )
            BillCtrl.thirdaccountMovementRegistry(fullCode=post_data['account_payment_method_'+str(i)],enterpriseId=enterpriseId,valueDebit=0,valueCredit=float(post_data['total_pay_payment_method_'+str(i)]),billId=expense.id,state='registered')
            i += 1

        i = 1
        
        totalTemp = total

        paymentBills = models.BillPayments.objects.filter(payment_bill_id = expense.id)

        for paymentBill in paymentBills:
            bill = models.Bills.objects.get(id = paymentBill.bill_id)
            bill.total_pay = bill.total_pay - paymentBill.value
            bill.save()
        
        paymentBills.delete()

        if 'has_bill_check' in post_data and post_data['has_bill_check'] == '1':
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
                            if post_data[baseName + '[reference]'] == 'expense':

                                models.RetentionBills.objects.create(
                                    retention_id = post_data[baseName + '[id]'],
                                    bill_id = expense.id, 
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
                            payment_bill_id = expense.id ,
                            bill_id = bill.id ,
                            value = value, 
                            pending = pending, 
                            created_at = now, 
                            updated_at = now
                        )

                        total += billTotalRetention 

                    bill.save()

                i -= 1

            BillCtrl.subaccountMovementRegistry(fullCode='220501',enterpriseId=enterpriseId,valueDebit=total,valueCredit=0,billId=expense.id,state='registered')

        else :
            account = post_data['expense[expenses]']

            BillCtrl.subaccountMovementRegistry(fullCode=account,enterpriseId=enterpriseId,valueDebit=post_data['expense[taxable_base]'],valueCredit=0,billId=expense.id,state='registered')

        # REGISTRO DE CUENTAS ADICIONALES

        # >>>>>>>>> RETE FUENTE

        if retentionValues[0] > 0:

            BillCtrl.subaccountMovementRegistry(fullCode = '236540', enterpriseId = enterpriseId, billId = expense.id, valueDebit = 0,valueCredit = retentionValues[0], state = 'registered')

        # >>>>>>>>> RETE ICA

        if retentionValues[1] > 0:

            BillCtrl.subaccountMovementRegistry(fullCode = '236801', enterpriseId = enterpriseId, billId = expense.id, valueDebit = 0,valueCredit = retentionValues[1], state = 'registered')

        # >>>>>>>>> RETE IVA

        if retentionValues[2] > 0:

            BillCtrl.subaccountMovementRegistry(fullCode = '236701', enterpriseId = enterpriseId, billId = expense.id, valueDebit = 0,valueCredit = retentionValues[2], state = 'registered')

        # IVA GENERADO

        #if 'expense[taxes]' in post_data:

        #    BillCtrl.subaccountMovementRegistry(fullCode='240802',enterpriseId=enterpriseId,valueDebit=post_data['expense[taxes]'],valueCredit=0,billId=expense.id,state='registered')

        return JsonResponse({'status': 'success', 'message': 'Comprobante de egreso actualizado con exito', 'redirect_to': '/providers/expenses'})

def expenseDelete(request, expenseId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_delete'},'expenses'):
            return redirect('expenses')

        now = UtilsCtrl.getTimeData()

        expense = models.Bills.objects.get(id = expenseId)

        paymentBills = models.BillPayments.objects.filter(payment_bill_id = expense.id)

        if len(paymentBills) > 0:
            
            for paymentBill in paymentBills:

                bill = models.Bills.objects.get(id = paymentBill.bill_id)
                bill.total_pay -= paymentBill.value

                if bill.total_pay == 0:
                    bill.status= 'outstanding'
                else:
                    bill.status= 'part-payment'

                bill.save()

            paymentBills.delete()

        expense.status = 'canceled'
        expense.updated_at = now
        expense.bill_id = None

        expense.save()

        models.Payments.objects.filter(bill_id = expense.id).delete()
        models.AccountMovements.objects.filter(bill_id = expense.id).delete()
        models.RetentionBills.objects.filter(bill_id = expense.id).delete()

        return JsonResponse({'status': 'success', 'message': 'Se ha anulado el comprobante de egreso', 'redirect_to': '/providers/expenses'})

def expenseExportCSV(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'},'expenses'):
            return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']
        expenses = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'Expense').exclude( status = 'canceled' ).order_by('-id')
        consecutive = models.Consecutives.objects.filter(type_bill=10, enterprise_id = enterpriseId).first()

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'per_page': 10,
        }

        # END FILTERS <<<<<<<<<

        columns = [
            'Numero de pago','Proveedor','Fecha Pago','Factura Asociada','Valor','Estado','Fecha creación','Fecha Actualizado'
        ]
        rows = []

        for expense in expenses:
            bill = models.Bills.objects.get(id = expense.bill_id)

            rows.append([
                consecutive.prefix + str(expense.code),
                expense.third_party.business_name,
                "{0:%Y-%m-%d}".format(expense.date_bill),
                bill.prefix.prefix + ' ' + str(bill.code) if bill.prefix != None else str(bill.code),
                expense.total,
                expense.status,
                "{0:%Y-%m-%d %H:%M}".format(expense.created_at),
                "{0:%Y-%m-%d %H:%M}".format(expense.updated_at),
            ])

        response = BillCtrl.exportExcel(title = 'expenses', columns = columns, rows = rows)

        return response

def expensesByBill(request,bill_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        print('****** EXPENSES ******')
        paymentsBill = models.BillPayments.objects.filter(bill_id = bill_id)
        expenses = [] 

        for paymentBill in paymentsBill:
            expenses.append(models.Bills.objects.get(id = paymentBill.payment_bill_id))

        expensesData = []
        consecutive = models.Consecutives.objects.filter(type_bill=10,enterprise_id = enterpriseId).first()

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

        countRows = len(expenses)
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        expenses = expenses[minRank:maxRank]

        # END PAGINATION <<<<<<<<<<

        total = 0
        pending = 0
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)

        bill = models.Bills.objects.get(id = bill_id)
        total = bill.total_pay
        pending = bill.total - bill.total_pay
        total = UtilsCtrl.moneyFormatter(total, countDecimals)
        pending = UtilsCtrl.moneyFormatter(pending, countDecimals)

        for expense in expenses:
            data = {
                'id': expense.id,
                'code': consecutive.prefix + str(expense.code),
                'provider': expense.third_party.business_name,
                'date': "{0:%Y-%m-%d}".format(expense.date_bill),
                'bill': bill.prefix.prefix + ' ' + str(bill.code) if bill.prefix != None else str(bill.code),
                'amount': expense.total,
                'status': expense.status,
            }

            expensesData.append(data)

        print(expensesData)

        return render(request,'expenses/by-bill.html',{'providers_ctrl': 'active','providers_expenses_ctrl': 'active', 'expenses': expensesData, 'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters, 'total': total, 'pending': pending})

def expensesNew(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'},'expenses'):
            return redirect('expenses')

        enterpriseId = request.session['enterpriseId']
        today = date.today()
        todayFormat = str(today.year)+'/'+str(today.month)+'/'+str(today.day)

        # ********** EXPENSES ACCOUNTS ********

        expensesAccounts = []

        pucClass = models.PucClasses.objects.filter(enterprise_id = enterpriseId, code = '5').first()
        groups = models.Groups.objects.filter(puc_class_id = pucClass.id)

        for group in groups:
            accounts = models.Accounts.objects.filter(group_id = group.id)

            for account in accounts:
                expensesSubAccounts = []
                subAccounts = models.SubAccounts.objects.filter(account_id = account.id)

                for subAccount in subAccounts:
                    expensesSubAccounts.append({
                        'id': subAccount.id,
                        'account': subAccount.full_code,
                        'name': subAccount.name,
                    })

                expensesAccounts.append({
                    'id': account.id,
                    'account': account.full_code,
                    'subAccounts': expensesSubAccounts,
                    'name': account.name,
                })

        if 'provider_id' in request.GET:

            providerId = request.GET['provider_id']
            bills = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'BillInvoice', status = 'outstanding', third_party_id = providerId) | models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'BillInvoice', status = 'part-payment', third_party_id = providerId)
            bills = bills.order_by('-id')

            # >>>>>>>> FILTERS

            addedFilters = ''
            filters = {
                'per_page': 5,
                'provider_id': providerId
            }

            addedFilters += '&provider_id='+str(filters['provider_id'])

            # END FILTERS <<<<<<<<<

            # >>>>>>>>> PAGINATION 

            page = 1
            perPage = 5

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

            billData = []
            expense = {
                'total':0,
            }

            for bill in bills:
                prefix = models.PrefixBill.objects.filter(bill_id = bill.id).first()
                data = {
                    'id': bill.id,
                    'prefix': prefix.prefix if prefix != None else '',
                    'code': bill.code,
                    'date_due': "{0:%Y-%m-%d %H:%M}".format(bill.date_due),
                    'total': bill.total,
                    'ballance': bill.total - bill.total_pay,
                    'provider': bill.third_party.business_name,
                    'json': json.dumps(serializers.BillsSerializer(bill).data)
                }

                retentionsBill = models.RetentionBills.objects.filter(bill_id = bill.id)
                retentionsData = []
                totalRetentions = 0

                for retentionBill in retentionsBill:
                    retention = models.Retentions.objects.get(id = retentionBill.retention_id)
                    retentionsData.append(
                        {
                            'name': retention.name,
                            'value': retentionBill.value
                        }
                    )
                    totalRetentions += retentionBill.value
                
                data.update({'ballance': data['ballance'] - totalRetentions})

                if retentionsBill.count() == 0:
                    expensesBill = models.Bills.objects.filter(bill_id = bill.id, type = 'Expense')

                    for expenseBill in expensesBill:
                        retentionsBill = models.RetentionBills.objects.filter(bill_id = expenseBill.id)

                        for retentionBill in retentionsBill:
                            retention = models.Retentions.objects.get(id = retentionBill.retention_id)
                            retentionsData.append(
                                {
                                    'name': retention.name,
                                    'value': retentionBill.value
                                }
                            )

                data.update({'retentions': json.dumps(retentionsData)})

                expense['total'] += data['ballance']

                servicesBill = models.ServiceBills.objects.filter(bill_id = bill.id, tax_name__icontains = 'Iva')

                totalIva = 0

                for serviceBill in servicesBill:
                    serviceCostPrice = serviceBill.cost_price - (serviceBill.cost_price * serviceBill.discount / 100)
                    totalIva += serviceBill.count * serviceCostPrice * serviceBill.percentage / 100

                data.update({'total_iva': totalIva})

                billData.append(data)

            providers = models.ThirdParties.objects.filter(enterprise_id = enterpriseId, type__icontains = 'Provider')
            payFormats = models.PayFormats.objects.filter(enterprise_id = enterpriseId)

            providers = UtilsCtrl.getThirdsList(enterpriseId = enterpriseId, thirdType='Provider')


            # >>>>>>>>>> CONSULTA MOVIMIENTOS DE CUENTAS <<<<<<<<<

            if 'bill_id' in request.GET:
                print('entra')
                bill_id = request.GET['bill_id']
                accountMovements = models.AccountMovements.objects.filter(bill_id = bill_id)
                print(accountMovements)
                totalDebit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_debit'))
                totalCredit = models.AccountMovements.objects.filter(bill_id = bill_id).aggregate(total = Sum('value_credit'))

                return render(request,'expenses/new.html',{'bills': billData, 'providerId': int(providerId),'date': todayFormat, 'providers': providers, 'payFormats': payFormats,'providers_ctrl': 'active','providers_expenses_ctrl': 'active','accountMovements': accountMovements,'totalDebit': totalDebit,'totalCredit': totalCredit, 'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters, 'expenseAccounts': expensesAccounts})

            return render(request,'expenses/new.html',{'bills': billData, 'providerId': int(providerId), 'date': todayFormat, 'providers': providers, 'expense':expense, 'payFormats': payFormats,'providers_ctrl': 'active','providers_expenses_ctrl': 'active', 'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters,'expenseAccounts': expensesAccounts})

        providers = UtilsCtrl.getThirdsList(enterpriseId = enterpriseId, thirdType='Provider')
        payFormats = models.PayFormats.objects.filter(enterprise_id = enterpriseId)

        return render(request,'expenses/new.html',{'date': todayFormat, 'providers': providers, 'payFormats': payFormats,'providers_ctrl': 'active','providers_expenses_ctrl': 'active','expenseAccounts': expensesAccounts})

    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'},'expenses'):
            return redirect('expenses')

        enterpriseId = request.session['enterpriseId']
        post_data = request.POST

        total = float(post_data['subtotal_expenses'])
        consecutive = models.Consecutives.objects.filter(type_bill = 11, enterprise_id= enterpriseId).first()
        now = UtilsCtrl.getTimeData()
        bill_id = 0
        countDecimals = int(UtilsCtrl.getCountDecimals(enterpriseId))

        if 'account_payment_method_1' not in post_data:
            return JsonResponse({'status': 'error', 'message': 'Debes registrar una caja o banco en configuración'})

        i = 1

        # ********* METHOD WITH BILL ********

        if 'has_bill_check' in post_data and post_data['has_bill_check'] == '1':

            bill = models.Bills()

            expense = models.Bills.objects.create(
                        code = consecutive.current_number,
                        third_party_id = post_data['expense_third_party_id'],
                        status = 'available',
                        date_bill = post_data['expense_date_due'],
                        enterprise_id = enterpriseId,
                        type_bill_id = 10,
                        created_at = now,
                        updated_at = now,
                        type = 'Expense',
                        total = post_data['subtotal_expenses'],
                        subtotal = post_data['subtotal_expenses'],
                        total_pay = post_data['subtotal_expenses'],
                        taxable_base = post_data['subtotal_expenses'],
                    )

        else :

            expense = models.Bills.objects.create(
                code = consecutive.current_number,
                third_party_id = post_data['expense_third_party_id'] if 'expense_third_party_id' in post_data else None,
                status = 'available',
                date_bill = post_data['expense_date_due'],
                enterprise_id = enterpriseId,
                type_bill_id = 10,
                created_at = now,
                updated_at = now,
                type = 'Expense',
                total = post_data['subtotal_expenses'],
                subtotal = post_data['subtotal_expenses'],
                total_pay = post_data['subtotal_expenses'],
                taxable_base = post_data['expense[taxable_base]'],
            )

        i = 1

        while 'expense_payment_method_'+str(i) in post_data:
            models.Payments.objects.create(
                method_id = post_data['expense_payment_method_'+str(i)],
                transaction_number = post_data['pay_number_payment_method_'+str(i)] if 'pay_number_payment_method_'+str(i) in post_data and post_data['pay_number_payment_method_'+str(i)] != '' else None,
                account = post_data['account_payment_method_'+str(i)],
                ammount = post_data['total_pay_payment_method_'+str(i)],
                bill_id = expense.id,
                created_at = now,
                updated_at = now
            )
            BillCtrl.thirdaccountMovementRegistry(fullCode=post_data['account_payment_method_'+str(i)],enterpriseId=enterpriseId,valueDebit=0,valueCredit=float(post_data['total_pay_payment_method_'+str(i)]),billId=expense.id,state='registered')
            i += 1

        if 'has_bill_check' in post_data and post_data['has_bill_check'] == '1':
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
                            if post_data[baseName + '[reference]'] == 'expense':

                                models.RetentionBills.objects.create(
                                    retention_id = post_data[baseName + '[id]'],
                                    bill_id = expense.id, 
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
                        
                        print(bill.total_pay)
                        
                        billPayment = models.BillPayments.objects.create(
                            payment_bill_id = expense.id ,
                            bill_id = bill.id ,
                            value = value, 
                            pending = pending, 
                            created_at = now, 
                            updated_at = now
                        )

                        total += billTotalRetention 

                    bill.save()
                    print(bill.total_pay)

                i -= 1

            BillCtrl.subaccountMovementRegistry(fullCode='220501',enterpriseId=enterpriseId,valueDebit=total,valueCredit=0,billId=expense.id,state='registered')

        else :
            account = post_data['expense[expenses]']

            BillCtrl.subaccountMovementRegistry(fullCode=account,enterpriseId=enterpriseId,valueDebit=post_data['expense[taxable_base]'],valueCredit=0,billId=expense.id,state='registered')

        # REGISTRO DE CUENTAS ADICIONALES

        # >>>>>>>>> RETE FUENTE

        if retentionValues[0] > 0:

            BillCtrl.subaccountMovementRegistry(fullCode = '236540', enterpriseId = enterpriseId, billId = expense.id, valueDebit = 0,valueCredit = retentionValues[0], state = 'registered')

        # >>>>>>>>> RETE ICA

        if retentionValues[1] > 0:

            BillCtrl.subaccountMovementRegistry(fullCode = '236801', enterpriseId = enterpriseId, billId = expense.id, valueDebit = 0,valueCredit = retentionValues[1], state = 'registered')

        # >>>>>>>>> RETE IVA

        if retentionValues[2] > 0:

            BillCtrl.subaccountMovementRegistry(fullCode = '236701', enterpriseId = enterpriseId, billId = expense.id, valueDebit = 0,valueCredit = retentionValues[2], state = 'registered')

        # IVA GENERADO

        #if 'expense[taxes]' in post_data:

        #    BillCtrl.subaccountMovementRegistry(fullCode='240802',enterpriseId=enterpriseId,valueDebit=post_data['expense[taxes]'],valueCredit=0,billId=expense.id,state='registered')

        consecutive.current_number += 1
        consecutive.updated_at = now
        consecutive.save()

        return JsonResponse({'status': 'success', 'message': 'Comprobante de egreso registrado con exito', 'redirect_to': '/providers/expenses'})


def expenseShow(request, expenseId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_show'},'expenses'):
            return redirect('expenses')

        expense = models.Bills.objects.get(id = expenseId)
        enterpriseId = request.session['enterpriseId']
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId=enterpriseId)
        paymentMethods = models.Payments.objects.filter(bill_id = expenseId)
        paymentsData = []

        for payment in paymentMethods:
            name = ''

            for paymentName in PAYMENT_METHODS:
                print(paymentName)
                print(payment.id)
                if paymentName['id'] == payment.method_id:
                    name = paymentName['name']

            data = {
                'method': name,
                'ammount': payment.ammount,
                'tnumber': payment.transaction_number if payment.transaction_number != None else '',
            }

            paymentsData.append(data)

        totalRetentions = 0
        retentions = models.RetentionBills.objects.filter(bill_id = expenseId)

        for retention in retentions:
            totalRetentions += retention.value

        accountMovements= models.AccountMovements.objects.filter(bill_id = expense.id)
        pendingMovements = models.AccountMovements.objects.filter(bill_id = expense.id)

        totalDebit = models.AccountMovements.objects.filter(bill_id = expense.id).aggregate(total = Sum('value_debit'))
        totalCredit = models.AccountMovements.objects.filter(bill_id = expense.id).aggregate(total = Sum('value_credit'))

        retentionsBill = models.RetentionBills.objects.filter(bill_id = expense.id)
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

        paymentsBill = models.BillPayments.objects.filter(payment_bill_id = expenseId)

        if len(paymentsBill) > 0:

            billsData = []

            for paymentBill in paymentsBill:

                bill = models.Bills.objects.get(id = paymentBill.bill_id)
                billCode = UtilsCtrl.getBillTypeCode(bill)

                billsData.append({
                    'id': bill.id,
                    'code': billCode['billCode'],
                    'date_due': UtilsCtrl.siimpleDateFormatter(bill.date_due,'date'),
                    'total': UtilsCtrl.moneyFormatter(value=bill.total,countDecimals=countDecimals),
                    'ballance': paymentBill.pending,
                    'provider': bill.third_party.business_name,
                    'json': json.dumps(serializers.BillsSerializer(bill).data)
                })

            return render(request,'expenses/show.html',{'expense': expense, 'prefix': 'CE', 'bills': billsData, 'paymentMethods': paymentsData,'totalRetentions':totalRetentions,'accountMovements': accountMovements,'totalDebit': totalDebit,'totalCredit':totalCredit,'retentionsBill': retentionData})

        else :

            expenseTax = expense.total + totalRetentions - expense.taxable_base

            accountsExpense = models.AccountMovements.objects.filter(bill_id = expense.id)
            selectedExpense = 0
            selectedExpenseName = ''

            for accountExpense in accountsExpense:
                if accountExpense.puc_sub_account.full_code[0] == "5":
                    selectedExpense = accountExpense.puc_sub_account.full_code
                    selectedExpenseName = accountExpense.puc_sub_account.name
                    break

            expenseData = {
                'expense': selectedExpense + ' ' + selectedExpenseName,
                'taxable_base': expense.taxable_base,
                'tax':expenseTax,
                'total_retentions':totalRetentions,
                'total': expense.total,
            }

            return render(request,'expenses/show.html',{'expense': expense, 'prefix': 'CE', 'paymentMethods': paymentsData,'totalRetentions':totalRetentions,'accountMovements': accountMovements,'totalDebit': totalDebit,'totalCredit':totalCredit,'expenseData': expenseData,'retentionsBill': retentionData})

def toPayBills(request, providerId):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        bills = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'BillInvoice', status = 'outstanding', third_party_id = providerId) | models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'BillInvoice', status = 'part-payment', third_party_id = providerId)
        bills = bills.order_by('-id')

        billData = []
        expense = { 'total':0, }
        countDecimals = int(UtilsCtrl.getCountDecimals(enterpriseId))
        
        for bill in bills:
            billPrefix = ''
            prefix = models.PrefixBill.objects.filter(bill_id = bill.id).first()
            if prefix != None:
                billPrefix = prefix.prefix 
            data = {
                'id': bill.id,
                'prefix': billPrefix,
                'code': bill.code,
                'date_due': "{0:%Y-%m-%d %H:%M}".format(bill.date_due),
                'total': bill.total,
                'ballance': round(bill.total - bill.total_pay,countDecimals),
                'provider': UtilsCtrl.getThirdName(bill.third_party),
                'status': bill.status,
                'json': json.dumps(serializers.BillsSerializer(bill).data)
            }

            retentionsBill = models.RetentionBills.objects.filter(bill_id = bill.id)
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
                expensesBill = models.Bills.objects.filter(bill_id = bill.id, type = 'Expense')

                for expenseBill in expensesBill:
                    retentionsBill = models.RetentionBills.objects.filter(bill_id = expenseBill.id)

                    for retentionBill in retentionsBill:
                        retention = models.Retentions.objects.get(id = retentionBill.retention_id)
                        retentionsData.append(
                            {
                                'name': retention.name,
                                'value': retentionBill.value
                            }
                        )

            data.update({'retentions': json.dumps(retentionsData)})

            expense['total'] += data['ballance']

            servicesBill = models.ServiceBills.objects.filter(bill_id = bill.id, tax_name__icontains = 'Iva')

            totalIva = 0

            for serviceBill in servicesBill:
                serviceCostPrice = serviceBill.cost_price - (serviceBill.cost_price * serviceBill.discount / 100)
                totalIva += serviceBill.count * serviceCostPrice * serviceBill.percentage / 100

            data.update({'total_iva': totalIva})

            billData.append(data)

        return JsonResponse({'bills': billData})

def expenseBills(request, expenseId):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']

        paymentBills = models.BillPayments.objects.filter(payment_bill_id = expenseId).order_by('-id')
        billData = []
        expense = { 'total':0, }
        countDecimals = int(UtilsCtrl.getCountDecimals(enterpriseId))
        
        for paymentBill in paymentBills:
            bill = models.Bills.objects.get(id = paymentBill.bill_id)
            countPaymentsBill = models.BillPayments.objects.filter(bill_id = bill.id).count()
            billCode = UtilsCtrl.getBillTypeCode(bill)
            data = {
                'id': bill.id,
                'prefix': '',
                'code': billCode['billCode'],
                'date_due': UtilsCtrl.siimpleDateFormatter(bill.date_due,'date'),
                'total': bill.total,
                'ballance': round(paymentBill.pending,countDecimals),
                'provider': UtilsCtrl.getThirdName(bill.third_party),
                'json': json.dumps(serializers.BillsSerializer(bill).data),
                'status': bill.status,
                'value': round(paymentBill.value,countDecimals),
                'count_payments': countPaymentsBill,
            }

            retentionsBill = models.RetentionBills.objects.filter(bill_id = bill.id).union(models.RetentionBills.objects.filter(bill_reference_id = bill.id).exclude(bill_id = expenseId))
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

            retentionsBillExpense= models.RetentionBills.objects.filter(bill_id = expenseId, bill_reference_id = bill.id)

            servicesBill = models.ServiceBills.objects.filter(bill_id = bill.id, tax_name__icontains = 'Iva')
            retentionsExpenseData = []
            
            for retentionBillExpense in retentionsBillExpense:
                retention = models.Retentions.objects.get(id = retentionBillExpense.retention_id)
                retentionsExpenseData.append(
                    {
                        'id': retention.id,
                        'name': retention.name,
                        'value': retentionBillExpense.value,
                        'percentage': retentionBillExpense.percentaje,
                        'type': retentionBillExpense.retention_type
                    }
                )
                totalRetentions += retentionBillExpense.value

            data.update({'ballance': data['ballance'] + totalRetentions})

            expense['total'] += data['ballance']

            data.update({'retentions_expense': json.dumps(retentionsExpenseData)})

            totalIva = 0

            for serviceBill in servicesBill:
                serviceCostPrice = serviceBill.cost_price - (serviceBill.cost_price * serviceBill.discount / 100)
                totalIva += serviceBill.count * serviceCostPrice * serviceBill.percentage / 100

            data.update({'total_iva': totalIva})

            billData.append(data)

        return JsonResponse({'bills': billData})

def debitNotes(request):

    if request.method == 'GET':

        return render(request,'debit_notes_provider/index.html',{'providers_ctrl': 'active','providers_debit_notes_ctrl': 'active'})

def getDebitNotes(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        debitNotes = models.Bills.objects.filter(enterprise_id = enterpriseId,type = 'DebitNoteProvider' ).order_by('-id')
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

            debitNotesData.append({
                'id': debitNote.id,
                'code': noteCode['billCode'],
                'third': UtilsCtrl.getThirdName(third=debitNote.third_party),
                'third_id': debitNote.third_party.id,
                'date': UtilsCtrl.siimpleDateFormatter(date=debitNote.date_bill,typeDate='date'),
                'total': UtilsCtrl.moneyFormatter(debitNote.total, countDecimals),
                'status': BILL_STATES[debitNote.status],
                'bill': billCode['billCode'],
            })
        
        return JsonResponse({'debit_notes': debitNotesData})

def newDebitNote(request):

    if request.method == 'GET':

        return render(request,'debit_notes_provider/new.html',{'providers_ctrl': 'active','providers_debit_notes_ctrl': 'active'})
    
    if request.method == 'POST':

        postData = request.POST
        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        warehouse = int(postData["debit_note[warehouse_id]"])

        noteData = {
            "code" : postData["debit_note[code]"],
            "third_party" : postData["debit_note[third_id]"],
            "date_bill" : datetime.strptime(postData["debit_note[date]"],'%Y-%m-%d'),
            "type" : "DebitNoteProvider",
            "enterprise_id" : enterpriseId, 
            "created_at": now,
            "updated_at": now,
            'status':'outstanding', 
            'observation': postData["debit_note[observation]"],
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
                    resUpdate = ServicesCtrl.updateAveragePrice(serviceId = service.id,count = postData[param+"[count]"],costPrice = postData[param+"[cost_price]"], bill = noteSerializer.data['id'])
                    if resUpdate:
                        StockCtrl.enterStock(serviceId = service.id, count = int(postData[param+"[count]"]), billId = noteSerializer.data['id'], warehouseId = warehouse)
                else:
                    return JsonResponse({'status':'error','message': serviceBillsSerializer.errors})
                
                value += service.average_price * float(postData[param+"[count]"])

                i += 1
        
            consecutive = models.Consecutives.objects.filter(type_bill=9,enterprise_id = enterpriseId).first()
            consecutive.current_number += 1
            consecutive.save()

            # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

            enterpriseId = request.session['enterpriseId']

            # >>>>>>>>> MCIA NO FAB

            BillCtrl.subaccountMovementRegistry(fullCode='143501',enterpriseId=enterpriseId,valueDebit=float(postData["debit_note[subtotal]"]) - float(postData["debit_note[discount]"]),valueCredit=0,billId=noteSerializer.data['id'],state='registered')

            # >>>>>>>>> IVA DESCONTABLE

            BillCtrl.subaccountMovementRegistry(fullCode='240802',enterpriseId=enterpriseId,valueDebit=float(postData["debit_note[total]"]) - float(postData["debit_note[subtotal]"]),valueCredit=0,billId=noteSerializer.data['id'],state='registered')
            
            # >>>>>>>>> PROVEEDORES

            BillCtrl.subaccountMovementRegistry(fullCode='220501',enterpriseId=enterpriseId,valueDebit=0,valueCredit=float(postData["debit_note[total_pay]"]),billId=noteSerializer.data['id'],state='registered')
        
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
                        account = '236540'
            
                    # >>>>>>>>> RETE ICA

                    if retention.retention_type == 1:
                        account = '236801'

                    # >>>>>>>>> RETE IVA

                    if retention.retention_type == 2:
                        account = '236701'

                    BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterpriseId, billId = noteSerializer.data['id'], valueDebit = 0,valueCredit = value, state = 'registered')
            
            return JsonResponse({'status': 'success', 'message': 'Nota débito creada con exito', 'redirect_to': '/providers/debit_notes'})

        return JsonResponse({'status': 'error', 'message': noteSerializer.errors})

def editDebitNote(request, debitNoteId):

    if request.method == 'GET':

        return render(request,'debit_notes_provider/new.html',{'providers_ctrl': 'active','providers_debit_notes_ctrl': 'active', 'debit_note_id':debitNoteId})

    if request.method == 'POST':
        postData = request.POST
        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        warehouse = int(postData["debit_note[warehouse_id]"])

        note = models.Bills.objects.get(id = debitNoteId)

        note.code = postData["debit_note[code]"]
        note.third_party_id = postData["debit_note[third_id]"]
        note.date_bill = datetime.strptime(postData["debit_note[date]"],'%Y-%m-%d')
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
                ServicesCtrl.reverseAveragePrice(serviceId = temp.service_id, bill = note.id)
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

                ServicesCtrl.updateAveragePrice(serviceId = noteService.service_id, count = noteService.count, costPrice = noteService.cost_price, bill = note.id)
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
                    resUpdate = ServicesCtrl.updateAveragePrice(serviceId = service.id,count = postData[param+"[count]"],costPrice = postData[param+"[cost_price]"], bill = note.id)
                    if resUpdate:
                        StockCtrl.enterStock(serviceId = service.id, count = int(postData[param+"[count]"]), billId = note.id, warehouseId = warehouse)
                else:
                    return JsonResponse({'status':'error','message': serviceBillsSerializer.errors})       
            value += service.average_price * float(postData[param+"[count]"])

            i += 1

        # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

        # >>>>>>>>> MCIA NO FAB

        BillCtrl.updateAcountMovement(fullCode='143501',enterpriseId=enterpriseId,valueDebit=float(postData['debit_note[subtotal]']) - float(postData['debit_note[discount]']),valueCredit=0,billId=note.id,state='registered')

        # >>>>>>>>> IVA DESCONTABLE

        BillCtrl.updateAcountMovement(fullCode='240802',enterpriseId=enterpriseId,valueDebit=float(postData["debit_note[total]"]) - float(postData["debit_note[subtotal]"]),valueCredit=0,billId=note.id,state='registered')
            
        # >>>>>>>>> PROVEEDORES

        BillCtrl.updateAcountMovement(fullCode='220501',enterpriseId=enterpriseId,valueDebit=0,valueCredit=float(postData["debit_note[total_pay]"]),billId=note.id,state='registered')
            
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
                    account = '236540'
        
                # >>>>>>>>> RETE ICA

                if retention.retention_type == 1:
                    account = '236801'

                # >>>>>>>>> RETE IVA

                if retention.retention_type == 2:
                    account = '236701'

                models.AccountMovements.objects.filter( puc_sub_account__full_code = account, bill_id = note.id).delete()
                BillCtrl.subaccountMovementRegistry(fullCode = account, enterpriseId = enterpriseId, billId = note.id, valueDebit = 0,valueCredit = value, state = 'registered')

        return JsonResponse({'status': 'success', 'message': 'Nota débito creada con exito', 'redirect_to': '/providers/debit_notes'})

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
            'date': UtilsCtrl.siimpleDateFormatter(debitNote.date_bill, 'date'),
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

        return render(request,'debit_notes_provider/show.html',{'providers_ctrl': 'active','providers_debit_notes_ctrl': 'active', 'debit_note_id':debitNoteId})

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

                return JsonResponse({'status': 'success', 'message': 'Nota anulada correctamente', 'redirect_to': '/providers/debit_notes'})

            else :
                return  JsonResponse({'status': 'error', 'message': 'Se encontraron pagos asociados a la nota seleccionada, para continuar con la anulación por favor gestionarlos directamente'})
        
        return JsonResponse({'status': 'error', 'message': 'Se ha producido un error en la anulación'})
