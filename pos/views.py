from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from data import models, serializers
from utils.controllers import UtilsCtrl
from sipymes.settings import CASH_REGISTER_STATUS, BILL_STATES, RETENTION_TYPES, PAYMENT_METHODS
from stock.controllers import StockCtrl
from billing.controllers import  BillCtrl
from django.db.models import Q

def index(request):

    if request.method == 'GET':

        if  'cashRegister' in request.session and request.session['cashRegister'] != None and 'casher' in request.session and request.session['casher'] != None:
            return render(request,'pos/index.html',{'cash_register_status':'opened'})

        return render(request,'pos/index.html',{'cash_register_stats':'closed'})

def cashRegister(request):

    if request.method == 'GET':

        return render(request,'pos/cash_register.html',{})

def newCashRegister(request):

    if request.method == 'GET':

        return render(request,'pos/new_cash_register.html')

    if request.method == 'POST':
        postData = request.POST
        baseName = 'cash_register'
        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()

        # ******** POST DATA VALIDATIONS ********

        code = 0
        name = ''
        macAddr = ''
        warehouseId = ''
        resolutionCode = ''
        status = 'available'

        if baseName + '[code]' in postData and postData[baseName + '[code]'] != '':
            code = int(postData[baseName + '[code]'])
            exist = models.CashRegisters.objects.filter(enterprise_id = enterpriseId, code = code).first()

            while exist != None:
                code += 1
                exist = models.CashRegisters.objects.filter(enterprise_id = enterpriseId, code = code).first()
        else:
            return JsonResponse({'status':'error','message':'Debe ingresar un código válido'})

        if baseName + '[name]' in postData and postData[baseName + '[name]'] != '':
            name = postData[baseName + '[name]']
        else:
            return JsonResponse({'status':'error','message':'Debe ingresar un nombre válido'})

        if baseName + '[mac_addr]' in postData and postData[baseName + '[mac_addr]'] != '':
            macAddr = postData[baseName + '[mac_addr]']
        else:
            return JsonResponse({'status':'error','message':'Debe ingresar una dirección MAC válida'})

        if baseName + '[warehouse]' in postData and postData[baseName + '[warehouse]'] != '':
            warehouseId = postData[baseName + '[warehouse]']
        else:
            return JsonResponse({'status':'error','message':'Debe enviar una bodega'})

        if baseName + '[resolution_code]' in postData and postData[baseName + '[resolution_code]'] != '':
            resolutionCode = postData[baseName + '[resolution_code]']
        else:
            return JsonResponse({'status':'error','message':'Debe enviar un código de resolución, facturación'})

        if baseName + '[cashers][1]' in postData and postData[baseName + '[cashers][1]'] != '':
            pass
        else:
            return JsonResponse({'status':'error','message':'Debe enviar por lo menos un cajero'})

        if baseName + '[is_available]' not in postData:
            status = 'disabled'

        # ******** ********* 

        # ******** Cash Account Create *********

        subaccountCounter = models.SubAccounts.objects.filter(full_code = '315005', enterprise_id = enterpriseId).first()
        lastThirdAccountCounter = models.ThirdAccounts.objects.filter(sub_account_id = subaccountCounter.id).order_by('-id').first()
        
        newCode = 1

        if lastThirdAccountCounter != None:
            newCode = int(lastThirdAccountCounter.code) + 1

        thirdAccountCounter = models.ThirdAccounts.objects.create(
            name = f'POS {name} ({code})',
            code = str(newCode) if newCode > 9 else '0'+str(newCode),
            sub_account_id = subaccountCounter.id,
            full_code = '315005' + str(newCode) if newCode > 9 else '3150050'+str(newCode),
            initial_balance = 0,
            enterprise_id = enterpriseId,
            created_at = now,
            updated_at = now
        )

        subaccount = models.SubAccounts.objects.filter(full_code = '110510', enterprise_id = enterpriseId).first()
        lastThirdAccount = models.ThirdAccounts.objects.filter(sub_account_id = subaccount.id).order_by('-id').first()

        newCode = 1

        if lastThirdAccount != None:
            newCode = int(lastThirdAccount.code) + 1

        thirdAccount = models.ThirdAccounts.objects.create(
            name = f'POS {name} ({code})',
            code = str(newCode) if newCode > 9 else '0'+str(newCode),
            sub_account_id = subaccount.id,
            full_code = '110510' + str(newCode) if newCode > 9 else '1105100'+str(newCode),
            initial_balance = 0,
            enterprise_id = enterpriseId,
            created_at = now,
            updated_at = now,
            counter_code = thirdAccountCounter.full_code
        )

        BillCtrl.thirdaccountMovementRegistry(fullCode = thirdAccount.full_code, enterpriseId = enterpriseId,  valueDebit = 0, valueCredit = 0, billId = None, state = 'registered')

        BillCtrl.thirdaccountMovementRegistry(fullCode = thirdAccountCounter.full_code, enterpriseId = enterpriseId,  valueDebit = 0, valueCredit = 0, billId = None, state = 'registered')

        # ******* INSERT DATA ********

        try:
            cashRegister = models.CashRegisters.objects.create(
                code = code,
                name = name,
                mac_address = macAddr,
                warehouse_id = warehouseId,
                resolution_code_id = resolutionCode,
                third_account_id = thirdAccount.id,
                enterprise_id = enterpriseId,
                status = status,
                created_at = now,
                updated_at = now
            )

            i = 1

            while baseName + f'[cashers][{i}]' in postData:
                casherRegisterCasher = models.CashRegisterCashers.objects.create(
                    cash_register_id = cashRegister.id,
                    casher_id = postData[baseName + f'[cashers][{i}]'],
                    status = 'available',
                    created_at = now,
                    updated_at = now
                )

                i += 1

        except Exception as e:
            return JsonResponse({'status':'error','message':f'{e}'})

        # ******** *********

        return JsonResponse({'status': 'success', 'message':'Caja registradora creada con exito','redirect_to':'/pos/cash_register'})

