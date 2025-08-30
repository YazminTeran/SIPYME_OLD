from django.shortcuts import render,redirect
from data import models, serializers
from django.http import HttpResponse, JsonResponse
import json
from datetime import datetime
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl

def getPermissions(request,permissionsList,moduleCode = 'retentionsModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def indexRetention(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':
        enterprise_id = request.session['enterpriseId']
        retentions = models.Retentions.objects.filter(enterprise_id = enterprise_id)

        return render(request, 'retention/index.html', {'retentions': retentions, 'rete_ctrl': 'active'})

def newRetention(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_create'}):
            return redirect('retentionsModule')
        
        return render(request,'retention/new.html')
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('retentionsModule')

        enterprise_id = request.session['enterpriseId']
        post_data = request.POST
        now = UtilsCtrl.getTimeData()
        retention = {
            "name" : post_data["retention[name]"], 
            "short_name" : post_data["retention[short_name]"], 
            "percentage" : post_data["retention[percentage]"],
            "description" : post_data["retention[description]"],
            "retention_type" : post_data["retention[retention_type]"],
            "enterprise_id" : enterprise_id,
            "created_at" : now,
            "updated_at" : now
        }

        retentionSerializer = serializers.RetentionsSerializer(data = retention)

        if retentionSerializer.is_valid():
            retentionSerializer.save()

            return redirect('/retentions')

        return JsonResponse({'data': retentionSerializer.errors})
