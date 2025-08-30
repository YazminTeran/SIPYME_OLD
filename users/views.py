from django.shortcuts import render, redirect
from data import models, serializers
from django.http import HttpResponse, JsonResponse
from rest_framework.parsers import JSONParser
from datetime import datetime
from utils.controllers import UtilsCtrl
from users.controllers import UsersCtrl

def getPermissions(request,permissionsList,moduleCode = 'usersMódule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

def index(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    enterprise_id = request.session['enterpriseId']
    users = models.User.objects.filter(enterprise_id = enterprise_id)

    return render(request,'users/index.html',{'users_ctrl': 'active', 'users': users})

def create(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('users')

        post_data = request.POST
        enterprise_id = request.session['enterpriseId']
        user = models.User()
        user.name = post_data['user[name]']
        user.last_name = post_data['user[last_name]']
        user.email = post_data['user[email]'] 
        user.rol_id = post_data['user[rol_id]']
        user.set_password(post_data['user[password]'])
        user.enterprise_id = enterprise_id
        user.created_at = UtilsCtrl.getTimeData()
        user.updated_at = UtilsCtrl.getTimeData()
        user.save()
        userSerializer = serializers.UsersSerializer(user)

        rols = models.Rols.objects.filter(name = 'seller',enterprise_id = enterprise_id)
        rolsSerializer = serializers.RolsSerializer(rols, many=True) 
        rolSeller = rolsSerializer.data[0]
        sellers = models.User.objects.filter(rol_id = rolSeller['id'],enterprise_id = enterprise_id)
        sellersSerializer = serializers.UsersSerializer(sellers, many = True)

        return JsonResponse({'state': 'created', 'users': sellersSerializer.data, 'user_created':userSerializer.data})

def editUser(request,user_id):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_edit'}):
            return redirect('users')

        enterprise_id = request.session['enterpriseId']
        user = models.User.objects.get(id = user_id)
        rols = models.Rols.objects.filter(enterprise_id = enterprise_id)

        return render(request,'users/new.html', {'user': user, 'rols': rols})
    
    if request.method == 'POST':

        if not getPermissions(request,{'on_edit'}):
            return redirect('users')

        now = UtilsCtrl.getTimeData()
        post_data = request.POST
        user = models.User.objects.get(id = user_id)

        if '@sipreserve.com' not in user.email:
            user.name = post_data["user[name]"] 
            user.last_name = post_data["user[last_name]"]
            user.email = post_data["user[email]"]
            user.rol = models.Rols.objects.get(id = post_data["user[rol_id]"])
            user.updated_at = now
            user.save()
        
        return redirect('/users')

def newUser(request):

    if not getPermissions(request,{'on_access'}):
        return redirect('dashboard')

    if request.method == 'GET':

        if not getPermissions(request,{'on_create'}):
            return redirect('users')

        enterprise_id = request.session['enterpriseId']
        rols = models.Rols.objects.filter(enterprise_id = enterprise_id)

        return render(request,'users/new.html', {'rols': rols, 'user':None})

    if request.method == 'POST':

        if not getPermissions(request,{'on_create'}):
            return redirect('users')

        post_data = request.POST
        enterprise_id = request.session['enterpriseId']
        now = UtilsCtrl.getTimeData()

        enterpriseMembership = models.EnterpriseMembership.objects.filter(enterprise_id = enterprise_id).first()

        allowedUsers = models.User.objects.filter(enterprise_id = enterprise_id).exclude(name='Vendedor', last_name='General')

        if enterpriseMembership and len(allowedUsers) < enterpriseMembership.membership_plan.allowed_users:
        
            try:
                user = models.User()
                user.name = post_data['user[name]']
                user.last_name = post_data['user[last_name]']
                user.email = post_data['user[email]']
                user.rol_id = post_data['user[rol_id]']
                user.set_password(post_data['user[password]'])
                user.enterprise_id = enterprise_id
                user.created_at = UtilsCtrl.getTimeData()
                user.updated_at = UtilsCtrl.getTimeData()

                user.save()
                return redirect('/users')
            except Exception as e:
                return JsonResponse({'status': 'error', 'message': str(e)})

        return JsonResponse({'status': 'error', 'message': 'Has alcanzado el limite de usuarios para tu plan'})