def cashRegisterCurrentNumber(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        currentCashRegister =  models.CashRegisters.objects.filter(enterprise_id = enterpriseId).order_by('-id').first()
        currentCode = 1

        if currentCashRegister != None:
            currentCode = currentCashRegister.code + 1

        warehouses = models.WareHouses.objects.filter(enterprise_id = enterpriseId)
        warehousesData = []

        for warehouse in warehouses:
            warehousesData.append({
                'id':warehouse.id,
                'name':warehouse.name,
            })

        #cashers = models.User.objects.filter(enterprise_id = enterpriseId, rol__name = 'Casher')
        cashers = models.User.objects.filter(enterprise_id = enterpriseId)
        cashersData = []

        for casher in cashers:
            cashersData.append({
                'id': casher.id,
                'name': f'{casher.name} {casher.last_name if casher.last_name else ""}',
            })

        data = {
            'current_code': currentCode,
            'warehouses': warehousesData,
            'cashers': cashersData,
        }

        return JsonResponse({'data':data,'status':'success'})

def getCashRegisters(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        cashRegisters = models.CashRegisters.objects.filter(enterprise_id = enterpriseId).order_by('-id')

        cashRegistersData = []

        for cashRegister in cashRegisters:
            cashRegistersData.append({
                'id': cashRegister.id,
                'code': cashRegister.code,
                'name': cashRegister.name,
                'mac_addr': cashRegister.mac_address,
                'warehouse': cashRegister.warehouse.name,
                'status': CASH_REGISTER_STATUS[cashRegister.status],
            })

        return JsonResponse({'data': cashRegistersData, 'status':'success'})

def editCashRegister(request, cashRegisterId):

    if request.method == 'GET':

        return render(request,'pos/new_cash_register.html',{'cash_register': cashRegisterId})

    if request.method == 'POST':
        postData = request.POST
        baseName = 'cash_register'
        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()

        # ******** POST DATA VALIDATIONS ********

        code = 0
        name = ''
        macAddr = ''
        warehouseId = ''
        resolutionCode = ''
        status = ''

        if baseName + '[code]' in postData and postData[baseName + '[code]'] != '':
            code = int(postData[baseName + '[code]'])
        else:
            return JsonResponse({'status':'error','message':'Debe ingresar un código válido'})

        if baseName + '[name]' in postData and postData[baseName + '[name]'] != '':
            name = postData[baseName + '[name]']
        else:
            return JsonResponse({'status':'error','message':'Debe ingresar un nombre válido'})

        if baseName + '[mac_addr]' in postData and postData[baseName + '[mac_addr]'] != '':
            macAddr = postData[baseName + '[mac_addr]']
        else:
            return JsonResponse({'status':'error','message':'Debe ingresar una dirección MAC válida'})

        if baseName + '[warehouse]' in postData and postData[baseName + '[warehouse]'] != '':
            warehouseId = postData[baseName + '[warehouse]']
        else:
            return JsonResponse({'status':'error','message':'Debe enviar una bodega'})

        if baseName + '[resolution_code]' in postData and postData[baseName + '[resolution_code]'] != '':
            resolutionCode = postData[baseName + '[resolution_code]']
        else:
            return JsonResponse({'status':'error','message':'Debe enviar un código de resolución, facturación'})

        if baseName + '[cashers][1]' in postData and postData[baseName + '[cashers][1]'] != '':
            pass
        else:
            return JsonResponse({'status':'error','message':'Debe enviar por lo menos un cajero'})

        if baseName + '[is_available]' not in postData:
            status = 'disabled'

        # ******** ********* 

        # ******* INSERT DATA ********

        try:
            cashRegister = models.CashRegisters.objects.get(id = cashRegisterId)

            if cashRegister.status == 'active' or cashRegister.status == 'paused':
                status = cashRegister.status
            else:
                if status == '' and cashRegister.status == 'disabled':
                    status = 'available'
                if status == '' and cashRegister.status != 'disabled':
                    status = cashRegister.status

            cashRegister.code = code
            cashRegister.name = name
            cashRegister.mac_address = macAddr
            cashRegister.warehouse_id = warehouseId
            cashRegister.resolution_code_id = resolutionCode 
            cashRegister.status =status
            cashRegister.updated_at = now
            cashRegister.save()

            models.CashRegisterCashers.objects.filter(cash_register_id = cashRegisterId).delete()

            i = 1

            while baseName + f'[cashers][{i}]' in postData:
                casherRegisterCasher = models.CashRegisterCashers.objects.create(
                    cash_register_id = cashRegister.id,
                    casher_id = postData[baseName + f'[cashers][{i}]'],
                    status = 'available',
                    created_at = now,
                    updated_at = now
                )

                i += 1

        except Exception as e:
            return JsonResponse({'status':'error','message':f'{e}'})

        # ******** ********* 

        return JsonResponse({'status': 'success', 'message':'Caja registradora actualizada con exito','redirect_to':'/pos/cash_register'})

def getCashRegister(request, cashRegisterId):

    if request.method == 'GET':
        cashRegister = models.CashRegisters.objects.get(id = cashRegisterId)
        cashers = models.CashRegisterCashers.objects.filter(cash_register_id = cashRegisterId)

        cashRegisterData = {
            'id':cashRegister.id,
            'code':cashRegister.code,
            'name':cashRegister.name,
            'status':cashRegister.status,
            'mac_address':cashRegister.mac_address,
            'warehouse':cashRegister.warehouse.id,
            'resolution_code':cashRegister.resolution_code.id if cashRegister.resolution_code else '',
            'status_to_show': CASH_REGISTER_STATUS[cashRegister.status],
            'warehouse_name':cashRegister.warehouse.name,
        }

        cashersData = []

        for casher in cashers:
            cashersData.append({
                'id': casher.id,
                'casher':casher.casher.id,
                'status':casher.status,
                'full_name':f'{casher.casher.name} {casher.casher.last_name if casher.casher.last_name else ""}' ,
            })

        dataResponse = {
            'cash_register': cashRegisterData,
            'cashers': cashersData
        }

        return JsonResponse({'data': dataResponse,'status':'success'})

def showCashRegister(request, cashRegisterId):

    if request.method == 'GET':

        return render(request,'pos/show_cash_register.html',{'cash_register': cashRegisterId})

def disableCashRegister(request, cashRegisterId):

    if request.method == 'GET':
        cashRegister = models.CashRegisters.objects.get(id = cashRegisterId)
        now = UtilsCtrl.getTimeData()

        if cashRegister.status != 'active' and cashRegister.status != 'paused':
            cashRegister.status = 'disabled'
            cashRegister.updated_at = now
            cashRegister.save()

            return JsonResponse({'status':'success','message':'Caja registradora deshabilitada correctamente','redirect_to':'/pos/cash_register'})

        return JsonResponse({'status':'error','message':'La caja se encuentra en uso, no se puede inhabilitar'})

def cashRegisterBills(request):

    if request.method == 'GET':
        params = ''
        if 'log_id' in request.GET:
            params += f'log_id={request.GET["log_id"]}&'

        return render(request,'pos/cash_register_bills.html',{'params': params})

def getCashRegisterBills(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        logId = request.GET['log_id'] if 'log_id' in request.GET else None
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)

        if logId:
            try:
                cashRegisterStatusLog = models.CashRegisterStatusLog.objects.get(id = logId)
                cashRegisterBills = models.CashRegisterBills.objects.filter(cash_register_session_id = cashRegisterStatusLog.cash_register_session.id).order_by('-id')
            except Exception as e:
                return JsonResponse({'status': 'error', 'message': 'No se encuentran facturas relacionadas'})
        else:
            cashRegisterBills = models.CashRegisterBills.objects.filter(cash_register__enterprise_id = enterpriseId).order_by('-id')


        cashRegisterBillsData = []

        for cashRegisterBill in cashRegisterBills:
            bill = models.Bills.objects.get(id = cashRegisterBill.bill.id)
            billData = UtilsCtrl.getBillTypeCode(bill)

            cashRegisterBillsData.append({
                'id': cashRegisterBill.id,
                'bill_id':bill.id,
                'code': billData['billCode'],
                'cash_register_id': cashRegisterBill.cash_register.id,
                'cash_register_name': cashRegisterBill.cash_register.name,
                'status': BILL_STATES[bill.status],
                'client': UtilsCtrl.getThirdName(bill.third_party),
                'date_bill': UtilsCtrl.siimpleDateFormatter(bill.created_at,'date'),
                'time_bill': UtilsCtrl.siimpleDateFormatter(bill.created_at,'time'),
                'total': UtilsCtrl.moneyFormatter(bill.total, countDecimals) ,
                'balance': UtilsCtrl.moneyFormatter(bill.total - bill.total_pay, countDecimals),
            })

        return JsonResponse({'data': cashRegisterBillsData,'status':'success'})

def showCashRegisterBill(request, cashRegisterBillId):

    if request.method == 'GET':

        return render(request,'pos/show_cash_register_bills.html',{'bill':cashRegisterBillId})

def getCashRegisterBill(request, cashRegisterBillId):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        cashRegisterBill = models.CashRegisterBills.objects.get(id = cashRegisterBillId)
        bill = cashRegisterBill.bill
        billInfo = UtilsCtrl.getBillTypeCode(bill)
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)
        servicesBill = models.ServiceBills.objects.filter(bill_id = bill.id)
        servicesBillData = []
        retentionsBill = models.RetentionBills.objects.filter(bill_id = bill.id)
        retentionsBillData = []
        unitsCount = 0
        paymentBill = models.BillPayments.objects.filter(bill_id = bill.id).first()
        payment = models.Payments.objects.filter(bill_id = paymentBill.payment_bill.id).first()
        paymentMethodName = ''

        for paymentMethod in PAYMENT_METHODS:
            if paymentMethod['id'] == payment.method_id:
                paymentMethodName = paymentMethod['name']

        for serviceBill in servicesBill:
            service = serviceBill.service
            tax = models.Taxes.objects.get(id = serviceBill.tax_id)

            servicesBillData.append({
                'code':service.barcode,
                'name':service.name,
                'tax':tax.name,
                'discount': UtilsCtrl.moneyFormatter(serviceBill.discount,countDecimals) ,
                'count':serviceBill.count,
                'price':UtilsCtrl.moneyFormatter(serviceBill.cost_price_tax,countDecimals) ,
                'total':UtilsCtrl.moneyFormatter(serviceBill.total,countDecimals) ,
            })

            unitsCount += serviceBill.count

        billData = {
            'id':bill.id,
            'code':billInfo['billCode'],
            'client': UtilsCtrl.getThirdName(bill.third_party),
            'client_id': bill.third_party.number_doc,
            'client_address': bill.third_party.address,
            'date_bill': UtilsCtrl.siimpleDateFormatter(bill.created_at,'dateTime'),
            'seller': bill.seller.name + ' ' + bill.seller.last_name,
            'casher': f'{cashRegisterBill.casher.name} {cashRegisterBill.casher.last_name if cashRegisterBill.casher.last_name else ""}' ,
            'cash_register':cashRegisterBill.cash_register.name,
            'status': BILL_STATES[bill.status],
            'services_count':len(servicesBill),
            'units_count':unitsCount,
            'observations':bill.observation,
            'message': bill.message,
            'subtotal': UtilsCtrl.moneyFormatter(bill.subtotal,countDecimals),
            'taxes': UtilsCtrl.moneyFormatter(bill.total - bill.taxable_base,countDecimals),
            'discount':UtilsCtrl.moneyFormatter(bill.discount,countDecimals),
            'total':UtilsCtrl.moneyFormatter(bill.total,countDecimals),
            'balance':UtilsCtrl.moneyFormatter(bill.total - bill.total_pay,countDecimals),
            'payment_method': paymentMethodName,
        }

        for retentionBill in retentionsBill:
            retention = retentionBill.retention

            retentionsBillData.append({
                'type':RETENTION_TYPES[retention.retention_type],
                'name': retention.name,
                'percentage': retentionBill.percentaje,
                'total': UtilsCtrl.moneyFormatter(retentionBill.value.countDecimals),
            })

        data = {
            'bill': billData,
            'bill_services': servicesBillData,
            'bill_retentions': retentionsBillData,
        }

        return JsonResponse({'data': data, 'status':'success'})

def cashRegisterIncomes(request):

    if request.method == 'GET':

        return render(request,'pos/cash_register_incomes.html',{})

def getCashRegisterIncomes(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)
        cashRegisterBills = models.CashRegisterBills.objects.filter(cash_register__enterprise_id = enterpriseId).order_by('-id')
        cashRegisterIncomesData = []

        for cashRegisterBill in cashRegisterBills:
            bill = models.Bills.objects.get(id = cashRegisterBill.bill.id)
            billPayments = models.BillPayments.objects.filter(bill_id = bill.id)
            billData = UtilsCtrl.getBillTypeCode(bill)

            for paymentBill in billPayments:
                income = models.Bills.objects.get(id = paymentBill.payment_bill.id)

                incomeData = UtilsCtrl.getBillTypeCode(income)

                cashRegisterIncomesData.append({
                    'id': cashRegisterBill.id,
                    'bill_id':bill.id,
                    'bill_code': billData['billCode'],
                    'income_id':income.id,
                    'income_code': incomeData['billCode'],
                    'income_concept': income.observation,
                    'income_status': BILL_STATES[income.status],
                    'client': UtilsCtrl.getThirdName(bill.third_party),
                    'cash_register_id': cashRegisterBill.cash_register.id,
                    'cash_register_name': cashRegisterBill.cash_register.name,
                    'date_income': UtilsCtrl.siimpleDateFormatter(income.created_at,'dateTime'),
                    'total': UtilsCtrl.moneyFormatter(income.total, countDecimals) ,
                })

        return JsonResponse({'data': cashRegisterIncomesData,'status':'success'})


def showCashRegisterIncome(request, cashRegisterBillId):

    if request.method == 'GET':

        return render(request,'pos/show_cash_register_incomes.html',{'bill':cashRegisterBillId})

def getCashRegisterIncome(request, cashRegisterBillId):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)
        cashRegisterBill = models.CashRegisterBills.objects.get(id = cashRegisterBillId)
        bill = cashRegisterBill.bill
        billInfo = UtilsCtrl.getBillTypeCode(bill)
        billPayment = models.BillPayments.objects.filter(bill_id = bill.id).first()
        income = billPayment.payment_bill
        incomeData = UtilsCtrl.getBillTypeCode(income)

        incomeData = {
            'id': income.id,
            'code': incomeData['billCode'],
            'client': UtilsCtrl.getThirdName(income.third_party),
            'seller': bill.seller.name + ' ' + bill.seller.last_name,
            'cash_register_name': cashRegisterBill.cash_register.name,
            'date_income': UtilsCtrl.siimpleDateFormatter(income.created_at,'dateTime'),
            'casher': cashRegisterBill.casher.name + ' ' + cashRegisterBill.casher.last_name,
            'status': BILL_STATES[income.status],
            'concept': income.observation,
            'total': UtilsCtrl.moneyFormatter(income.total,countDecimals),
        }

        billData= {
            'code':billInfo['billCode'],
            'date':UtilsCtrl.siimpleDateFormatter(bill.created_at,'date'),
            'date_due':UtilsCtrl.siimpleDateFormatter(bill.date_due,'date'),
            'total':UtilsCtrl.moneyFormatter(bill.total,countDecimals),
            'balance':UtilsCtrl.moneyFormatter(bill.total - bill.total_pay,countDecimals),
        }

        retentionsBill = models.RetentionBills.objects.filter(bill_id = bill.id)
        retentionsData = []

        for retentionBill in retentionsBill:

            retentionsData.append({
                'bill_code': billData['billCode'],
                'retention_type': RETENTION_TYPES[retentionBill.retention_type],
                'name': retentionBill.retention.name,
                'percentage': retentionBill.percentaje,
                'total': UtilsCtrl.moneyFormatter(retentionBill.value, countDecimals),
            })

        paymentMethods = models.Payments.objects.filter(bill_id = income.id)
        paymentMethodsData = []

        for paymentMethod in paymentMethods:

            paymentMethodsData.append({
                'name': PAYMENT_METHODS[paymentMethod.method_id - 1]['name'],
                'transaction_number': paymentMethod.transaction_number if paymentMethod.transaction_number != None else 'N/A',
                'pay_value':UtilsCtrl.moneyFormatter(paymentMethod.ammount, countDecimals),
            })

        data = {
            'income': incomeData,
            'bill': billData,
            'retentions': retentionsData,
            'payment_methods': paymentMethodsData,
        }

        return JsonResponse({'data': data, 'status':'success'})

