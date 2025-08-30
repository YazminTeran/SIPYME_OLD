import empleoyee
from django.shortcuts import render
from data import models, serializers
from django.http import JsonResponse
from sipymes.settings import TYPE_CONTRACT, TYPE_CONTRACT_TERM, TYPE_DOCUMENT, TYPE_SALARY_BASE
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl

# Create your views here.

def getPermissions(request,permissionsList,moduleCode = 'empleoyeeModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def indexEmpleoyee(request):

    if request.method == 'GET':

        empleoyees = models.empleoyee.objects.filter(enterprise_id = request.session['enterpriseId'])

        return render(request,'empleoyee/index.html',{'payroll_ctrl': 'active','empleoyee_ctrl': 'active','empleoyees': empleoyees})

def create(request):

    ##if not getPermissions(request,{'on_access'}):
        ##return redirect('dashboard')

    if request.method == 'GET':

        ##if not getPermissions(request,{'on_access', 'on_create'},'empleoyee'):
            ##return redirect('empleoyee')

        documentTypes       = TYPE_DOCUMENT
        contractTypes       = TYPE_CONTRACT
        contractTermTypes   = TYPE_CONTRACT_TERM
        salaryBaseTypes     = TYPE_SALARY_BASE
        enterprise_id       = request.session['enterpriseId']
        userRols            = models.Rols.objects.filter(enterprise_id = enterprise_id)
        userRolsSerializer  = serializers.RolsSerializer(userRols, many = True)

        return render(request,'empleoyee/new.html',{'documentTypes': documentTypes, 'userRols': userRolsSerializer.data, 'contractTypes': contractTypes, 'contractTermTypes':contractTermTypes,'salaryBaseTypes':salaryBaseTypes})

def save(request):

    ## if not getPermissions(request,{'on_access'}):
        ## return redirect('dashboard')

    if request.method == 'POST':

        ## if not getPermissions(request,{'on_access','on_create'},'empleoyees'):
            ## return redirect('empleoyees')

        post_data = request.POST
        enterpriseId = request.session['enterpriseId']

        # ********* DATA FORM VALIDATE ********

        # Validating if document number exists

        empleoyeeValidate = models.empleoyee.objects.filter(eid = post_data['empleoyee[eid]'], enterprise_id = enterpriseId).first()

        if empleoyeeValidate != None:
            return JsonResponse({'status': 'error', 'message': 'El número de documento ya se encuentra registrado'})
        
        # Validating if email exists

        empleoyeeValidate = models.empleoyee.objects.filter(email = post_data['empleoyee[email]'], enterprise_id = enterpriseId).first()

        if empleoyeeValidate != None:
            return JsonResponse({'status': 'error', 'message': 'El email ya se encuentra registrado'})

        # New empleoyee registry

        empleoyee                   = models.empleoyee()
        empleoyee.type_eid          = post_data['empleoyee[type_eid]']
        empleoyee.eid               = post_data['empleoyee[eid]']
        empleoyee.name1             = post_data['empleoyee[name1]']
        empleoyee.name2             = post_data['empleoyee[name1]']
        empleoyee.last_name_1       = post_data['empleoyee[last_name_1]']
        empleoyee.last_name_2       = post_data['empleoyee[last_name_2]']
        empleoyee.email             = post_data['empleoyee[email]']
        empleoyee.type_contract     = post_data['empleoyee[type_contract]']
        empleoyee.contract_term     = post_data['empleoyee[contract_term]']
        empleoyee.contract_date     = post_data['empleoyee[contract_date]']
        empleoyee.base_salary_type  = post_data['empleoyee[base_salary_type]']
        empleoyee.salary            = post_data['empleoyee[salary]']
        empleoyee.contract_term     = post_data['empleoyee[contract_term]']
        empleoyee.enterprise_id     = request.session['enterpriseId'] 
        empleoyee.created_at        = UtilsCtrl.getTimeData() 
        empleoyee.updated_at        = UtilsCtrl.getTimeData()
        empleoyee.save()

        return JsonResponse({'status': 'success', 'message': 'empleoyeee creado con exito', 'redirect_to': '/empleoyee'})

