import re
from django.shortcuts import render,redirect
from data import models, serializers
from django.http import HttpResponse, JsonResponse
import json
from datetime import datetime
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl

# Create your views here.

def getPermissions(request,permissionsList,moduleCode = 'listPricesModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def indexListPrice(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':
        enterprise_id = request.session['enterpriseId']
        listPrices = models.ListPrices.objects.filter(enterprise_id = enterprise_id)

        return render(request,'list_price/index.html',{'listPrices': listPrices, 'list_price_ctrl': 'active'})

def newListPrice(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_create'}):
            return redirect('listPricesModule')

        return render(request,'list_price/new.html')
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('listPricesModule')

        now = UtilsCtrl.getTimeData()
        post_data = request.POST
        print(post_data["list_price[predetermined]"])
        enterprise_id = request.session['enterpriseId']
        countDecimals = UtilsCtrl.getCountDecimals(enterprise_id)

        predetermined = 0

        if post_data["list_price[predetermined]"] == 'on':
            predetermined = 1
            prices = models.ListPrices.objects.filter(enterprise_id = enterprise_id)
            for price in prices:
                price.predetermined = 0
                price.save()

        data = {
            "name": post_data["list_price[name]"], 
            "margin": post_data["list_price[margin]"], 
            "predetermined": predetermined, 
            "created_at": now,
            "updated_at": now,
            "enterprise_id": enterprise_id
        }
        print(data)

        listPricesSerializer = serializers.ListPricesSerializer(data = data)

        if listPricesSerializer.is_valid():
            listPricesSerializer.save()

            #services = models.Services.objects.filter(enterprise_id = enterprise_id)

            #for service in services:
            #    priceSold = service.cost_price * listPricesSerializer.data['margin'] / 100  
            #    priceSold += service.cost_price

            #    priceSoldTax = service.price_tax * listPricesSerializer.data['margin'] / 100  
            #    priceSoldTax += service.price_tax

            #    newListPrice = models.ListPriceValues.objects.create(
            #        service_id = service.id,
            #        list_price_id = listPricesSerializer.data['id'],
            #        margin = listPricesSerializer.data['margin'],
            #        predetermined = predetermined,
            #        price_sold = round(priceSold,countDecimals) , 
            #        price_sold_tax = round(priceSoldTax,countDecimals), 
            #        created_at = now, 
            #        updated_at = now,
            #    ) 

            return redirect('/list_prices')

        return JsonResponse({'data': listPricesSerializer.errors})

def deleteListPrice(request,lp_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_delete'}):
            return redirect('listPricesModule')

        listPrices = models.ListPrices.objects.get(id = lp_id)
        listPrices.delete()

        return redirect('/list_prices')

def getListPrice(request,lp_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_edit'}):
            return redirect('listPricesModule')

        listPrice = models.ListPrices.objects.get(id = lp_id)

        return render(request,'list_price/new.html',{'listPrice': listPrice})

    if request.method == 'POST':

        if not getPermissions(request,{'on_edit'}):
            return redirect('listPricesModule')

        post_data = request.POST
        now = UtilsCtrl.getTimeData()
        enterprise_id = request.session['enterpriseId']

        predetermined = 0

        if post_data["list_price[predetermined]"] == 'on':
            predetermined = 1
            prices = models.ListPrices.objects.filter(enterprise_id = enterprise_id)
            for price in prices:
                price.predetermined = 0
                price.save()
        
        listPrice = models.ListPrices.objects.get(id = lp_id)
        listPrice.name = post_data["list_price[name]"] 
        listPrice.margin = post_data["list_price[margin]"] 
        listPrice.predetermined = predetermined
        listPrice.updated_at = now
        listPrice.save()

        listPrices = models.ListPrices.objects.filter(enterprise_id = enterprise_id, predetermined = 1)
        
        if len(listPrices) == 0:
            listPrice =  models.ListPrices.objects.filter(enterprise_id = enterprise_id).first()
            listPrice.predetermined = 1 
            listPrice.updated_at = now
            listPrice.save()


        return redirect('/list_prices')

def listPricesList(request):

    if request.method == 'GET':

        enterpriseId = request.session['enterpriseId']

        listPrices = models.ListPrices.objects.filter(enterprise_id = enterpriseId)
        listPricesSerializer = serializers.ListPricesSerializer(listPrices, many = True)

        return JsonResponse({'status': 'success','data':listPricesSerializer.data})