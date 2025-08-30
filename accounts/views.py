#from sqlite3 import enable_shared_cache
from django.shortcuts import render,redirect
from data import models, serializers
from django.http import HttpResponse, JsonResponse
import json
from datetime import datetime
from django.db.models import Sum
import django_excel as excel
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl
from sipymes.settings import BILL_STATES

def getPermissions(request,permissionsList,moduleCode = 'accountsModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def indexAccounts(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        pucClasses = models.PucClasses.objects.filter(enterprise_id = enterpriseId)

        return render(request, 'accounts/index.html',{'accounts_ctrl': 'active', 'pucClasses': pucClasses})

def getGroups(request, pucClassId):

    if request.method == 'GET':

        showAll = request.GET['show-all'] if 'show-all' in request.GET else '1'
        pucGroups = models.Groups.objects.filter(puc_class_id = pucClassId)
        pucGroupsSerializer = serializers.GroupsSerializer(pucGroups, many = True)
        pucGroupsData = []

        if showAll == '0':

            for pucGroup in pucGroups:
                movements = models.AccountMovements.objects.filter(puc_group_id = pucGroup.id)
                if len(movements) > 0:
                    pucGroupsData.append(serializers.GroupsSerializer(pucGroup).data)

        else:
            pucGroupsData =  pucGroupsSerializer.data

        return JsonResponse({'puc_groups': pucGroupsData})

def getAccounts(request, pucGroupId):

    if request.method == 'GET':

        showAll = request.GET['show-all'] if 'show-all' in request.GET else '1'
        pucAccounts = models.Accounts.objects.filter(group_id = pucGroupId)
        pucAccountsSerializer = serializers.AccountsSerializer(pucAccounts, many = True)
        pucAccountsData = []

        if showAll == '0':

            for pucAccount in pucAccounts:
                movements = models.AccountMovements.objects.filter(puc_account_id = pucAccount.id)
                if len(movements) > 0:
                    pucAccountsData.append(serializers.AccountsSerializer(pucAccount).data)

        else:
            pucAccountsData =  pucAccountsSerializer.data

        return JsonResponse({'puc_accounts': pucAccountsData})

def getSubAccounts(request, pucAccountId):

    if request.method == 'GET':

        showAll = request.GET['show-all'] if 'show-all' in request.GET else '1'
        pucSubAccounts = models.SubAccounts.objects.filter(account_id = pucAccountId)
        pucSubAccountsSerializer = serializers.SubAccountsSerializer(pucSubAccounts, many = True)
        pucSubAccountsData = []

        if showAll == '0':

            for pucSubAccount in pucSubAccounts:
                movements = models.AccountMovements.objects.filter(puc_sub_account_id = pucSubAccount.id)
                if len(movements) > 0:
                    pucSubAccountsData.append(serializers.SubAccountsSerializer(pucSubAccount).data)

        else:
            pucSubAccountsData =  pucSubAccountsSerializer.data
        return JsonResponse({'puc_sub_accounts': pucSubAccountsData})

def getThirdAccounts(request, pucSubAccountId):

    if request.method == 'GET':

        showAll = request.GET['show-all'] if 'show-all' in request.GET else '1'
        pucThirdAccounts = models.ThirdAccounts.objects.filter(sub_account_id = pucSubAccountId)
        pucThirdAccountsSerializer = serializers.ThirdAccountsSerializer(pucThirdAccounts, many = True)
        pucThirdAccountsData = []

        if showAll == '0':

            for pucThirdAccount in pucThirdAccounts:
                movements = models.AccountMovements.objects.filter(puc_third_account_id = pucThirdAccount.id)
                if len(movements) > 0:
                    pucThirdAccountsData.append(serializers.ThirdAccountsSerializer(pucThirdAccount).data)

        else:
            pucThirdAccountsData =  pucThirdAccountsSerializer.data

        return JsonResponse({'puc_third_accounts': pucThirdAccountsData})

def accountStats(request, accountId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_show'}):
            return redirect('accountsModule')

        enterpriseId = request.session['enterpriseId']
        accountType = request.GET['type']
        movements = models.AccountMovements()
        accountData = []

        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)

        if accountType == 'class':
            movements = models.AccountMovements.objects.filter(puc_class_id = accountId).exclude(state = 'canceled').order_by('-id')
            accountData = models.PucClasses.objects.get(id = accountId)

        if accountType == 'group':
            movements = models.AccountMovements.objects.filter(puc_group_id = accountId).exclude(state = 'canceled').order_by('-id')
            accountData = models.Groups.objects.get(id = accountId)

        if accountType == 'account':
            movements = models.AccountMovements.objects.filter(puc_account_id = accountId).exclude(state = 'canceled').order_by('-id')
            accountData = models.Accounts.objects.get(id = accountId)

        if accountType == 'subaccount':
            movements = models.AccountMovements.objects.filter(puc_sub_account_id = accountId).exclude(state = 'canceled').order_by('-id')
            accountData = models.SubAccounts.objects.get(id = accountId)

        if accountType == 'thirdaccount':
            movements = models.AccountMovements.objects.filter(puc_third_account_id = accountId).exclude(state = 'canceled').order_by('-id')
            accountData = models.ThirdAccounts.objects.get(id = accountId)

        # >>>>>>>> FILTERS


        addedFilters = ''
        filters = {
            'start_date': '',
            'end_date': '',
            'third_id': '',
            'per_page': 10,
        }

        if 'start_date' in request.GET:
            start_date = request.GET['start_date'] 
            movements = movements.filter(created_at__gte = start_date)
            addedFilters += '&start_date='+start_date
            filters['start_date'] = start_date

        if 'end_date' in request.GET:
            end_date = request.GET['end_date'] 
            movements = movements.filter(created_at__lte = end_date)
            addedFilters += '&end_date='+end_date
            filters['end_date'] = end_date

        if 'third_id' in request.GET:
            thirdId = request.GET['third_id'] 
            movements = movements.filter(bill__third_party_id = thirdId)
            addedFilters += '&third_id='+thirdId
            filters['third_id'] = int(thirdId)

        # END FILTERS <<<<<<<<<

        totalDebit = movements.aggregate(total = Sum('value_debit'))
        totalCredit = movements.aggregate(total = Sum('value_credit'))        
        totalBalance = 0

        if totalDebit['total'] != None:
            totalBalance = (totalDebit['total'] - totalCredit['total'])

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

        countRows = movements.count()
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        movements = movements[minRank:maxRank]

        # END PAGINATION <<<<<<<<<<
        movementsData = []

        for movement in movements:

            third = ''
            billData = {
                'billCode': '',
                'billType': '',
            }
            thirdId = '' 

            if movement.bill != None:
                billData = UtilsCtrl.getBillTypeCode(movement.bill)
                third = UtilsCtrl.getThirdName(movement.bill.third_party)
                thirdId = movement.bill.third_party.number_doc if movement.bill.third_party != None else 'N/A'
            
            account = ''

            if movement.puc_third_account != None:
                account = movement.puc_third_account.full_code +' | ' + movement.puc_third_account.name
            else:
                if movement.puc_sub_account != None:
                    account = movement.puc_sub_account.full_code
                else:
                    if movement.puc_account != None:
                        account = movement.puc_account.full_code

            data = {
                'date': UtilsCtrl.siimpleDateFormatter(movement.created_at, 'date'),
                'account': account,
                'third_id': thirdId,
                'third': third,
                'bill_code': billData['billCode'],
                'debit': UtilsCtrl.moneyFormatter(movement.value_debit, countDecimals),
                'credit': UtilsCtrl.moneyFormatter(movement.value_credit, countDecimals),
            }

            movementsData.append(data)

        thirds = models.ThirdParties.objects.filter(enterprise_id = enterpriseId)

        totalBalance = UtilsCtrl.moneyFormatter(totalBalance, countDecimals)

        return render(request, 'accounts/account.html',{'accounts_ctrl': 'active', 'accountType':accountType,'accountMovements': movementsData, 'totalDebit': totalDebit,'totalCredit': totalCredit,'data': accountData,'currentPage': page, 'rangePages': range(totalPages + 1),'totalPages': totalPages, 'addedFilters': addedFilters,'thirds':thirds, 'filters':filters,'totalBalance':totalBalance})

def accountExportCSV(request, accountId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_show'}):
            return redirect('accountsModule')

        accountType = request.GET['type']
        movements = models.AccountMovements()
        accountData = models.PucClasses()

        if accountType == 'class':
            movements = models.AccountMovements.objects.filter(puc_class_id = accountId).order_by('-id')
            accountData = models.PucClasses.objects.get(id = accountId)

        if accountType == 'group':
            movements = models.AccountMovements.objects.filter(puc_group_id = accountId).order_by('-id')
            accountData = models.Groups.objects.get(id = accountId)

        if accountType == 'account':
            movements = models.AccountMovements.objects.filter(puc_account_id = accountId).order_by('-id')
            accountData = models.Accounts.objects.get(id = accountId)

        if accountType == 'subaccount':
            movements = models.AccountMovements.objects.filter(puc_sub_account_id = accountId).order_by('-id')
            accountData = models.SubAccounts.objects.get(id = accountId)

        if accountType == 'thirdaccount':
            movements = models.AccountMovements.objects.filter(puc_third_account_id = accountId).order_by('-id')
            accountData = models.ThirdAccounts.objects.get(id = accountId)
        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'start_date': '',
            'end_date': '',
            'third_id': '',
            'per_page': 10,
        }

        if 'start_date' in request.GET:
            start_date = request.GET['start_date'] 
            movements = movements.filter(created_at__gte = start_date)
            addedFilters += '&start_date='+start_date
            filters['start_date'] = start_date

        if 'end_date' in request.GET:
            end_date = request.GET['end_date'] 
            movements = movements.filter(created_at__lte = end_date)
            addedFilters += '&end_date='+end_date
            filters['end_date'] = end_date

        if 'third_id' in request.GET:
            thirdId = request.GET['third_id'] 
            movements = movements.filter(bill__third_party_id = thirdId)
            addedFilters += '&third_id='+thirdId
            filters['third_id'] = int(thirdId)

        # END FILTERS <<<<<<<<<

        totalDebit = movements.aggregate(total = Sum('value_debit'))
        totalCredit = movements.aggregate(total = Sum('value_credit')) 
        totalBalance = 0

        if totalDebit['total'] != None:
            totalBalance = (totalDebit['total'] - totalCredit['total'])

        movementsData = []
        movementsData.append(['Fecha Movimiento','Tercero','Número Documento', 'Tipo Documento','Código Grupo','Código Cuenta', 'Código Sub Cuenta', 'Valor Débito', 'Valor Crédito'])

        for movement in movements:
            third = ''
            if movement.bill != None:
                billData = UtilsCtrl.getBillTypeCode(movement.bill)
                third = movement.bill.third_party.trade_name if movement.bill.third_party != None else ''
            else:
                billData = {
                    'billCode': '',
                    'billType': '',
                }
            movementsData.append([
                "{0:%Y-%m-%d %H:%M}".format(movement.created_at),
                third,
                billData['billCode'],
                billData['billType'],
                movement.puc_group.full_code,
                movement.puc_account.full_code,
                movement.puc_sub_account.full_code if movement.puc_sub_account != None else '0',
                movement.value_debit,
                movement.value_credit
            ])

        movementsData.append(['','','','','','Saldo',totalBalance])

        today = UtilsCtrl.getTimeData()
        strToday = today.strftime("%Y%m%d")

        sheet = excel.pe.Sheet(movementsData)
        if accountType == 'class':
            fileName = str(accountData.code)+accountData.name+"-"+strToday+".csv"
        else :
            fileName = str(accountData.full_code)+accountData.name+"-"+strToday+".csv"

        return excel.make_response(sheet, "csv", file_name=fileName)

def getSubaccountsJson(request,accountId):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        account = models.Accounts.objects.filter(full_code = accountId, enterprise_id = enterpriseId).first()
        subAccounts = models.SubAccounts.objects.filter(enterprise_id = enterpriseId,account_id = account.id)
        data = []

        for subAccount in subAccounts:
            thirdAccounts = models.ThirdAccounts.objects.filter(sub_account_id = subAccount.id)

            for thirdAccount in thirdAccounts:
                thirdAccountSerializer = serializers.ThirdAccountsSerializer(thirdAccount)
                data.append(thirdAccountSerializer.data)

        return JsonResponse({'data': data})

def newAccount(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        classesList = models.PucClasses.objects.filter(enterprise_id = enterpriseId)

        return render(request, 'accounts/new_account.html',{'accounts_ctrl': 'active', 'classesList': classesList})
    
    if request.method == 'POST':
        enterpriseId = request.session['enterpriseId']
        postData = request.POST
        now = UtilsCtrl.getTimeData()

        if 'subaccount[account_id]' in postData:
            subaccount = models.SubAccounts.objects.get(id = postData['subaccount[account_id]'])

            thirdAccount = models.ThirdAccounts.objects.filter(full_code = subaccount.full_code + postData['third_account[code]'], enterprise_id = enterpriseId).first()

            if thirdAccount == None: 
            
                thirdAccount = models.ThirdAccounts.objects.create(
                    name = postData['third_account[name]'],
                    code = postData['third_account[code]'],
                    sub_account_id = subaccount.id,
                    full_code = subaccount.full_code + postData['third_account[code]'],
                    enterprise_id = enterpriseId,
                    initial_balance = 0,
                )
            
                return JsonResponse({'status': 'success', 'message': 'Cuenta creada con exito', 'redirect_to': '/accounts'})

            else:
                return JsonResponse({'status': 'error', 'message': 'El código de cuenta ya existe'})

        return JsonResponse({'status': 'error', 'message': 'Debe seleccionar una cuenta'})

def getSubAccountData(request, subaccountId):

    if request.method == 'GET':

        subaccount = models.SubAccounts.objects.get(id = subaccountId)

        if subaccount != None:
            data = {
                'code': subaccount.code,
                'name': subaccount.name
            }
            return JsonResponse({'status': 'success', 'subaccount': data})
        else:
            return JsonResponse({'status': 'error', 'message': 'No se encuentra la cuenta'})

def editSubAccount(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        subaccountsList = models.SubAccounts.objects.filter(enterprise_id = enterpriseId)

        return render(request, 'accounts/new_account.html',{'accounts_ctrl': 'active', 'edit': True, 'subaccountsList': subaccountsList})

    if request.method == 'POST':
        enterpriseId = request.session['enterpriseId']
        postData = request.POST
        now = UtilsCtrl.getTimeData()

        if 'subaccount[account_id]' in postData:
            subaccount = models.SubAccounts.objects.get(id = postData['subaccount[account_id]'])
            thirdAccount = models.ThirdAccounts.objects.get(id = postData['third_account[account_id]'])
            validateCode = models.ThirdAccounts.objects.filter(full_code = subaccount.full_code + postData['third_account[code]'], enterprise_id = enterpriseId).first()

            if thirdAccount.code == postData['third_account[code]'] or validateCode == None: 
            
                thirdAccount.name = postData['third_account[name]']
                thirdAccount.code = postData['third_account[code]']
                thirdAccount.full_code = subaccount.full_code + postData['third_account[code]']
                thirdAccount.updated_at = now           
                thirdAccount.save()
            
                return JsonResponse({'status': 'success', 'message': 'Cuenta actualizada con exito', 'redirect_to': '/accounts'})

            else:
                return JsonResponse({'status': 'error', 'message': 'El código de cuenta ya existe'})

        return JsonResponse({'status': 'error', 'message': 'Debe seleccionar una cuenta'})

def deleteSubAccount(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        subaccountsList = models.SubAccounts.objects.filter(enterprise_id = enterpriseId)

        return render(request, 'accounts/new_account.html',{'accounts_ctrl': 'active', 'delete': True, 'subaccountsList': subaccountsList})

    if request.method == 'POST':
        enterpriseId = request.session['enterpriseId']
        postData = request.POST

        if 'third_account[account_id]' in postData:
            thirdAccount = models.ThirdAccounts.objects.get(id = postData['third_account[account_id]'])
            thirdAccountMovements = models.AccountMovements.objects.filter(puc_third_account_id = thirdAccount.id)

            if len(thirdAccountMovements) == 0:
                thirdAccount.delete()

                return JsonResponse({'status': 'success', 'message': 'Cuenta eliminada con exito', 'redirect_to': '/accounts'})
            else:
                return JsonResponse({'status': 'error', 'message': 'No se puede eliminar la cuenta tiene movimientos registrados.'})

        return JsonResponse({'status': 'error', 'message': 'Debe seleccionar una cuenta'})

def accountingRecords(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        accountingRecords = models.Bills.objects.filter(enterprise_id = enterpriseId, type = 'AccountRecord').order_by('-id')
        consecutive = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 13).first()
        accountingRecordsList = []

        for record in accountingRecords:
            data = {
                'id': record.id,
                'code': record.code,
                'prefix': consecutive.prefix,
                'date':"{0:%Y-%m-%d}".format(record.date_bill),
                'status': BILL_STATES[record.status] if record.status != None else ''
            }

            accountingRecordsList.append(data)

        return render(request, 'accounts/records_index.html',{'accounts_ctrl': 'active', 'accountingRecords': accountingRecordsList})

def accountigRecordsNew(request):

    if request.method == 'GET':

        return render(request, 'accounts/records_new.html',{'accounts_ctrl': 'active'})

    if request.method == 'POST':
        enterpriseId = request.session['enterpriseId']
        postData = request.POST
        now = UtilsCtrl.getTimeData()

        # ********* Data Validations *********

        message = '<span>&emsp;Los siguientes campos son requeridos para ingresar nota contable</span><ul>'
        errorCount = 0

        if 'record_1[account]' not in postData:
            message += '<li>Debes ingresar una cuenta</li>'
            errorCount += 1

        item = 1
        totalDebe = 0
        totalHaber = 0

        while 'record_' + str(item) + '[account]' in postData:
            account = postData['record_' + str(item) + '[account]']
            auxAccount = postData['record_' + str(item) + '[aux_account]'] if 'record_' + str(item) + '[aux_account]' in postData else ''
            debe = postData['record_' + str(item) + '[debe]'] if 'record_' + str(item) + '[debe]' in postData else ''
            haber = postData['record_' + str(item) + '[haber]'] if 'record_' + str(item) + '[haber]' in postData else ''

            if account == '':
                message += '<li>Debes seleccionar una cuenta (item ' + str(item) + ')</li>'
                errorCount += 1
            else:
                auxAccountsList = models.ThirdAccounts.objects.filter(sub_account_id = account)
                if len(auxAccountsList) > 0:
                    if auxAccount == '':
                        message += '<li>Debes seleccionar una cuenta auxiliar (item ' + str(item) + ')</li>'
                        errorCount += 1

            if debe == '' and haber == '':
                message += '<li>Debes ingresar un valor en debe o en haber. (item ' + str(item) + ')</li>'
                errorCount += 1

            else:
                if debe != '' and haber != '':
                    message += '<li>No puedes ingresar un valor en debe y uno en haber para la misma cuenta. (item ' + str(item) + ')</li>'
                    errorCount += 1

                else:
                    if debe != '' and (UtilsCtrl.isFloat(debe) == False or float(debe) < 0):
                        message += '<li>Debes ingresar un valor en debe válido. (item ' + str(item) + ')</li>'
                        errorCount += 1

                    if haber != '' and (UtilsCtrl.isFloat(haber) == False or float(haber) < 0):
                        message += '<li>Debes ingresar un valor en haber válido. (item ' + str(item) + ')</li>'
                        errorCount += 1

                    if debe != '' and (UtilsCtrl.isFloat(debe) == True and float(debe) > 0):
                        totalDebe += float(debe)

                    if haber != '' and (UtilsCtrl.isFloat(haber) == True and float(haber) > 0):
                        totalHaber += float(haber)

            item += 1

        if totalDebe != totalHaber:
            message += '<li>Hay saldos sin registrar el saldo total de la nota no es correcto</li>'
            errorCount += 1

        if errorCount > 0:
            message += '</ul>';
            return JsonResponse({'status': 'error', 'message': message})

        # ********* Create Account Record ********

        consecutive = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 13).first()

        third = None

        accountRecord = models.Bills.objects.create(
            code = consecutive.current_number + 1,
            date_bill = now,
            enterprise_id = enterpriseId,
            type = 'AccountRecord',
            type_bill_id = 13,
            created_at = now,
            updated_at = now,
            status = 'active',
        )

        if accountRecord != None:

            item = 1

            while 'record_' + str(item) + '[account]' in postData:
                debe = postData['record_' + str(item) + '[debe]'] if 'record_' + str(item) + '[debe]' in postData else ''
                haber = postData['record_' + str(item) + '[haber]'] if 'record_' + str(item) + '[haber]' in postData else ''

                subAccount = models.SubAccounts.objects.get(id = postData['record_' + str(item) + '[account]'])
                account = models.Accounts.objects.get(id = subAccount.account_id)
                group = models.Groups.objects.get(id = account.group_id)
                pucClass = models.PucClasses.objects.get(id = group.puc_class_id)
                auxAccount = None

                if 'record_' + str(item) + '[aux_account]' in postData and postData['record_' + str(item) + '[aux_account]'] != '':
                    auxAccount = models.ThirdAccounts.objects.get(id = postData['record_' + str(item) + '[aux_account]'])

                models.AccountMovements.objects.create(
                    puc_class_id = pucClass.id,
                    puc_group_id = group.id,
                    puc_account_id = account.id,
                    puc_sub_account_id = subAccount.id,
                    puc_third_account_id = auxAccount.id if auxAccount != None else None,
                    value_debit = float(debe) if UtilsCtrl.isFloat(debe) else 0,
                    value_credit = float(haber) if UtilsCtrl.isFloat(haber) else 0,
                    enterprise_id = enterpriseId,
                    bill_id = accountRecord.id,
                    state = 'Registered',
                    third_id = postData['record_' + str(item) + '[third_id]'] 
                )

                item += 1

            consecutive.current_number += 1
            consecutive.save()

            return JsonResponse({'status': 'success', 'message': 'Se ha creado la nota contable correctamente.', 'redirect_to': '/accounts/records'})

        return JsonResponse({'status': 'error', 'message': 'Se ha producido un error al crear la nota contable por favor intente nuevamente.'})

def getAllSubaccounts(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        subAccountsList = models.SubAccounts.objects.filter(enterprise_id = enterpriseId)
        subAccountsData = []

        for subAccount in subAccountsList:
            data = serializers.SubAccountsSerializer(subAccount).data

            account = models.Accounts.objects.get(id = subAccount.account_id)
            accountData = serializers.AccountsSerializer(account).data
            thirdAccountsList = models.ThirdAccounts.objects.filter(sub_account_id = subAccount.id)
            thirdAccountsData = serializers.ThirdAccountsSerializer(thirdAccountsList, many=True).data
            data.update({
                'account_data': accountData,
                'third_accounts_data': thirdAccountsData,
            })

            subAccountsData.append(data)

        return JsonResponse({'status':'success','subaccountsList': subAccountsData})

def accountingRecordsDelete(request, accountRecordId):

    if request.method == 'GET':
        now = UtilsCtrl.getTimeData()
        accountRecord = models.Bills.objects.get(id = accountRecordId)
        accountMovements = models.AccountMovements.objects.filter(bill_id = accountRecordId)

        for movement in accountMovements:
            movement.state = 'canceled'
            movement.save()

        accountRecord.status = 'canceled'
        accountRecord.updated_at = now
        accountRecord.save()

        return JsonResponse({'status': 'success', 'message': 'Nota contable anulada con exito.', 'redirect_to': '/accounts/records'})

def accountigRecordsEdit(request, accountRecordId):

    if request.method == 'GET':
        accountsData = []
        accountsMovements = models.AccountMovements.objects.filter(bill_id = accountRecordId)
        accountRecord = models.Bills.objects.get(id = accountRecordId)
        third = ''

        for accountMovement in accountsMovements:
            data = {
                'account': accountMovement.puc_sub_account.id,
                'aux_account': accountMovement.puc_third_account.id if accountMovement.puc_third_account != None else None,
                'third': accountMovement.third.id if accountMovement.third != None else None,
                'debe': accountMovement.value_debit,
                'haber': accountMovement.value_credit,
            }

            accountsData.append(data)

        return render(request, 'accounts/records_new.html',{'accounts_ctrl': 'active', 'edit': 'true', 'accountRecord': accountRecordId, 'accountsData':json.dumps(accountsData)})

    if request.method == 'POST':
        enterpriseId = request.session['enterpriseId']
        postData = request.POST
        now = UtilsCtrl.getTimeData()

        # ********* Data Validations *********

        message = '<span>&emsp;Los siguientes campos son requeridos para actualizar la nota contable</span><ul>'
        errorCount = 0

        if 'record_1[account]' not in postData:
            message += '<li>Debes ingresar una cuenta</li>'
            errorCount += 1

        item = 1
        totalDebe = 0
        totalHaber = 0

        while 'record_' + str(item) + '[account]' in postData:
            account = postData['record_' + str(item) + '[account]']
            auxAccount = postData['record_' + str(item) + '[aux_account]'] if 'record_' + str(item) + '[aux_account]' in postData else ''
            debe = postData['record_' + str(item) + '[debe]'] if 'record_' + str(item) + '[debe]' in postData else ''
            haber = postData['record_' + str(item) + '[haber]'] if 'record_' + str(item) + '[haber]' in postData else ''

            if account == '':
                message += '<li>Debes seleccionar una cuenta (item ' + str(item) + ')</li>'
                errorCount += 1
            else:
                auxAccountsList = models.ThirdAccounts.objects.filter(sub_account_id = account)
                if len(auxAccountsList) > 0:
                    if auxAccount == '':
                        message += '<li>Debes seleccionar una cuenta auxiliar (item ' + str(item) + ')</li>'
                        errorCount += 1

            if debe == '' and haber == '':
                message += '<li>Debes ingresar un valor en debe o en haber. (item ' + str(item) + ')</li>'
                errorCount += 1

            else:
                if debe != '' and haber != '':
                    message += '<li>No puedes ingresar un valor en debe y uno en haber para la misma cuenta. (item ' + str(item) + ')</li>'
                    errorCount += 1

                else:
                    if debe != '' and (UtilsCtrl.isFloat(debe) == False or float(debe) < 0):
                        message += '<li>Debes ingresar un valor en debe válido. (item ' + str(item) + ')</li>'
                        errorCount += 1

                    if haber != '' and (UtilsCtrl.isFloat(haber) == False or float(haber) < 0):
                        message += '<li>Debes ingresar un valor en haber válido. (item ' + str(item) + ')</li>'
                        errorCount += 1

                    if debe != '' and (UtilsCtrl.isFloat(debe) == True and float(debe) > 0):
                        totalDebe += float(debe)

                    if haber != '' and (UtilsCtrl.isFloat(haber) == True and float(haber) > 0):
                        totalHaber += float(haber)

            item += 1

        if totalDebe != totalHaber:
            message += '<li>Hay saldos sin registrar el saldo total de la nota no es correcto</li>'
            errorCount += 1

        if errorCount > 0:
            message += '</ul>';
            return JsonResponse({'status': 'error', 'message': message})

        # ********* Update Account Record ********
        accountRecord = models.Bills.objects.get(id = accountRecordId)
        accountMovements = models.AccountMovements.objects.filter(bill_id = accountRecord.id)
        accountMovements.delete()

        if accountRecord != None:

            accountRecord.updated_at = now
            accountRecord.save()

            item = 1

            while 'record_' + str(item) + '[account]' in postData:
                debe = postData['record_' + str(item) + '[debe]'] if 'record_' + str(item) + '[debe]' in postData else ''
                haber = postData['record_' + str(item) + '[haber]'] if 'record_' + str(item) + '[haber]' in postData else ''
                subAccount = models.SubAccounts.objects.get(id = postData['record_' + str(item) + '[account]'])
                account = models.Accounts.objects.get(id = subAccount.account_id)
                group = models.Groups.objects.get(id = account.group_id)
                pucClass = models.PucClasses.objects.get(id = group.puc_class_id)
                auxAccount = None

                if 'record_' + str(item) + '[aux_account]' in postData and postData['record_' + str(item) + '[aux_account]'] != '':
                    auxAccount = models.ThirdAccounts.objects.get(id = postData['record_' + str(item) + '[aux_account]'])

                models.AccountMovements.objects.create(
                    puc_class_id = pucClass.id,
                    puc_group_id = group.id,
                    puc_account_id = account.id,
                    puc_sub_account_id = subAccount.id,
                    puc_third_account_id = auxAccount.id if auxAccount != None else None,
                    value_debit = float(debe) if UtilsCtrl.isFloat(debe) else 0,
                    value_credit = float(haber) if UtilsCtrl.isFloat(haber) else 0,
                    enterprise_id = enterpriseId,
                    bill_id = accountRecord.id,
                    state = 'Registered',
                    third_id = postData['record_' + str(item) + '[third_id]']
                )

                item += 1

            return JsonResponse({'status': 'success', 'message': 'Se ha actualizado la nota contable correctamente.', 'redirect_to': '/accounts/records'})

        return JsonResponse({'status': 'error', 'message': 'Se ha producido un error al actualizar la nota contable por favor intente nuevamente.'})

def getAccountMovementsByBill(request,billId):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)
        accountMovements = models.AccountMovements.objects.filter(bill_id = billId)
        accountMovementsSerializer = serializers.AccountMovementsSerializer(accountMovements,many = True)
        totalDebit = models.AccountMovements.objects.filter(bill_id = billId).aggregate(total = Sum('value_debit'))
        totalCredit = models.AccountMovements.objects.filter(bill_id = billId).aggregate(total = Sum('value_credit'))
        totalDebit = UtilsCtrl.moneyFormatter(totalDebit['total'],countDecimals)
        totalCredit = UtilsCtrl.moneyFormatter(totalCredit['total'],countDecimals)

        accountMovementsData = []

        for movement in accountMovements:

            accountMovementsData.append({
                'third': UtilsCtrl.getThirdName(movement.bill.third_party),
                'account_full_code': movement.puc_third_account.full_code if movement.puc_third_account != None else movement.puc_sub_account.full_code if movement.puc_sub_account != None else movement.puc_group.full_code,
                'account_name': movement.puc_third_account.name if movement.puc_third_account != None else movement.puc_sub_account.name if movement.puc_sub_account != None else movement.puc_group.name,
                'value_debit':UtilsCtrl.moneyFormatter(movement.value_debit, countDecimals),
                'value_credit':UtilsCtrl.moneyFormatter(movement.value_credit, countDecimals),
            })

        return JsonResponse({'movements': accountMovementsData,'total_debit': totalDebit,'total_credit':totalCredit})

def accountingRecordsActivate(request, accountRecordId):

    if request.method == 'GET':
        now = UtilsCtrl.getTimeData()
        accountRecord = models.Bills.objects.get(id = accountRecordId)
        accountMovements = models.AccountMovements.objects.filter(bill_id = accountRecordId)

        for movement in accountMovements:
            movement.state = 'registered'
            movement.save()

        accountRecord.status = 'active'
        accountRecord.updated_at = now
        accountRecord.save()

        return JsonResponse({'status': 'success', 'message': 'Nota contable anulada con exito.', 'redirect_to': '/accounts/records'})

def getThirdAccountsJson(request,subaccountId):

    if request.method == 'GET':
        subAccount = models.SubAccounts.objects.get(id = subaccountId)
        thirdAccounts = models.ThirdAccounts.objects.filter(sub_account_id = subAccount.id)
        data = []

        for thirdAccount in thirdAccounts:
            thirdAccountSerializer = serializers.ThirdAccountsSerializer(thirdAccount)
            data.append(thirdAccountSerializer.data)

        return JsonResponse({'data': data})

def getAllPredAccounts(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        predAccounts = models.PredAccount.objects.filter(enterprise_id = enterpriseId)
        predAccountsData = []

        for predAccount in predAccounts:
            data = serializers.PredAccountSerializer(predAccount).data
            movementTypeData = serializers.MovementTypesSerializer(predAccount.movement_type).data
            data.update({
                'movement_type_data': movementTypeData,
                'sub_account_full_code': predAccount.sub_account.full_code,
                'aux_account_full_code': predAccount.aux_account.full_code if predAccount.aux_account else '',
            })

            predAccountsData.append(data)

        return JsonResponse({'status': 'success', 'data': predAccountsData})

def newPredAccount(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        movementTypes = models.MovementType.objects.all()
        movementTypesSerializer = serializers.MovementTypesSerializer(movementTypes, many = True)
        subAccountsList = models.SubAccounts.objects.filter(enterprise_id = enterpriseId)

        subAccountsListSerializer = serializers.SubAccountsSerializer(subAccountsList, many = True)

        return render(request, 'accounts/new_pred_account.html', {'subaccountsList': subAccountsListSerializer.data, 'movementTypesList': movementTypesSerializer.data})
        
    if request.method == 'POST':
        enterpriseId = request.session['enterpriseId']
        postData = request.POST

        predAccount = models.predAccount.objects.create(
            sub_account_id = postData['sub_account_id'],
            aux_account_id = postData['aux_account_id'],
            movement_type_id = postData['movement_type_id'],
            enterprise_id = enterpriseId,
        )

        predAccountSerializer = serializers.PredAccountSerializer(predAccount)

        return JsonResponse({'data': predAccountSerializer.data, 'status': 'success'})

def getPredAccount(request, predAccountId):

    if request.method == 'GET':
        predAccount = models.PredAccount.objects.get(id = predAccountId)
        data = serializers.PredAccountSerializer(predAccount).data

        movementTypeData = serializers.MovementTypesSerializer(predAccount.movement_type).data

        data.update({
            'movement_type': movementTypeData, 
        })

        return JsonResponse({'status': 'success', 'data': data})

def predAccounts(request):

    if request.method == 'GET':

        return render(request, 'accounts/pred_account_index.html')

def editPredAccount(request, predAccountId):

    if request.method == 'GET':

        return render(request, 'accounts/pred_account.html', {'pred_account_id': predAccountId, 'edit': True})

    if request.method == 'POST':

        postData = request.POST
        
        predAccount = models.PredAccount.objects.get(id = postData['pred_account[id]'])

        if predAccount.sub_account_id != int(postData['pred_account[sub_account_id]']):
            predAccount.sub_account_id = int(postData['pred_account[sub_account_id]'])
            predAccount.save()

        if 'pred_account[aux_account_id]' in postData:
            if predAccount.aux_account_id != int(postData['pred_account[aux_account_id]']):
                predAccount.aux_account_id = int(postData['pred_account[aux_account_id]'])
                predAccount.save()

        return JsonResponse({'status': 'success', 'message': 'Cuenta predeterminada actualizada con exito', 'redirect_to': '/accounts/pred_accounts'})

def resetPredAccount(request, predAccountId):

    if request.method == 'POST':

        postData = request.POST
        enterpriseId = request.session['enterpriseId']
        
        predAccount = models.PredAccount.objects.get(id = postData['pred_account[id]'])

        subAccount = models.SubAccounts.objects.filter(enterprise_id = enterpriseId, full_code = predAccount.movement_type.sub_account).first()
        auxAccount = models.ThirdAccounts.objects.filter(enterprise_id = enterpriseId, full_code = predAccount.movement_type.aux_account).first()

        predAccount.sub_account_id = subAccount.id if subAccount else None
        predAccount.aux_account_id = auxAccount if auxAccount else None
        predAccount.save()

        return JsonResponse({'status': 'success', 'message': 'Cuenta predeterminada restablecida con exito', 'redirect_to': '/accounts/pred_accounts'})

def newPredAccountGroup(request):

    if request.method == 'GET':

        return render(request ,'accounts/pred_account_group.html' )

    if request.method == 'POST':
        postData = request.POST
        enterpriseId = request.session['enterpriseId']

        # *********** CREATE ACCOUNTS PRODUCT GROUP ************
 
        accountProductGroup = models.AccountsProductGroup.objects.create(
            name = postData['pred_account_group[name]'],
        )

        # *********** CREATE PREDACCOUNTS ************

        i = 1

        while f'pred_account_{i}[movement_type]' in postData:

            predAccount = models.PredAccount.objects.create(
                sub_account_id = postData[f'pred_account_{i}[sub_account]'],
                aux_account_id = postData[f'pred_account_{i}[aux_account]'] if f'pred_account_{i}[aux_account]' in postData else None,
                movement_type_id = postData[f'pred_account_{i}[movement_type]'],
                enterprise_id = enterpriseId,
            )

            # *********** ADD PREDACCOUNTS TO GROUP ************

            accountProductGroup.pred_account.add(predAccount)

            i += 1

        return JsonResponse({'status': 'success', 'message': 'Grupo creado con exito', 'redirect_to': '/accounts/pred_accounts'})



def getMovementTypes(request):

    if request.method == 'GET':

        movementTypes = models.MovementType.objects.all()
        movementTypesSerializer = serializers.MovementTypesSerializer(movementTypes, many = True)

        return JsonResponse({'status': 'success', 'data': movementTypesSerializer.data})

def getPredAccountGroups(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']

        accountsProductGroup = models.AccountsProductGroup.objects.filter(pred_account__enterprise_id = enterpriseId).distinct()

        accountProductGroupSerializer = serializers.AccountProductGroupSerializer(accountsProductGroup, many = True)

        return JsonResponse({'status': 'success', 'data': accountProductGroupSerializer.data})

def getPredAccountGroup(request, groupId):

    if request.method == 'GET':
        accountProductGroup = models.AccountsProductGroup.objects.get(id = groupId)
        accountProductGroupSerializer = serializers.AccountProductGroupSerializer(accountProductGroup)

        predAccounts = accountProductGroup.pred_account.distinct()
        accountProductGroupData = accountProductGroupSerializer.data

        predAccountsData = []

        for predAccount in predAccounts:

            data = serializers.PredAccountSerializer(predAccount).data

            data.update({
                'sub_account_full_code': predAccount.sub_account.full_code,
                'aux_account_full_code': predAccount.aux_account.full_code if predAccount.aux_account else None,
                'sub_account_name': predAccount.sub_account.name,
                'aux_account_name': predAccount.aux_account.name if predAccount.aux_account else None,
                'movement_type_name': predAccount.movement_type.name
            })

            predAccountsData.append(data)

        accountProductGroupData.update({
            'pred_accounts': predAccountsData
        })

        return JsonResponse({ 'status': 'success', 'data': accountProductGroupData })

def editPredAccountGroup(request, groupId):

    if request.method == 'GET':

        return render(request ,'accounts/pred_account_group.html',{'pred_account_group_id': groupId} )

    if request.method == 'POST':
        postData = request.POST
        enterpriseId = request.session['enterpriseId']

        # *********** CREATE ACCOUNTS PRODUCT GROUP ************
 
        accountProductGroup = models.AccountsProductGroup.objects.get(id = groupId)
        accountProductGroup.name = postData['pred_account_group[name]']
        accountProductGroup.save()
        
        for item in accountProductGroup.pred_account.all():
            accountProductGroup.pred_account.remove(item)
            item.delete()

        # *********** CREATE PREDACCOUNTS ************

        i = 1

        while f'pred_account_{i}[movement_type]' in postData:

            predAccount = models.PredAccount.objects.create(
                sub_account_id = postData[f'pred_account_{i}[sub_account]'],
                aux_account_id = postData[f'pred_account_{i}[aux_account]'] if f'pred_account_{i}[aux_account]' in postData else None,
                movement_type_id = postData[f'pred_account_{i}[movement_type]'],
                enterprise_id = enterpriseId,
            )

            # *********** ADD PREDACCOUNTS TO GROUP ************

            accountProductGroup.pred_account.add(predAccount)

            i += 1

        return JsonResponse({'status': 'success', 'message': 'Grupo actualizado con exito', 'redirect_to': '/accounts/pred_accounts'})
