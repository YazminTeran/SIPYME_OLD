from django.shortcuts import render,redirect
from data import models, serializers
from django.http import HttpResponse, JsonResponse
import json
from datetime import datetime
from sipymes.settings import TYPE_DOCUMENT, SECTOR, PAYMENT_METHODS
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl
from enterprises.controller  import EnterpriseController as EnterpriseCtrl

def getPermissions(request,permissionsList,moduleCode = 'enterpriseModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def get_taxes(request):

    if request.method == 'GET':
        taxes = models.Taxes.objects.filter(enterprise_id = request.session['enterpriseId'])
        serializer = serializers.TaxesSerializer(taxes, many=True)

        return JsonResponse({'data':serializer.data})

def get_family(request,section_id):

    if request.method == 'GET':
        print(section_id)
        families = models.Families.objects.filter(enterprise_id=request.session['enterpriseId'],section_id=section_id)
        serializer = serializers.FamiliesSerializer(families,many=True)
    
    return JsonResponse({'families': serializer.data})

def get_retentions_by_type(request):

    if request.method == 'GET':
        retention_type = request.GET['retention_type']
        enterprise_id = request.session['enterpriseId']
        retentions = models.Retentions.objects.filter(retention_type = retention_type, enterprise_id = enterprise_id)
        retentionsSerializer = serializers.RetentionsSerializer(retentions, many= True)

        return JsonResponse(retentionsSerializer.data, safe= False)

def get_tax_by_id(request,tax_id):

    if request.method == 'GET':
        tax = models.Taxes.objects.get(id = tax_id)
        taxSerializer = serializers.TaxesSerializer(tax)

        return JsonResponse(taxSerializer.data, safe=False)

def editEnterprise(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        enterprise_id = request.session['enterpriseId']
        enterprise = models.Enterprises.objects.get(id = enterprise_id)
        regimens = models.Regimen.objects.filter(enterprise_id = enterprise_id)

        return render(request, 'enterprises/edit.html',{'enterprise': enterprise, 'enterprise_ctrl': 'active', 'docTypes': TYPE_DOCUMENT, 'sectors': SECTOR, 'regimens': regimens})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_edit'}):
            return redirect('enterprise')

        enterprise_id = request.session['enterpriseId']
        enterprise = models.Enterprises.objects.get(id = enterprise_id)
        post_data = request.POST
        now = UtilsCtrl.getTimeData()

        enterprise.name = post_data["enterprise[name]"] 
        enterprise.type_doc = post_data["enterprise[type_doc]"] 
        enterprise.number_doc = post_data["enterprise[number_doc]"] 
        enterprise.business_name = post_data["enterprise[business_name]"] 
        enterprise.representative_first_name = post_data["enterprise[representative_first_name]"] 
        enterprise.representative_second_name = post_data["enterprise[representative_second_name]"] 
        enterprise.representative_first_surname = post_data["enterprise[representative_first_surname]"] 
        enterprise.representative_second_surname = post_data["enterprise[representative_second_surname]"] 
        enterprise.representative_type_doc = post_data["enterprise[representative_type_doc]"] 
        enterprise.representative_number_doc = post_data["enterprise[representative_number_doc]"] 
        enterprise.regiman_id = post_data["enterprise[regiman_id]"] 
        enterprise.sector = post_data["enterprise[sector]"] 
        enterprise.address_enterprise = post_data["enterprise[address_enterprise]"] 
        enterprise.email_enterprise = post_data["enterprise[email_enterprise]"] 
        enterprise.phone_1 = post_data["enterprise[phone_1]"] 
        enterprise.phone_2 = post_data["enterprise[phone_2]"] 
        enterprise.cellphone = post_data["enterprise[cellphone]"] 
        enterprise.webpage = post_data["enterprise[webpage]"] 
        enterprise.twitter = post_data["enterprise[twitter]"] 
        enterprise.facebook = post_data["enterprise[facebook]"] 
        enterprise.updated_at = now

        enterprise.save()

        return redirect('/enterprises/edit')

def getSellers(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        rol = models.Rols.objects.filter(enterprise_id = enterpriseId, name = 'seller').first()
        sellers = models.User.objects.filter(rol_id = rol.id,enterprise_id = enterpriseId)
        sellersData = []

        for seller in sellers:
            sellersData.append({
                'id': seller.id,
                'name': seller.name + ' ' + seller.last_name,
            })

        return JsonResponse({'sellers': sellersData})

def getWarehouses(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']
        warehouses = models.WareHouses.objects.filter(enterprise_id = enterpriseId)
        warehousesData = []

        for warehouse in warehouses:
            warehousesData.append({
                'id': warehouse.id,
                'name': warehouse.name, 
                'desc': warehouse.desc, 
            })

        return JsonResponse({'warehouses': warehousesData})

def getThirds(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        getData = request.GET

        data = EnterpriseCtrl.getThirds(enterpriseId, getData)

        return JsonResponse({'data': data, 'status': '200'})

def getPaymentMethods(request):

    if request.method == 'GET':
        enterpriseId = request.session['enterpriseId']
        if enterpriseId:
            payFormats = models.PayFormats.objects.filter(enterprise_id = enterpriseId)
            payFormatsSerializer = serializers.PayFormatsSerializer(payFormats, many = True)

            data = {
                'payment_methods': PAYMENT_METHODS,
                'payment_formats': payFormatsSerializer.data
            }

            return JsonResponse({'data': data, 'status':'success'})

        return JsonResponse({'status': 'error'})