def cashRegisterInit(request):

    if request.method=='POST':
        postData = request.POST
        now = UtilsCtrl.getTimeData()

        if  'cashRegister' in request.session and request.session['cashRegister'] != None:
            request.session['cashRegister'] = None #Retirar cuando se implemente el registro de inicio de sesión
            request.session['casher'] = None #Retirar cuando se implemente el registro de inicio de sesión
            return JsonResponse({'status': 'error', 'message': 'Se encuentra una caja abierta en este punto de acceso'})

        if 'cash_register' in postData and 'casher' in postData and postData['cash_register'] != '' and postData['casher'] != '':
            request.session['cashRegister'] = postData['cash_register']
            request.session['casher'] = postData['casher']

            casher = models.CashRegisterCashers.objects.get(id = postData['casher']).casher.id

            cashRegisterLastStatusLog = models.CashRegisterStatusLog.objects.filter(status='closed', cash_register_id = postData['cash_register']).order_by('-id').first()

            initAmount = 0

            if cashRegisterLastStatusLog:
                initAmount = cashRegisterLastStatusLog.amount_left

            cashRegisterSession = models.CashRegisterSessions.objects.create(
                cash_register_id = postData['cash_register'],
                casher_id = casher,
                init_amount = initAmount,
                amount_left = initAmount,
                init_date = now
            )

            models.CashRegisterStatusLog.objects.create(
                cash_register_id = postData['cash_register'],
                casher_id = casher,
                status = 'started',
                last_satatus = 0,
                init_amount = initAmount,
                final_amount = 0,
                amount_left = 0,
                created_at = now,
                cash_register_session_id = cashRegisterSession.id
                
            )
            
            models.CashRegisterStatusLog.objects.create(
                cash_register_id = postData['cash_register'],
                casher_id = casher,
                status = 'active',
                last_satatus = 0,
                init_amount = 0,
                final_amount = 0,
                amount_left = 0,
                created_at = now,
                cash_register_session_id = cashRegisterSession.id
            )

        else:
            return JsonResponse({'status': 'error', 'message': 'Todos los campos son obligaorios para iniciar una sesión de POS'})

        if  'cashRegister' in request.session and request.session['cashRegister'] != None and 'casher' in request.session and request.session['casher'] != None:
            return JsonResponse({'status':'success','message':'Sesión iniciada con exito', 'redirect_to':'/pos'})
        
        return JsonResponse({'status': 'error', 'message': 'No se pudo completar la solicitud por favor intente nuevamente'})

