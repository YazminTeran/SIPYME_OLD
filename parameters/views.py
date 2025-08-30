from django.shortcuts import render,redirect
from data import models, serializers
from django.http import HttpResponse, JsonResponse
import json
from datetime import datetime
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl

def getPermissions(request,permissionsList,moduleCode = 'parametersModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def indexRegimen(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'}, 'regimen'):
            return redirect('dashboard')

        enterprise_id = request.session['enterpriseId']
        regimens = models.Regimen.objects.filter(enterprise_id = enterprise_id )

        return render(request, 'regimen/index.html', {'regimen_ctrl': 'active', 'parameters_ctrl': 'active', 'regimens': regimens})

def newRegimen(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'}, 'regimen'):
            return redirect('regimen')

        return render(request, 'regimen/new.html')
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'}, 'regimen'):
            return redirect('regimen')

        enterprise_id = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        post_data = request.POST
        print(post_data)

        regimen = {
            "name" : post_data['regiman[name]'],
            "is_admin" : 1,
            "enterprise" : enterprise_id,
            "created_at" : now,
            "updated_at" : now
        }

        regimenSerializer = serializers.RegimenSerializer(data = regimen)

        if regimenSerializer.is_valid():
            regimenSerializer.save()

            return redirect('/parameters/regimen')

        return JsonResponse({'data': regimenSerializer.errors})

def editRegimen(request, regimen_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'}, 'regimen'):
            return redirect('regimen')

        regimen = models.Regimen.objects.get(id = regimen_id)

        return render(request, 'regimen/new.html', {'regimen': regimen})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_edit'}, 'regimen'):
            return redirect('regimen')

        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        now = UtilsCtrl.getTimeData()

        regimen = models.Regimen.objects.get(id = regimen_id)
        regimen.name = post_data['regiman[name]']
        regimen.updated_at = now
        regimen.save()

        return redirect('/parameters/regimen')

def deleteRegimen(request, regimen_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_delete'}, 'regimen'):
            return redirect('regimen')

        regimen = models.Regimen.objects.get(id = regimen_id)
        regimen.delete()

        return redirect('/parameters/regimen')

def indexPayFormats(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'}, 'paymentFormats'):
            return redirect('dashboard')

        enterprise_id = request.session['enterpriseId']
        payFormats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)

        return render(request, 'pay_formats/index.html',{'parameters_ctrl': 'active', 'pay_formats_ctrl': 'active', 'payFormats': payFormats})

def newPayFormat(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'}, 'paymentFormats'):
            return redirect('paymentFormats')

        return render(request, 'pay_formats/new.html')
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'}, 'paymentFormats'):
            return redirect('paymentFormats')

        post_data = request.POST
        enterprise_id = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()

        payFormat = {
            "name" : post_data["pay_format[name]"],
            "is_admin" : 1,
            "enterprise_id" : enterprise_id,
            "number_day" : post_data["pay_format[number_day]"],
            "created_at" : now,
            "updated_at" : now
        }

        payFormatSerializer = serializers.PayFormatsSerializer(data = payFormat)

        if payFormatSerializer.is_valid():
            payFormatSerializer.save()

            return redirect('/parameters/pay_formats')
        
        return JsonResponse({'data': payFormatSerializer.errors})

def indexUnits(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'}, 'units'):
            return redirect('dashboard')

        enterprise_id = request.session['enterpriseId']
        units = models.Units.objects.filter(enterprise_id = enterprise_id )

        return render(request, 'units/index.html', {'unit_ctrl': 'active', 'parameters_ctrl': 'active', 'units': units})

def newUnit(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'}, 'units'):
            return redirect('units')

        return render(request, 'units/new.html')
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'}, 'units'):
            return redirect('units')

        enterprise_id = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        post_data = request.POST

        unit = {
            "name" : post_data['unit[name]'],
            "description" : post_data['unit[description]'],
            "is_admin" : 0,
            "enterprise_id" : enterprise_id,
            "created_at" : now,
            "updated_at" : now
        }

        unitSerializer = serializers.UnitsSerializer(data = unit)

        if unitSerializer.is_valid():
            unitSerializer.save()

            return redirect('/parameters/units')
        
        return JsonResponse({'data': unitSerializer.errors})

def editUnit(request, unit_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'}, 'units'):
            return redirect('units')

        unit = models.Units.objects.get(id = unit_id)

        return render(request, 'units/new.html', {'unit': unit})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_edit'}, 'units'):
            return redirect('units')

        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        now = UtilsCtrl.getTimeData()

        unit = models.Units.objects.get(id = unit_id)
        unit.name = post_data['unit[name]']
        unit.description = post_data['unit[description]']
        unit.updated_at = now
        unit.save()

        return redirect('/parameters/units')

def deleteUnit(request, unit_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_delete'}, 'units'):
            return redirect('units')

        unit = models.Units.objects.get(id = unit_id)
        unit.delete()

        return redirect('/parameters/units')

def indexSections(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'}, 'sections'):
            return redirect('dashboard')

        enterprise_id = request.session['enterpriseId']
        sections = models.Sections.objects.filter(enterprise_id = enterprise_id )

        return render(request, 'sections/index.html', {'section_ctrl': 'active', 'parameters_ctrl': 'active', 'sections': sections})

def newSection(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'}, 'sections'):
            return redirect('sections')

        return render(request, 'sections/new.html')
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'}, 'sections'):
            return redirect('sections')

        enterprise_id = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        post_data = request.POST

        section = {
            "name" : post_data['section[name]'],
            "description" : post_data['section[description]'],
            "is_admin" : 0,
            "enterprise_id" : enterprise_id,
            "created_at" : now,
            "updated_at" : now
        }

        sectionSerializer = serializers.SectionsSerializer(data = section)

        if sectionSerializer.is_valid():
            sectionSerializer.save()

            return redirect('/parameters/sections')
        
        return JsonResponse({'data': sectionSerializer.errors})

def editSection(request, section_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'}, 'sections'):
            return redirect('sections')

        section = models.Sections.objects.get(id = section_id)

        return render(request, 'sections/new.html', {'section': section})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_edit'}, 'sections'):
            return redirect('sections')

        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        now = UtilsCtrl.getTimeData()

        section = models.Sections.objects.get(id = section_id)
        section.name = post_data['section[name]']
        section.description = post_data['section[description]']
        section.updated_at = now
        section.save()

        return redirect('/parameters/sections')

def deleteSection(request, section_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_delete'}, 'sections'):
            return redirect('sections')

        section = models.Sections.objects.get(id = section_id)
        section.delete()

        return redirect('/parameters/sections')

def indexFamilies(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'}, 'families'):
            return redirect('dashboard')

        enterprise_id = request.session['enterpriseId']
        families = models.Families.objects.filter(enterprise_id = enterprise_id )

        return render(request, 'families/index.html', {'family_ctrl': 'active', 'parameters_ctrl': 'active', 'families': families})

def newFamily(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_create'}, 'families'):
            return redirect('families')

        enterprise_id = request.session['enterpriseId']
        sections = models.Sections.objects.filter(enterprise_id = enterprise_id )

        return render(request, 'families/new.html',{'sections': sections})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_create'}, 'families'):
            return redirect('families')

        enterprise_id = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        post_data = request.POST
        print(post_data)

        family = {
            "name" : post_data['family[name]'],
            "description" : post_data['family[description]'],
            "section" : post_data['family[section_id]'],
            "is_admin" : 0,
            "enterprise_id" : enterprise_id,
            "created_at" : now,
            "updated_at" : now
        }

        familySerializer = serializers.FamiliesSerializer(data = family)

        if familySerializer.is_valid():
            familySerializer.save()

            return redirect('/parameters/families')
        
        return JsonResponse({'data': familySerializer.errors})
    
def editFamily(request, family_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_edit'}, 'families'):
            return redirect('families')

        family = models.Families.objects.get(id = family_id)
        enterprise_id = request.session['enterpriseId']
        sections = models.Sections.objects.filter(enterprise_id = enterprise_id )

        return render(request, 'families/new.html', {'family': family,'sections': sections})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_access', 'on_edit'}, 'families'):
            return redirect('families')

        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        now = UtilsCtrl.getTimeData()

        family = models.Families.objects.get(id = family_id)
        family.name = post_data['family[name]']
        family.description = post_data['family[description]']
        family.section_id = post_data['family[section_id]']
        family.updated_at = now
        family.save()

        return redirect('/parameters/families')

def deleteFamily(request, family_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access', 'on_delete'}, 'families'):
            return redirect('families')

        family = models.Families.objects.get(id = family_id)
        family.delete()

        return redirect('/parameters/families')

def indexWarehouses(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_access'}, 'units'):
            return redirect('dashboard')

        enterprise_id = request.session['enterpriseId']
        warehouses = models.WareHouses.objects.filter(enterprise_id = enterprise_id )

        return render(request, 'warehouses/index.html', {'warehouse_ctrl': 'active', 'parameters_ctrl': 'active', 'warehouses': warehouses})

def newWarehouse(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        #if not getPermissions(request,{'on_access', 'on_create'}, 'warehouses'):
        #    return redirect('warehouses')

        return render(request, 'warehouses/new.html')
    
    if request.method == 'POST':

        #if not getPermissions(request,{'on_access', 'on_create'}, 'warehouses'):
        #    return redirect('warehouses')

        enterprise_id = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()
        post_data = request.POST

        warehouse = {
            "name" : post_data['warehouse[name]'],
            "desc" : post_data['warehouse[description]'],
            "enterprise" : enterprise_id,
            "created_at" : now,
            "updated_at" : now
        }

        warehouseSerializer = serializers.WarehousesSerializer(data = warehouse)

        if warehouseSerializer.is_valid():
            warehouseSerializer.save()

            return redirect('/parameters/warehouses')
        
        return JsonResponse({'data': warehouseSerializer.errors})

def editWarehouse(request, warehouse_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        #if not getPermissions(request,{'on_access', 'on_edit'}, 'warehouses'):
        #    return redirect('warehouses')

        warehouse = models.WareHouses.objects.get(id = warehouse_id)

        return render(request, 'warehouses/new.html', {'warehouse': warehouse})
    
    if request.method == 'POST':

        #if not getPermissions(request,{'on_access', 'on_edit'}, 'warehouses'):
        #    return redirect('warehouses')

        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        now = UtilsCtrl.getTimeData()

        warehouse= models.WareHouses.objects.get(id = warehouse_id)
        warehouse.name = post_data['warehouse[name]']
        warehouse.desc = post_data['warehouse[description]']
        warehouse.updated_at = now
        warehouse.save()

        return redirect('/parameters/warehouses')

def deleteWarehouse(request, warehouse_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        #if not getPermissions(request,{'on_access', 'on_delete'}, 'warehouses'):
        #    return redirect('units')

        stocks = models.Stocks.objects.filter(warehouse_id = warehouse_id)

        if len(stocks) == 0:
            warehouse = models.WareHouses.objects.get(id = warehouse_id)
            warehouse.delete()

        return redirect('/parameters/warehouses')