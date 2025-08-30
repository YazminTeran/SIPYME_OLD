from django.shortcuts import render,redirect
from data import models, serializers
from django.http import HttpResponse, JsonResponse
import json
from datetime import datetime
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl

def getPermissions(request,permissionsList,moduleCode = 'taxesModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def indexTax(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':
        enterprise_id = request.session['enterpriseId']
        taxes = models.Taxes.objects.filter(enterprise_id = enterprise_id)

        return render(request, 'tax/index.html', {'taxes': taxes,'tax_ctrl': 'active'})

def deleteTax(request, tax_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_delete'}):
            return redirect('taxesModule')

        tax = models.Taxes.objects.get(id = tax_id)
        tax.delete()

        return redirect('/taxes')

def newTax(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_create'}):
            return redirect('taxesModule')

        return render(request,'tax/new.html')
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('taxesModule')

        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        now = UtilsCtrl.getTimeData()
        tax = {
            "name": post_data["tax[name]"], 
            "description": post_data["tax[description]"], 
            "percentage": post_data["tax[percentage]"], 
            "type_tax": post_data["tax[type_tax]"],
            "enterprise_id": enterprise_id,
            "created_at": now,
            "updated_at": now
        }

        taxSerializer = serializers.TaxesSerializer(data = tax)

        if taxSerializer.is_valid():
            taxSerializer.save()

            return redirect('/taxes')

        return JsonResponse({'data': taxSerializer.errors})

def taxesList(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId'] 
        taxes = models.Taxes.objects.filter(enterprise_id = enterpriseId)
        taxesSerializer = serializers.TaxesSerializer(taxes,many = True)

        return JsonResponse({'status': 'success', 'data':taxesSerializer.data})