def cashRegisterClose(request):

    if request.method == 'GET':
        
        now = UtilsCtrl.getTimeData()
        enterpriseId = request.session['enterpriseId']
        casher = models.CashRegisterCashers.objects.get(id = request.session['casher']).casher.id
        cashRegisterSession = models.CashRegisterSessions.objects.filter(cash_register_id = request.session['cashRegister']).order_by('-id').first()
        initAmount = cashRegisterSession.init_amount

        cashRegisterBills = models.CashRegisterBills.objects.filter(cash_register_session_id = cashRegisterSession.id, bill__type='BillSale')

        totalAmount = initAmount

        for cashRegisterBill in cashRegisterBills:
            totalAmount += cashRegisterBill.bill.total

        cashRegisterSession.end_date = now
        cashRegisterSession.save()

        models.CashRegisterStatusLog.objects.create(
            cash_register_id = request.session['cashRegister'],
            casher_id = casher,
            status = 'closed',
            last_satatus = 0,
            init_amount = initAmount,
            final_amount = totalAmount,
            amount_left = 0,
            created_at = now,
            init_date = cashRegisterSession.created_at,
            cash_register_session_id = cashRegisterSession.id
        )

        # ********** CREA REGISTRO DE ARQUEO ********* 

        productsCount = 0
        unitsCount = 0
        lastBill = 0

        for sessionBill in cashRegisterBills:
            bill = sessionBill.bill
            servicesBill = models.ServiceBills.objects.filter(bill_id = bill.id)

            for serviceBill in servicesBill:
                if serviceBill.service.is_service == 0:
                    productsCount += 1
                    unitsCount += serviceBill.count

            lastBill = bill.id

        crReconciliation = models.CashRegisterReconciliation.objects.create(
            cash_register_session_id = cashRegisterSession.id,
            sales_count= len(cashRegisterBills),
            line_details_count = 0,
            init_bill_id = cashRegisterBills[0].bill.id,
            last_bill_id = lastBill,
            products_count = productsCount,
            units_count = unitsCount,
            enterprise_id = enterpriseId
        )

        # ********** FIN **********

        request.session['cashRegister'] = None #Retirar cuando se implemente el registro de inicio de sesión
        request.session['casher'] = None #Retirar cuando se implemente el registro de inicio de sesión

        return JsonResponse({'status': 'success', 'message': 'Caja cerrada con exito', 'redirect_to': f'/pos/cash_register_reconciliation?cr_reconciliation_id={crReconciliation.id}'})

