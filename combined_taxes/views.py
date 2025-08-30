from django.shortcuts import render,redirect
from data import models, serializers 
from django.http import HttpResponse, JsonResponse 
import json
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime
from utils.controllers import UtilsCtrl

@csrf_exempt
def newCombinedTax(request):

    if request.method == 'GET':
        enterprise_id = request.session['enterpriseId']
        taxes = models.Taxes.objects.filter(enterprise_id = enterprise_id)
        taxesSerializer = serializers.TaxesSerializer(taxes , many = True)
        taxesData = [] 
        for tax in taxesSerializer.data:
            tax.update({'json': json.dumps(tax)})
            taxesData.append(tax)

        return render(request, 'combined_taxes/new.html', {'taxes': taxesData})
    
    if request.method == 'POST':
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
    
