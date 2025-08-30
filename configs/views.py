from billing.controllers import BillCtrl
from django.shortcuts import render,redirect
from data import models, serializers
from django.http import JsonResponse
from providers.controllers import ProviderCtrl
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl
from sipymes.settings import RETENTION_SHORT_TYPES, BILL_TYPES
import json
from django.db.models import Sum

def getPermissions(request,permissionsList,moduleCode = 'configsModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def generalConfig(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':
        enterprise_id = request.session['enterpriseId']
        configs = models.Configs.objects.filter(enterprise_id = enterprise_id)
        
        return render(request,'configs/general.html',{'configs': configs, 'configs_ctrl': 'active'})

    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('configsModule')

        post_data = request.POST
        i = 0
        for data in post_data:
            if i > 1:
                config = models.Configs.objects.get(id = int(data))
                config.value = post_data[str(data)]
                config.save()
            i += 1 

        return redirect('/configs/general')

def consecutiveConfig(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        enterprise_id = request.session['enterpriseId']
        consecutives = models.Consecutives.objects.filter(enterprise_id = enterprise_id)
        consecData = []

        for consec in consecutives:
            name = UtilsCtrl.documentTypesByTypeBill(consec.type_bill)

            if name != None:
                consecData.append({
                    'id': consec.id,
                    'name': name,
                    'current_number': consec.current_number,
                })
        
        print(consecData)

        return render(request, 'configs/consecutives.html', {'consecs' : consecData, 'configs_ctrl': 'active'})

def newConsecutiveConfig(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        return render(request, 'configs/new_consecutive.html')
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('configsModule')

        post_data = request.POST
        enterprise_id = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        requiredPrefix = 1
        
        if 'consecutive[required_prefix]' in post_data:
            if post_data['consecutive[required_prefix]'] == '1':
                requiredPrefix = 0

        consecutive = {
            "enterprise_id" : enterprise_id,
            "type_bill" : post_data["consecutive[type_bill]"],
            "current_number" : post_data["consecutive[current_number]"],
            "prefix" : post_data["consecutive[prefix]"],
            "required_prefix" : requiredPrefix,
            "created_at" : now,
            "updated_at" : now,
        }

        consecutiveSerializer = serializers.ConsecutivesSerializer(data = consecutive)

        if consecutiveSerializer.is_valid():
            consecutiveSerializer.save()

            return redirect('/configs/consecutives')

        return JsonResponse({'data': consecutiveSerializer.errors}) 

def deleteConsecutiveConfig(request, consec_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_delete'}):
            return redirect('configsModule')

        consec = models.Consecutives.objects.get(id = consec_id)
        consec.delete()

        return redirect('/configs/consecutives')

def editConsecutiveConfig(request, consec_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_edit'}):
            return redirect('configsModule')

        consecutive = models.Consecutives.objects.get(id = consec_id)

        return render(request, 'configs/new_consecutive.html', {'consecutive': consecutive})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_edit'}):
            return redirect('configsModule')

        post_data = request.POST
        consec = models.Consecutives.objects.get(id = consec_id)
        now = UtilsCtrl.getTimeData()
        print(post_data)

        requiredPrefix = 1
        
        if 'consecutive[required_prefix]' in post_data:
            if post_data['consecutive[required_prefix]'] == '1':
                requiredPrefix = 0

        consec.type_bill = post_data["consecutive[type_bill]"]
        consec.current_number = post_data["consecutive[current_number]"]
        consec.prefix = post_data["consecutive[prefix]"]
        consec.required_prefix = requiredPrefix
        consec.uodated_at = now
        consec.save()

        return redirect('/configs/consecutives')

def resolutionsConfig(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':
        enterprise_id = request.session['enterpriseId']
        resolutions = models.Resolutions.objects.filter(enterprise_id = enterprise_id)
        configResolution = models.ConfigResolutions.objects.filter(enterprise_id = enterprise_id).first()
        isRequired = configResolution.required

        configResolutionsData = []

        for resolution in resolutions:
            resolutionCode = models.ResolutionsCodes.objects.filter(resolution_id = resolution.id).first()
            configResolutionsData.append({
                'id': resolution.id,
                'state': resolution.state,
                'predefined': resolution.predefined,
                'number_resolutions': resolution.number_resolutions,
                'date': UtilsCtrl.siimpleDateFormatter(resolution.date, 'date'),
                'date_expiration': UtilsCtrl.siimpleDateFormatter(resolution.date_expiration, 'date'),
                'prefix': resolutionCode.prefix,
                'current_number': resolutionCode.current_number,
            })
        
        return render(request,'configs/resolutions.html',{'configs_ctrl': 'active', 'resolutions': configResolutionsData, 'isRequired':isRequired})

def editResolutionsConfig(request, resolution_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_edit'}):
            return redirect('configsModule')

        resolution = models.Resolutions.objects.get(id = resolution_id)
        resolutionCode = models.ResolutionsCodes.objects.filter(resolution = resolution_id).first()

        return render(request,'configs/new_resolution.html',{'resolution': resolution, 'resolutionCodes': resolutionCode})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_edit'}):
            return redirect('configsModule')

        now = UtilsCtrl.getTimeData()
        post_data = request.POST
        print(post_data)
        resolution = models.Resolutions.objects.get(id = resolution_id)

        resolution.number_resolutions = post_data["resolution[number_resolutions]"]
        resolution.date = post_data["resolution[date]"]
        resolution.date_expiration = post_data["resolution[date_expiration]"]
        resolution.state = 0
        if post_data["resolution[state]"] == 'on':
            resolution.state = 1
        resolution.updated_at = now

        resolution.save()
        
        resolutionCodes = models.ResolutionsCodes.objects.filter(resolution = resolution_id).first()
        resolutionCodes.prefix  = post_data["resolutions_code[prefix]"]
        resolutionCodes.number_start = post_data["resolutions_code[number_start]"]
        resolutionCodes.number_end = post_data["resolutions_code[number_end]"]
        resolutionCodes.current_number = int(post_data["resolutions_code[current_number]"])
        resolutionCodes.updated_at = now
        resolutionCodes.save()

        return JsonResponse({'status': 'success', 'message': 'Resolución creada con exito', 'redirect_to': '/configs/resolutions'})

def newResolutionCodes(request, resolution_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_create'}):
            return redirect('configsModule')

        resolution = models.Resolutions.objects.get(id = resolution_id)

        return render(request,'configs/new_resolution_codes.html',{ 'resolution': resolution})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('configsModule')

        post_data = request.POST
        enterprise_id = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        resolutionCodes = {
            "resolution" : resolution_id, 
            "prefix"  : post_data["resolutions_code[prefix]"],
            "number_start"  : post_data["resolutions_code[number_start]"],
            "number_end"  : post_data["resolutions_code[number_end]"],
            "current_number"  : post_data["resolutions_code[current_number]"],
            "created_at"  : now, 
            "updated_at"  : now 
        }

        resolutionCodesSerializer = serializers.ResolutionsCodesSerializer(data = resolutionCodes)

        if resolutionCodesSerializer.is_valid():
            resolutionCodesSerializer.save()

            consecutive = models.Consecutives.objects.filter(enterprise_id = enterprise_id, type_bill = 4)[0]
            consecutive.required_prefix = 1
            consecutive.save()

            return redirect('/configs/resolutions/'+str(resolution_id)+'/edit')
        
        return JsonResponse({'data': resolutionCodesSerializer.errors})

def editResolutionCodes(request, resolution_id, resc_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_edit'}):
            return redirect('configsModule')

        resolution = models.Resolutions.objects.get(id = resolution_id)
        resolutionCodes = models.ResolutionsCodes.objects.get(id = resc_id)

        return render(request,'configs/new_resolution_codes.html',{ 'resolution': resolution, 'resolutionCodes': resolutionCodes})

    if request.method == 'POST':

        if not getPermissions(request,{'on_edit'}):
            return redirect('configsModule')

        post_data = request.POST
        now = UtilsCtrl.getTimeData()
        resolutionCodes = models.ResolutionsCodes.objects.get(id = resc_id)
        resolutionCodes.prefix  = post_data["resolutions_code[prefix]"]
        resolutionCodes.number_start = post_data["resolutions_code[number_start]"]
        resolutionCodes.number_end = post_data["resolutions_code[number_end]"]
        resolutionCodes.current_number = int(post_data["resolutions_code[current_number]"])
        resolutionCodes.updated_at = now
        resolutionCodes.save()

        return redirect('/configs/resolutions/'+str(resolution_id)+'/edit')

def deleteResolutionCodes(request, resolution_id,resc_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_delete'}):
            return redirect('configsModule')

        resolutionCodes = models.ResolutionsCodes.objects.get(id = resc_id)
        resolutionCodes.delete()

        return redirect('/configs/resolutions/'+str(resolution_id)+'/edit')

def newResolutionsConfig(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_create'}):
            return redirect('configsModule')

        return render(request, 'configs/new_resolution.html')
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('configsModule')

        post_data = request.POST
        enterprise_id = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()

        resolution = {
            "enterprise_id" : enterprise_id, 
            "required" : 1, 
            "number_resolutions" : post_data["resolution[number_resolutions]"],
            "date" : post_data["resolution[date]"], 
            "date_expiration" : post_data["resolution[date_expiration]"], 
            "state" : 1, 
            "created_at" : now ,
            "updated_at" : now 
        }

        resolutionSerializer = serializers.ResolutionsSerializer(data = resolution)

        if resolutionSerializer.is_valid():
            resolutionSerializer.save()
            configResolution = models.ConfigResolutions.objects.filter(enterprise_id = enterprise_id).first()
            configResolution.required = 1
            configResolution.save()
            
            resolutionCodes = {
            "resolution" : resolutionSerializer.data["id"], 
            "prefix"  : post_data["resolutions_code[prefix]"],
            "number_start"  : post_data["resolutions_code[number_start]"],
            "number_end"  : post_data["resolutions_code[number_end]"],
            "current_number"  : post_data["resolutions_code[current_number]"],
            "created_at"  : now, 
            "updated_at"  : now 
            }

            resolutionCodesSerializer = serializers.ResolutionsCodesSerializer(data = resolutionCodes)

            if resolutionCodesSerializer.is_valid():
                resolutionCodesSerializer.save()

                consecutive = models.Consecutives.objects.filter(enterprise_id = enterprise_id, type_bill = 4).first()
                consecutive.required_prefix = 1
                consecutive.save()

                return JsonResponse({'status': 'success', 'message': 'Resolución creada con exito', 'redirect_to': '/configs/resolutions'})
        
        return JsonResponse({'status': 'error', 'message': resolutionSerializer.errors})

def deleteResolutionsConfig(request, resolution_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_delete'}):
            return redirect('configsModule')

        enterpriseId = request.session['enterpriseId']
        resolutionsCodes = models.ResolutionsCodes.objects.filter(resolution = resolution_id)
        resolutionsCodes.delete()
        resolution = models.Resolutions.objects.get(id = resolution_id)
        resolution.delete()
        resolutions = models.Resolutions.objects.filter(enterprise_id = enterpriseId)
        if len(resolutions) == 0:
            resolutionsConfig = models.ConfigResolutions.objects.filter(enterprise_id = enterpriseId)
            resol = resolutionsConfig[0]
            resol.required = 0
            resol.updated_at = UtilsCtrl.getTimeData()
            resol.save()

        return redirect('/configs/resolutions')

def billSaleConsecutive(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        consecutive = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 4)

        return render(request,'configs/config_resolutions.html',{'consecutive': consecutive[0] })

def billSalleSimpleResolutionCode(request, consec_id):

    if request.method == 'POST':
        post_data = request.POST
        now = UtilsCtrl.getTimeData()
        requiredPrefix = 1
        
        if 'consecutive[required_prefix]' in post_data:
            if post_data['consecutive[required_prefix]'] == 'on':
                requiredPrefix = 0

        consecutive = models.Consecutives.objects.get(id = consec_id)
        consecutive.current_number = post_data['consecutive[current_number]']
        consecutive.prefix = post_data['consecutive[prefix]']
        consecutive.required_prefix = requiredPrefix
        consecutive.updated_at = now
        consecutive.save()

        return redirect('/configs/config_resolutions')

def test(request):
    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        resolutions = models.ConfigResolutions.objects.filter(enterprise_id = enterpriseId)
        resolutions.delete()

        return redirect('/configs')

def getCities(request):
    if request.method == 'GET':
        department = request.GET['department_id']
        cities = models.Cities.objects.filter(department_id = department).order_by('name')
        citiesSerializer = serializers.CitiesSerializer(cities, many = True)

        return JsonResponse({'cities': citiesSerializer.data})

def getCountDecimals(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        config = models.Configs.objects.filter(enterprise_id = enterpriseId, type_config = 1).first()
        configSerializer = serializers.ConfigsSerializer(config)

        return JsonResponse({'data': configSerializer.data})

def indexBanks(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        subAccount = models.SubAccounts.objects.filter(enterprise_id = enterpriseId, full_code = '111005').first()
        thirdAccounts = models.ThirdAccounts.objects.filter(enterprise_id = enterpriseId, sub_account_id = subAccount.id)
        thirdAccountsData = []
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)


        for thirdAccount in thirdAccounts:
            totalDebit = models.AccountMovements.objects.filter(puc_third_account_id = thirdAccount.id).aggregate(Sum('value_debit'))
            totalCredit = models.AccountMovements.objects.filter(puc_third_account_id = thirdAccount.id).aggregate(Sum('value_credit'))

            ballance = totalDebit['value_debit__sum'] - totalCredit['value_credit__sum']

            data = {
                'id': thirdAccount.id,
                'full_code': thirdAccount.full_code,
                'name': thirdAccount.name,
                'ballance': UtilsCtrl.moneyFormatter(ballance,countDecimals),
                'url_movements': f'/accounts/{thirdAccount.id}/stats?type=thirdaccount'
            }

            thirdAccountsData.append(data)

        return render(request,'configs/banks.html',{'configs_ctrl': 'active', 'accounts': thirdAccountsData})

    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('configsModule')

        enterpriseId = request.session['enterpriseId']
        post_data = request.POST
        now = UtilsCtrl.getTimeData()

        subaccountCounter = models.SubAccounts.objects.filter(full_code = '315010', enterprise_id = enterpriseId).first()
        lastThirdAccountCounter = models.ThirdAccounts.objects.filter(sub_account_id = subaccountCounter.id).order_by('-id').first()
        
        code = 1

        if lastThirdAccountCounter != None:
            code = int(lastThirdAccountCounter.code) + 1

        thirdAccountCounter = models.ThirdAccounts.objects.create(
            name = post_data['bank_name'],
            code = str(code) if code > 9 else '0'+str(code),
            sub_account_id = subaccountCounter.id,
            full_code = '315010' + str(code) if code > 9 else '3150100'+str(code),
            initial_balance = 0,
            enterprise_id = enterpriseId,
            created_at = now,
            updated_at = now
        )

        subaccount = models.SubAccounts.objects.filter(full_code = '111005', enterprise_id = enterpriseId).first()
        lastThirdAccount = models.ThirdAccounts.objects.filter(sub_account_id = subaccount.id).order_by('-id').first()

        code = 1

        if lastThirdAccount != None:
            code = int(lastThirdAccount.code) + 1

        thirdAccount = models.ThirdAccounts.objects.create(
            name = post_data['bank_name'],
            code = str(code) if code > 9 else '0'+str(code),
            sub_account_id = subaccount.id,
            full_code = '111005' + str(code) if code > 9 else '1110050'+str(code),
            initial_balance = post_data['bank_balance'],
            enterprise_id = enterpriseId,
            created_at = now,
            updated_at = now,
            counter_code = thirdAccountCounter.full_code
        )

        BillCtrl.thirdaccountMovementRegistry(fullCode = thirdAccount.full_code, enterpriseId = enterpriseId,  valueDebit = post_data['bank_balance'], valueCredit = 0, billId = None, state = 'registered')

        BillCtrl.thirdaccountMovementRegistry(fullCode = thirdAccountCounter.full_code, enterpriseId = enterpriseId,  valueDebit = 0, valueCredit = post_data['bank_balance'], billId = None, state = 'registered')

        return JsonResponse({'status': 'success','message': 'Cuenta creada con exito', 'redirect_to': '/configs/accounts/banks' })

def indexBoxes(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        subAccountDefault = models.SubAccounts.objects.filter(enterprise_id = enterpriseId, full_code = '110505').first()
        subAccount = models.SubAccounts.objects.filter(enterprise_id = enterpriseId, full_code = '110510').first()
        thirdAccounts = models.ThirdAccounts.objects.filter(enterprise_id = enterpriseId, sub_account_id = subAccountDefault.id).union(models.ThirdAccounts.objects.filter(enterprise_id = enterpriseId, sub_account_id = subAccount.id))
        thirdAccountsData = []
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)

        for thirdAccount in thirdAccounts:
            totalDebit = models.AccountMovements.objects.filter(puc_third_account_id = thirdAccount.id).aggregate(Sum('value_debit'))
            totalCredit = models.AccountMovements.objects.filter(puc_third_account_id = thirdAccount.id).aggregate(Sum('value_credit'))

            ballance = totalDebit['value_debit__sum'] - totalCredit['value_credit__sum'] if totalDebit['value_debit__sum'] and totalCredit['value_credit__sum'] else 0

            data = {
                'id': thirdAccount.id,
                'full_code': thirdAccount.full_code,
                'name': thirdAccount.name,
                'ballance': UtilsCtrl.moneyFormatter(ballance,countDecimals),
                'url_movements': f'/accounts/{thirdAccount.id}/stats?type=thirdaccount'
            }

            thirdAccountsData.append(data)

        return render(request,'configs/boxes.html',{'configs_ctrl': 'active','accounts': thirdAccountsData})

    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('configsModule')

        enterpriseId = request.session['enterpriseId'] 
        post_data = request.POST
        now = UtilsCtrl.getTimeData()

        subaccountCounter = models.SubAccounts.objects.filter(full_code = '315005', enterprise_id = enterpriseId).first()
        lastThirdAccountCounter = models.ThirdAccounts.objects.filter(sub_account_id = subaccountCounter.id).order_by('-id').first()
        
        code = 1

        if lastThirdAccountCounter != None:
            code = int(lastThirdAccountCounter.code) + 1

        thirdAccountCounter = models.ThirdAccounts.objects.create(
            name = post_data['box_name'],
            code = str(code) if code > 9 else '0'+str(code),
            sub_account_id = subaccountCounter.id,
            full_code = '315005' + str(code) if code > 9 else '3150050'+str(code),
            initial_balance = 0,
            enterprise_id = enterpriseId,
            created_at = now,
            updated_at = now
        )

        subaccount = models.SubAccounts.objects.filter(full_code = '110510', enterprise_id = enterpriseId).first()
        lastThirdAccount = models.ThirdAccounts.objects.filter(sub_account_id = subaccount.id).order_by('-id').first()

        code = 1

        if lastThirdAccount != None:
            code = int(lastThirdAccount.code) + 1

        thirdAccount = models.ThirdAccounts.objects.create(
            name = post_data['box_name'],
            code = str(code) if code > 9 else '0'+str(code),
            sub_account_id = subaccount.id,
            full_code = '110510' + str(code) if code > 9 else '1105100'+str(code),
            initial_balance = post_data['box_balance'],
            enterprise_id = enterpriseId,
            created_at = now,
            updated_at = now,
            counter_code = thirdAccountCounter.full_code
        )

        BillCtrl.thirdaccountMovementRegistry(fullCode = thirdAccount.full_code, enterpriseId = enterpriseId,  valueDebit = post_data['box_balance'], valueCredit = 0, billId = None, state = 'registered')

        BillCtrl.thirdaccountMovementRegistry(fullCode = thirdAccountCounter.full_code, enterpriseId = enterpriseId,  valueDebit = 0, valueCredit = post_data['box_balance'], billId = None, state = 'registered')

        return JsonResponse({'status': 'success','message': 'Cuenta creada con exito', 'redirect_to': '/configs/accounts/boxes' })

def deleteThirdAccount(request, thirdAccountId):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_delete'}):
            return redirect('configsModule')

        accountMovements = models.AccountMovements.objects.filter(puc_third_account_id = thirdAccountId)
        thirdAccount = models.ThirdAccounts.objects.get(id = thirdAccountId)
        totalDebit = models.AccountMovements.objects.filter(puc_third_account_id = thirdAccount.id).aggregate(Sum('value_debit'))
        accountType = 'banks' if (thirdAccount.full_code)[0:6] == '111005' else 'boxes'

        if totalDebit != None and totalDebit['value_debit__sum'] > 0:

            totalCredit = models.AccountMovements.objects.filter(puc_third_account_id = thirdAccount.id).aggregate(Sum('value_credit'))
            totalCounter = models.AccountMovements.objects.filter(puc_third_account__full_code = thirdAccount.counter_code).aggregate(Sum('value_credit'))

            ballance = 0

            if totalDebit['value_debit__sum'] != None and totalCounter['value_credit__sum'] != None:
                ballance = totalDebit['value_debit__sum'] - totalCounter['value_credit__sum']
            
            if ballance != 0:

                return JsonResponse({'status': 'error', 'message': 'La cuenta no se puede eliminar debido a que tiene movimientos asociados y el saldo no es 0'})
            else:
                thirdAccount.available = False
                thirdAccount.save()

                return JsonResponse({'status': 'success', 'message': 'La cuenta se ha deshabilitado correctamente', 'redirect_to': '/configs/accounts/' + accountType})
                
        accountMovement = accountMovements.first()

        if accountMovement != None:
            accountMovement.delete()

        thirdAccountCounter = models.ThirdAccounts.objects.filter(full_code = thirdAccount.full_code).first()
        thirdAccountCounter.delete()
        thirdAccount.delete()


        return JsonResponse({'status': 'success', 'message': 'La cuenta se ha eliminado con exito', 'redirect_to': '/configs/accounts/' + accountType})

def resolutionIsRequired(request):

    if request.method == 'GET':
        required = request.GET['required']
        enterpriseId = request.session['enterpriseId']

        if required != None:
            configResolution = models.ConfigResolutions.objects.filter(enterprise_id = enterpriseId).first()
            if required == 'Activar':
                configResolution.required = 1 
            else:
                configResolution.required = 0 
        
            configResolution.save()

            return redirect('/configs/resolutions')
        
        return JsonResponse({'status': 'error','message': 'el parametro required es requerido'})

def resolutionStatus(request, resolutionId):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        resolution = models.Resolutions.objects.get(id = resolutionId)
        consecutive = models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = 4).first()
        configResolution = models.ConfigResolutions.objects.filter(enterprise_id = enterpriseId).first()

        if resolution.state == 1:
            resolution.state = 0
            resolution.updated_at = now
            resolution.save()

            activeResoluctions = models.Resolutions.objects.filter(enterprise_id = enterpriseId, state=1)


            print(activeResoluctions.count())

            if activeResoluctions.count() == 0:

                consecutive.required_prefix = 0 
                consecutive.updated_at = now
                consecutive.save()

                configResolution.required = 0
                configResolution.updated_at = now
                configResolution.save()

        
        else:
            resolution.state = 1
            resolution.updated_at = now
            resolution.save()

            consecutive.required_prefix = 1
            consecutive.updated_at = now
            consecutive.save()

            configResolution.required = 1
            configResolution.updated_at = now
            configResolution.save()



        
        return JsonResponse({'status': 'success', 'message': 'Resolución actualizada.', 'redirect_to': '/configs/resolutions'})

def retentionsList(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']

        retentionsData = []
        
        retentions = models.Retentions.objects.filter(enterprise_id = enterpriseId)

        for retention in retentions:
            retentionsData.append({
                'id': retention.id,
                'str': str(retention.id) + ' | ' + RETENTION_SHORT_TYPES[retention.retention_type] + ' | ' + retention.name + ' ' + str(retention.percentage),
                'name': retention.name,
                'percentage': retention.percentage,
                'type': retention.retention_type,
            })
        
        return JsonResponse({'retentions-list': retentionsData, 'retentions-json': json.dumps(retentionsData)})

def resolutionPredefined(request, resolutionId):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        resolutions = models.Resolutions.objects.filter(enterprise_id = enterpriseId)

        for resolution in resolutions:
            value = False 

            if resolution.id == int(resolutionId):
                value = True 

            resolution.predefined = value 
            resolution.updated_at = now
            print(resolution.predefined)
            resolution.save()

            resolutionCode = models.ResolutionsCodes.objects.filter(resolution_id = resolution.id).first()
            resolutionCode.predefined = value 
            resolutionCode.updated_at = now
            print(resolutionCode.predefined)
            resolutionCode.save()


        return JsonResponse({'status': 'success', 'message': 'Resolución predefinida.', 'redirect_to': '/configs/resolutions'})

def getConfigs(request):
    """
        GET Initial configs for a document type

        Args:
            type_bill (int): id for a document type in BILL_TYPES.

        Returns:
            json configs: 
                consecutive,

        Raises:
            TipoError: Descripción de las excepciones que puede generar la función.

    """

    # ****** GET METHOD *******

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']

        # ********* PARAMS VALIDATION *********

        typeBill = int(request.GET['type_bill']) if 'type_bill' in request.GET else None

        if typeBill == None or typeBill not in BILL_TYPES:
            return JsonResponse({'status':'error', 'message': 'Debe seleccionar un tipo de documento válido'})

        # ******** END *******

        # ******** GET CONSECUTIVE CONFIG ********

        consecutive =models.Consecutives.objects.filter(enterprise_id = enterpriseId, type_bill = typeBill).first()
        consecutiveData = {
            'id': consecutive.id,
            'type_bill_id': consecutive.type_bill,
            'type_bill': BILL_TYPES[consecutive.type_bill],
            'current_number': consecutive.current_number,
            'prefix': consecutive.prefix,
            'required_prefix': consecutive.required_prefix,
        }

        # ******* END ******

        # ******* GET PROVIDERS *******

        providersData = ProviderCtrl.getProviders(enterpriseId, {})

        configsData = {
            'consecutive': consecutiveData,
            'providers': providersData
        }

        return JsonResponse({'status': 'success', 'data': configsData})

    # ******* END *******