def getCashRegisterStatus(request):

    if request.method == 'GET':

        cashRegister = models.CashRegisters.objects.get(id = request.session['cashRegister'])

        cashRegisterLastStatusLog = models.CashRegisterStatusLog.objects.filter(cash_register_id = cashRegister.id).order_by('-id').first()

        cashRegisterData = {
            'id':cashRegister.id,
            'name':cashRegister.name,
            'status': CASH_REGISTER_STATUS[cashRegisterLastStatusLog.status],
            'last_update_date': "{0:%H:%M:%S}".format(cashRegisterLastStatusLog.created_at),
        }

        casher = models.CashRegisterCashers.objects.get(id = request.session['casher'])
        casherData = {
            'id': casher.id,
            'name': f'{casher.casher.name} {casher.casher.last_name if casher.casher.last_name else ""}' ,
        }

        resolutionCode = models.ResolutionsCodes.objects.get(id = cashRegister.resolution_code.id)
        resolutionCodeData = {
            'id':resolutionCode.id,
            'prefix':resolutionCode.prefix,
            'current_number':resolutionCode.current_number,
        }

        data = {
            'cash_register':cashRegisterData,
            'casher':casherData, 
            'resolution_code': resolutionCodeData,
        }

        return JsonResponse({'status':'success','data':data})

def newBill(request):

    if request.method == 'POST':

        postData = request.POST
        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        baseName = 'new_bill_pos'

        # ****** data validations *********

        if f'{baseName}[client]' in postData and  postData[f'{baseName}[client]'] != '':
            pass
        else:
            return JsonResponse({'status':'error', 'message':'Debe seleccionar un cliente'})

        if f'{baseName}[seller]' in postData and  postData[f'{baseName}[seller]'] != '':
            pass
        else:
            return JsonResponse({'status':'error', 'message':'Debe seleccionar un vendedor'})
            
        if 'service_1[id]' in postData:
            pass
        else:
            return JsonResponse({'status':'error', 'message':'Debe seleccionar al menos un artículo'})

        cashRegister = models.CashRegisters.objects.get(id = request.session['cashRegister'])
        prefixId = cashRegister.resolution_code.id
        client = models.ThirdParties.objects.get(id = postData[baseName + '[client]'])
        resolutionCode = models.ResolutionsCodes.objects.get(id = prefixId)

        warehouse = cashRegister.warehouse

        # ********* Bill Create *********

        billData = {
            "code" : resolutionCode.current_number,
            "prefix" : prefixId,
            "code_auto" : 1,
            "third_party" : client.id,
            "address" : client.address,
            "email" : client.email,
            "date_bill" : now,
            "date_due" : now.date(),
            "pay_format_id" : postData[baseName + '[payment_format]'],
            "seller" : postData[baseName + '[seller]'],
            "type" : "BillSale",
            "enterprise_id" : enterpriseId, 
            "created_at": now,
            "updated_at": now,
            'status':'outstanding', 
            #'message': post_data["bill_sale[message]"],
            #'observation': post_data["bill_sale[observation]"],
            'type_bill_id':4, 
            'total': postData[baseName + '[total]'],
            'subtotal': postData[baseName + '[subtotal_wd]'],
            'discount': postData[baseName + '[discount]'],
            'total_pay': 0,
            'taxable_base': postData[baseName + '[subtotal_wd]'],
            "warehouse": warehouse.id, 
        }

        billSerializer = serializers.BillsSerializer(data = billData)

        if billSerializer.is_valid():
            billSerializer.save()
            billId = billSerializer.data['id']

            i = 1

            mciaNoFab = 0

            # ****** services bill create *********

            while f'service_{i}[id]' in postData:

                baseNameService = f'service_{i}'
                service = models.Services.objects.get(id = postData[baseNameService + '[id]'])
                #tax = models.Taxes.objects.get(id = post_data[param+"[tax_id]"])
                tax = models.Taxes.objects.get(id = service.tax_id)

                serviceData = {
                    'bill': billId, 
                    'service': service.id,
                    'code': service.code,
                    'name': service.name,
                    'tax_id': tax.id,
                    'tax_name': tax.name, 
                    'percentage': tax.percentage, 
                    'discount': postData[baseNameService + "[discount]"],
                    'count': postData[baseNameService + "[count]"],
                    'cost_price': postData[baseNameService + "[price_sold_wd]"],
                    'barcode': service.barcode,
                    'row_id': i,
                    'created_at': now, 
                    'updated_at': now, 
                    'cost_price_tax': postData[baseNameService + "[price_sold_tax]"],
                    'total': postData[baseNameService + "[total]"],
                    'sub_total': postData[baseNameService + "[subtotal]"],
                    'cost_price_with_discount': postData[baseNameService + "[price_sold]"],
                    'average_price': service.average_price,
                }

                #if str(tax.id) in taxesData:
                #    taxesData[str(tax.id)] += float(post_data[param+"[total]"]) - float(post_data[param+"[sub_total]"])
                #else:
                #    taxesData[str(tax.id)] = float(post_data[param+"[total]"]) - float(post_data[param+"[sub_total]"])
                
                serviceBillsSerializer = serializers.ServiceBillsSerializer(data = serviceData)

                if serviceBillsSerializer.is_valid():
                    serviceBillsSerializer.save()
                    StockCtrl.comesOutStock(serviceId = service.id,count = int(postData[baseNameService + "[count]"]),billId = billId, warehouseId= postData[baseNameService + '[warehouse]'])
                    mciaNoFab += service.average_price * float(postData[baseNameService + "[count]"])
                else:
                    return JsonResponse({'status':'error','message': serviceBillsSerializer.errors})
                
                i += 1
            
            resolutionCode.current_number += 1
            resolutionCode.save()

            # >>>>>>>>> ACCOUNTS REGISTRY <<<<<<<<<

            enterpriseId = request.session['enterpriseId']

            # >>>>>>>>> CLIENTES

            BillCtrl.subaccountMovementRegistry(fullCode = '130505', enterpriseId = enterpriseId, billId = billId, valueDebit = postData[baseName + "[total]"],valueCredit = 0, state = 'registered')

            # >>>>>>>>> COMERCIO AL X MAYOR Y MENOR 

            BillCtrl.subaccountMovementRegistry(fullCode = '413595', enterpriseId = enterpriseId, billId = billId, valueDebit = 0,valueCredit = postData[baseName + "[subtotal]"], state = 'registered')

            # >>>>>>>>> IVA GENERADO 

            BillCtrl.subaccountMovementRegistry(fullCode = '240801', enterpriseId = enterpriseId, billId = billId, valueDebit = 0,valueCredit = postData[baseName + "[taxes]"], state = 'registered', concept= f'Impuesto a las ventas cobrado')

            # >>>>>>>>>> MCIA NO FAB

            BillCtrl.subaccountMovementRegistry(fullCode = '143501', enterpriseId = enterpriseId, billId = billId, valueDebit = 0,valueCredit = mciaNoFab, state = 'registered')

            BillCtrl.subaccountMovementRegistry(fullCode = '613595', enterpriseId = enterpriseId, billId = billId, valueDebit = mciaNoFab,valueCredit = 0, state = 'registered')


            cashRegisterSession = models.CashRegisterSessions.objects.filter(cash_register_id = request.session['cashRegister']).order_by('-id').first()

            cashRegisterSession.amount_left += float(postData[baseName + '[total]']) 
            cashRegisterSession.save()

            cashRegisterCasher = models.CashRegisterCashers.objects.get(id = request.session['casher'])

            cashRegisterBill = models.CashRegisterBills.objects.create(
                cash_register_id = request.session['cashRegister'],
                casher_id = cashRegisterCasher.casher.id,
                bill_id = billId,
                created_at = now,
                updated_at = now,
                cash_register_session_id = cashRegisterSession.id
            )

            # ****** Create Income ******
            consecutive = models.Consecutives.objects.filter(type_bill = 10, enterprise_id = enterpriseId).first()

            income = models.Bills.objects.create(
                    code = consecutive.current_number,
                    third_party_id = postData[baseName + '[client]'],
                    status = 'available',
                    date_bill = now,
                    enterprise_id = enterpriseId,
                    type_bill_id = 10,
                    created_at = now,
                    updated_at = now,
                    type = 'Income',
                    total = postData[baseName + '[total]'],
                    subtotal = postData[baseName + '[total]'],
                    total_pay = postData[baseName + '[total]'],
                    taxable_base = postData[baseName + '[total]'],
                )

            consecutive.current_number += 1
            consecutive.updated_at = now
            consecutive.save()

            payment = models.Payments.objects.create(
                method_id = postData[baseName + '[payment_method]'],
                transaction_number = None,
                account = cashRegister.third_account.full_code,
                ammount = postData[baseName + '[total]'],
                bill_id = income.id,
                created_at = now,
                updated_at = now
            )
            
            BillCtrl.thirdaccountMovementRegistry(fullCode=payment.account,enterpriseId=enterpriseId,valueDebit=postData[baseName + '[total]'],valueCredit=0,billId=income.id,state='registered')

            bill = models.Bills.objects.get(id = billId)
            bill.total_pay = postData[baseName + '[total]']
            bill.status= 'paid'

            billPayment = models.BillPayments.objects.create(
                payment_bill_id = income.id ,
                bill_id = bill.id ,
                value = postData[baseName + '[total]'], 
                pending = 0, 
                created_at = now, 
                updated_at = now
            )

            bill.save()

            BillCtrl.subaccountMovementRegistry(fullCode='130505',enterpriseId=enterpriseId,valueDebit=0,valueCredit=postData[baseName + '[total]'],billId=income.id,state='registered')


            return JsonResponse({'status': 'success', 'message': 'Factura creada con exito','data':{'cash_register_bill': cashRegisterBill.id}})

        return JsonResponse({'status':'error', 'message': billSerializer.errors})

def cashRegisterPause(request):

    if request.method == 'GET':

        now = UtilsCtrl.getTimeData()
        casher = models.CashRegisterCashers.objects.get(id = request.session['casher']).casher.id

        models.CashRegisterStatusLog.objects.create(
            cash_register_id = request.session['cashRegister'],
            casher_id = casher,
            status = 'paused',
            last_satatus = 0,
            init_amount = 0,
            final_amount = 0,
            amount_left = 0,
            created_at = now
        )

        return JsonResponse({'status':'success', 'message':'Caja en pausa', 'redirect_to':'/pos/'})

def cashRegisterActive(request):

    if request.method == 'GET':

        now = UtilsCtrl.getTimeData()
        casher = models.CashRegisterCashers.objects.get(id = request.session['casher']).casher.id

        models.CashRegisterStatusLog.objects.create(
            cash_register_id = request.session['cashRegister'],
            casher_id = casher,
            status = 'active',
            last_satatus = 0,
            init_amount = 0,
            final_amount = 0,
            amount_left = 0,
            created_at = now
        )

        return JsonResponse({'status':'success', 'message':'Caja activa', 'redirect_to':'/pos/'})

def cashRegisterClosed(request):

    if request.method == 'GET':

        return render(request,'pos/cash_register_closed.html',{})

def getCashRegistersClosed(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)
        closedCashRegistersStatusLog = models.CashRegisterStatusLog.objects.filter(status = 'closed', cash_register__enterprise_id = enterpriseId).order_by('-id')
        data = []

        for cashRegisterStatusLog in closedCashRegistersStatusLog:
            data.append({
                'id':cashRegisterStatusLog.id,
                'cash_register_code':cashRegisterStatusLog.cash_register.code,
                'cash_register_name':cashRegisterStatusLog.cash_register.name,
                'init_date': UtilsCtrl.siimpleDateFormatter(cashRegisterStatusLog.init_date,'dateTime') ,
                'final_date':UtilsCtrl.siimpleDateFormatter(cashRegisterStatusLog.created_at,'dateTime'),
                'init_amount': UtilsCtrl.moneyFormatter(cashRegisterStatusLog.init_amount, countDecimals),
                'final_amount':UtilsCtrl.moneyFormatter(cashRegisterStatusLog.final_amount, countDecimals),
                'casher':f'{cashRegisterStatusLog.casher.name} {cashRegisterStatusLog.casher.last_name}',
                'status': CASH_REGISTER_STATUS[cashRegisterStatusLog.status]
            })

        cashRegisters = models.CashRegisters.objects.filter(enterprise_id = enterpriseId)

        for cashRegister in cashRegisters:
            cashRegisterStatusLog = models.CashRegisterStatusLog.objects.filter(cash_register_id = cashRegister.id).order_by('-id').first()

            if cashRegisterStatusLog and cashRegisterStatusLog.status != 'closed':
                data.append({
                    'id':cashRegisterStatusLog.id,
                    'cash_register_code':cashRegisterStatusLog.cash_register.code,
                    'cash_register_name':cashRegisterStatusLog.cash_register.name,
                    'init_date': UtilsCtrl.siimpleDateFormatter(cashRegisterStatusLog.init_date,'dateTime') ,
                    'final_date':'',
                    'init_amount': UtilsCtrl.moneyFormatter(cashRegisterStatusLog.init_amount, countDecimals),
                    'final_amount':UtilsCtrl.moneyFormatter(cashRegisterStatusLog.final_amount, countDecimals),
                    'casher':f'{cashRegisterStatusLog.casher.name} {cashRegisterStatusLog.casher.last_name}',
                    'status': CASH_REGISTER_STATUS[cashRegisterStatusLog.status]
                })

        return JsonResponse({'status':'success','data': data})

def cashRegisterReconciliation(request):

    if request.method == 'GET':

        params = request.GET

        paramsStr = '' 

        for key in params:
            paramsStr += f'{key}={params[key]}'

        return render(request,'pos/cash_register_reconciliation.html',{'params': paramsStr})

def cashRegisterReconciliationGet(request):
    
    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        cashRegisterId = request.GET['cr_id'] if 'cr_id' in request.GET else None
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)
        cashRegisterReconciliations = models.CashRegisterReconciliation.objects.filter(enterprise_id = enterpriseId).order_by('-id')

        if cashRegisterId:
            cashRegisterReconciliations = models.CashRegisterReconciliation.objects.filter(enterprise_id = enterpriseId, cash_register_session__cash_register_id = cashRegisterId).order_by('-id')

        cashReconciliationsData = []

        i = 1

        for cashReconciliation in cashRegisterReconciliations:
            data = {
                'item': i,
                'id': cashReconciliation.id,
                'created_at': UtilsCtrl.siimpleDateFormatter(cashReconciliation.created_at, 'dateTime'),
                'sales_count': cashReconciliation.sales_count,
                'amount': UtilsCtrl.moneyFormatter(cashReconciliation.cash_register_session.amount_left, countDecimals) 
            }

            cashReconciliationsData.append(data)

            i += 1

        return JsonResponse({'status': 'success', 'data': cashReconciliationsData })

def cashRegisterReconciliationGetById(request, crReconciliationId):

    if request.method == 'GET':
        
        enterpriseId = request.session['enterpriseId']
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)
        crReconciliation = models.CashRegisterReconciliation.objects.get(id = crReconciliationId)
        crReconciliationData = []

        crSession = crReconciliation.cash_register_session

        # ******** GENERAL DATA ***********

        initBillCode = UtilsCtrl.getBillTypeCode(crReconciliation.init_bill)
        lastBillCode = UtilsCtrl.getBillTypeCode(crReconciliation.last_bill)

        generalData = {
            'id': crReconciliationId,
            'total_amount': UtilsCtrl.moneyFormatter(crReconciliation.cash_register_session.amount_left, countDecimals),
            'init_date': UtilsCtrl.siimpleDateFormatter(crSession.init_date, 'dateTime'),
            'end_date': UtilsCtrl.siimpleDateFormatter(crSession.end_date, 'dateTime'),
            'cash_register': crSession.cash_register.id,
            'cash_register_name': crSession.cash_register.name,
            'casher': crSession.casher.id,
            'casher_name': f'{crSession.casher.name} {crSession.casher.last_name if crSession.casher.last_name else ""}',
            'sales_count': crReconciliation.sales_count,
            'line_details_count': crReconciliation.line_details_count,
            'init_bill': initBillCode['billCode'],
            'last_bill': lastBillCode['billCode'],
            'products_count': crReconciliation.products_count,
            'units_count': crReconciliation.units_count
        }

        # ********** END **********

        # ********** SALES DATA **********

        crSessionBills = models.CashRegisterBills.objects.filter(cash_register_session_id = crSession.id)

        baseCash = 0
        baseCashCount = 0
        totalInvoices = 0
        totalInvoicesCount = 0
        cashSales = 0
        cashSalesCount = 0
        checkSales = 0
        checkSalesCount = 0
        depositSales = 0
        depositSalesCount = 0
        debitCardSales = 0
        debitCardSalesCount = 0
        creditCardSales = 0
        creditCardSalesCount = 0
        bankTransferSales = 0
        bankTransferSalesCount = 0
        thirdPartyBalanceSales = 0
        thirdPartyBalanceSalesCount = 0
        customerLoyaltySales = 0
        customerLoyaltySalesCount = 0

        
        incomes = [] # ********* FOR INCOMES DATA DECLARATION ********

        for crSessionBill in crSessionBills:
            bill = crSessionBill.bill

            # ******** BY PAYMENT METHODS **********

            billPayments = models.BillPayments.objects.filter(bill_id = bill.id)

            for billPayment in billPayments:

                income = billPayment.payment_bill
                payments = models.Payments.objects.filter(bill_id = income.id)

                for payment in payments:

                    if payment.method_id == 1:
                        cashSales += payment.ammount 
                        cashSalesCount += 1

                    if payment.method_id == 2:
                        checkSales += payment.ammount 
                        checkSalesCount += 1

                    if payment.method_id == 2:
                        bankTransferSales += payment.ammount 
                        bankTransferSalesCount += 1

                incomes.append(income) # ********* FOR INCOMES DATA DECLARATION ********

            # ********* END *********

            # ******** BY TOTAL *********

            totalInvoices += bill.total
            totalInvoicesCount += 1

            # ******** END ********


        salesData = [
            {
                'id': 'base_cash', 
                'name': 'Efectivo Base', 
                'count': baseCashCount, 
                'value': UtilsCtrl.moneyFormatter(baseCash, countDecimals)
            },
            {
                'id': 'total_invoices', 
                'name': 'Total Facturas', 
                'count': totalInvoicesCount, 
                'value': UtilsCtrl.moneyFormatter(totalInvoices, countDecimals)
            },
            {
                'id': 'cash_sales', 
                'name': 'Ventas en efectivo', 
                'count': cashSalesCount, 
                'value': UtilsCtrl.moneyFormatter(cashSales, countDecimals)
            },
            {
                'id': 'check_sales', 
                'name': 'Ventas en cheque', 
                'count': checkSalesCount, 
                'value': UtilsCtrl.moneyFormatter(checkSales, countDecimals)
            },
            {
                'id': 'deposit_sales', 
                'name': 'Ventas en deposito', 
                'count': depositSalesCount, 
                'value': UtilsCtrl.moneyFormatter(depositSales, countDecimals)
            },
            {
                'id': 'debit_card_sales', 
                'name': 'Ventas con tarjeta debito', 
                'count': debitCardSalesCount, 
                'value': UtilsCtrl.moneyFormatter(debitCardSales, countDecimals)
            },
            {
                'id': 'credit_card_sales', 
                'name': 'Ventas con tarjeta credito', 
                'count': creditCardSalesCount, 
                'value': UtilsCtrl.moneyFormatter(creditCardSales, countDecimals)
            },
            {
                'id': 'bank_transfer_sales', 
                'name': 'Ventas en transferencia bancaria', 
                'count': bankTransferSalesCount, 
                'value': UtilsCtrl.moneyFormatter(bankTransferSales, countDecimals)
            },
            {
                'id': 'third_party_balance_sales', 
                'name': 'Ventas en saldo tercero', 
                'count': thirdPartyBalanceSalesCount, 
                'value': UtilsCtrl.moneyFormatter(thirdPartyBalanceSales, countDecimals)
            },
            {
                'id': 'customer_loyalty_sales', 
                'name': 'Ventas en fidelizacion de clientes', 
                'count': customerLoyaltySalesCount, 
                'value': UtilsCtrl.moneyFormatter(customerLoyaltySales, countDecimals)
            },
            {
                'id': 'exchange_rate', 
                'name': 'Valor cambio', 
                'count': 0, 
                'value': 0.00
            },
            {
                'id': 'cash_inflow', 
                'name': 'Ingreso de Efectivo', 
                'count': 0, 
                'value': 0.00
            },
            {
                'id': 'cash_outflow', 
                'name': 'Retiro de Efectivo', 
                'count': 0, 
                'value': 0.00
            },
            {
                'id': 'cash_return', 
                'name': 'Devolucion de efectivo', 
                'count': 0, 
                'value': 0.00
            },
            {
                'id': 'processed_cash', 
                'name': 'Efectivo procesado', 
                'count': 0, 
                'value': 0.00
            },
            {
                'id': 'actual_cash', 
                'name': 'efectivo real', 
                'count': 0, 
                'value': 0.00
            },
            {
                'id': 'difference', 
                'name': 'Diferencia', 
                'count': 0, 
                'value': 0.00
            },
            {
                'id': 'next_opening_base_cash', 
                'name': 'Efectivo base proxima apertura', 
                'count': 0, 
                'value': 0.00
            },
            {
                'id': 'transferred_cash_to_cash_register', 
                'name': 'Efectivo transferido a caja', 
                'count': 0, 
                'value': 0.00
            }
        ]

        # ********* END **********

        # ********* INCOMES DATA **********

        incomesData = []

        for income in incomes:
            incomeData = UtilsCtrl.getBillTypeCode(income)
            payments = models.Payments.objects.filter(bill_id = income.id)
            desc = ''

            for payment in payments:
                for paymentMethod in PAYMENT_METHODS:
                    if paymentMethod['id'] == payment.method_id:
                        desc += f"{paymentMethod['name']}"

            incomesData.append({
                'id': income.id,
                'code': incomeData['billCode'],
                'date': UtilsCtrl.siimpleDateFormatter(income.date_bill, 'dateTime'),
                'desc': desc,
                'total': UtilsCtrl.moneyFormatter(income.total, countDecimals)
            })

        # ********* END ***********

        # ********* INCOMES DATA **********

        incomeCRMovements = models.CashRegisterMovement.objects.filter(destination_cash_register_session_id = crSession.id)
        outcomeCRMovements = models.CashRegisterMovement.objects.filter(source_cash_register_session_id = crSession.id)

        crMovementsData = {
            'incomes': [],
            'outcomes': []
        }

        for crMovement in incomeCRMovements:

            crMovementsData['incomes'].append({
                'id': crMovement.id,
                'source': crMovement.source_cash_register_session.cash_register.name if crMovement.source_cash_register_session else '',
                'date': UtilsCtrl.siimpleDateFormatter(income.date_bill, 'dateTime'),
                'details': crMovement.details,
                'amount': UtilsCtrl.moneyFormatter(crMovement.amount, countDecimals)
            })

        for crMovement in outcomeCRMovements:

            crMovementsData['outcomes'].append({
                'id': crMovement.id,
                'destination': crMovement.destination_cash_register_session.cash_register.name if crMovement.destination_cash_register_session else '',
                'date': UtilsCtrl.siimpleDateFormatter(income.date_bill, 'dateTime'),
                'details': crMovement.details,
                'amount': UtilsCtrl.moneyFormatter(crMovement.amount, countDecimals)
            })

        # ********* END ***********

        crReconciliationData = {
            'general_data': generalData,
            'sales_data': salesData,
            'incomes_data': incomesData,
            'cr_movements': crMovementsData,
        }

        return JsonResponse({'status':'succes', 'data': crReconciliationData})

def newCashRegisterReconciliation(request):

    if request.method == 'POST':

        postData = request.POST
        crId = postData['cr_status_log_id'] if 'cr_status_log_id' in postData else None
        enterpriseId = request.session['enterpriseId']
        
        cashRegisterStatusLog = models.CashRegisterStatusLog.objects.get(id = crId)
        cashRegisterSession = cashRegisterStatusLog.cash_register_session

        cashRegisterBills = models.CashRegisterBills.objects.filter(cash_register_session_id = cashRegisterSession.id)

        # ********** CREA REGISTRO DE ARQUEO ********* 

        productsCount = 0
        unitsCount = 0
        lastBill = 0

        for sessionBill in cashRegisterBills:
            bill = sessionBill.bill
            servicesBill = models.ServiceBills.objects.filter(bill_id = bill.id)

            for serviceBill in servicesBill:
                if serviceBill.service.is_service == 0:
                    productsCount += 1
                    unitsCount += serviceBill.count

            lastBill = bill.id

        crReconciliation = models.CashRegisterReconciliation.objects.create(
            cash_register_session_id = cashRegisterSession.id,
            sales_count= len(cashRegisterBills),
            line_details_count = 0,
            init_bill_id = cashRegisterBills[0].bill.id,
            last_bill_id = lastBill,
            products_count = productsCount,
            units_count = unitsCount,
            enterprise_id = enterpriseId
        )

        # ********** FIN **********

        return JsonResponse({'status': 'success', 'message': 'Registro de arqueo creado con exito', 'redirect_to': f'/pos/cash_register_reconciliation?cr_reconciliation_id={crReconciliation.id}'})

def cashRegisterMovement(request):

    if request.method == 'GET':

        return render(request, 'pos/cash_register_movement.html')

def newCashRegisterMovement(request):

    if request.method == 'GET':

        return render(request, 'pos/new_cash_register_movement.html')

    if request.method == 'POST':

        postData = request.POST
        enterpriseId = request.session['enterpriseId']

        # ******** POST DATA VALIDATIONS ********

        # ******** END ********

        # ******** CR MOVEMENT INIT DATA ********

        crSourceSession = None
        crDestinationSession = None

        if 'cr_movement[source]' in postData:
            crSourceSession = models.CashRegisterSessions.objects.filter(cash_register_id = postData['cr_movement[source]']).order_by('-id').first()

        if 'cr_movement[destination]' in postData:
            crDestinationSession = models.CashRegisterSessions.objects.filter(cash_register_id = postData['cr_movement[destination]']).order_by('-id').first()

        # ******** END ********

        # ******** CR MOVEMENT CREATE ********

        details = ''

        if crSourceSession and crDestinationSession :
            details = 'Movimiento de Efectivo'
        else:
            if crSourceSession:
                details = 'Retiro de Efectivo'
            if crDestinationSession:
                details = 'Ingreso de Efectivo'

        models.CashRegisterMovement.objects.create(
            source_cash_register_session_id = crSourceSession.id if crSourceSession else None,
            destination_cash_register_session_id = crDestinationSession.id if crDestinationSession else None,
            amount = postData['cr_movement[amount]'],
            details = details,
            enterprise_id = enterpriseId
        )

        # ******** END ********

        return JsonResponse({'status': 'success', 'message': 'Movimiento agregado con exito', 'redirect_to': '/pos/cash_register_movement'})

def getCashRegisterMovement(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)
        crId = request.GET['cr_id'] if 'cr_id' in request.GET else None
        crMovements = models.CashRegisterMovement.objects.filter(enterprise_id = enterpriseId)

        if crId :
            crMovements = models.CashRegisterMovement.objects.filter(
                Q(enterprise_id = enterpriseId) & 
                (Q(source_cash_register_session__cash_register_id = crId ) |
                Q(destination_cash_register_session__cash_register_id = crId ))
            )

        crMovementsData = []

        for crMovement in crMovements:

            sourceCashRegister = crMovement.source_cash_register_session.cash_register if crMovement.source_cash_register_session else None
            destinationCashRegister = crMovement.destination_cash_register_session.cash_register if crMovement.destination_cash_register_session else None

            data = {
                'id': crMovement.id,
                'cr_source_id': sourceCashRegister.id if sourceCashRegister else '',
                'cr_source_name': sourceCashRegister.name if sourceCashRegister else '',
                'cr_destination_id': destinationCashRegister.id if destinationCashRegister else '',
                'cr_destination_name': destinationCashRegister.name if destinationCashRegister else '',
                'date': UtilsCtrl.siimpleDateFormatter(crMovement.created_at, 'dateTime'),
                'amount': UtilsCtrl.moneyFormatter(crMovement.amount, countDecimals),
                'details': crMovement.details
            }

            crMovementsData.append(data)

        return JsonResponse({'status': 'success', 'data': crMovementsData})
