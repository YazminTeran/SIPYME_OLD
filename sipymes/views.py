from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
from mailing.controllers import MailingCtrl
from rest_framework.parsers import JSONParser
from rest_framework.views import APIView
from data import models
from data import serializers
from datetime import datetime
from enterprises.controller import EnterpriseController
from utils.controllers import UtilsCtrl
from django.contrib.auth import login, authenticate, logout
from django.http import HttpResponse, JsonResponse
import random


class api (APIView):

    def index (request):

        if 'enterpriseId' in request.session:
            return redirect('/dashboard')

        if 'remember_me' in request.session:
            if request.session['remember_me'] == 1:
                user = models.Users.objects.get(id = request.session['userId'])
                userSerializer = serializers.UsersSerializer(user)
                request.session['userId'] = userSerializer.data['id']
                request.session['enterpriseId'] = userSerializer.data['enterprise_id']

                return render(request,'dashboard/index.html',{'data': userSerializer.data, 'dashboard_ctrl': 'active'})

        return render(request,'users/sessions/new.html')

    def signUp (request):
        return render(request, 'users/registrations/new.html')

    def signIn (request):

        if request.method == 'POST':
            post_data = request.POST
            print(post_data['user[remember_me]'])
            #user = models.Users.objects.filter(email = post_data['user[email]'],encrypted_password=post_data['user[password]'] )
            user = authenticate(username=post_data['user[email]'],password=post_data['user[password]'])

            if user != None:
                userData = models.User.objects.filter(email = user).first()
                request.session['userId'] = userData.id
                request.session['enterpriseId'] = userData.enterprise_id
                request.session['remember_me'] = int(post_data['user[remember_me]'])
                userSerializer = serializers.UsersSerializer(userData)

                return render(request,'dashboard/index.html',{'data': userSerializer.data, 'dashboard_ctrl': 'active'})

            return render(request,'users/sessions/new.html',{'error': 'true'})

    def newUser (request):

        if request.method == 'POST':
            postData = request.POST
            step = request.GET['step']

            # User Validations Registry Step 1

            errorList = ''

            if step == '1':

                if postData['user[email]'] != '' and postData['user[last_name]'] != '' and postData['user[name]'] != ''  and postData['user[last_name]'] != '' and postData['user[password]'] != '' and postData['user[password_confirmation]'] != '' and postData['user[phone]'] != '':
                    pass
                else:
                    errorList += '<li>Todos los campos son obligatorios</li>'

                userExists = models.User.objects.filter(email = postData['user[email]']).first()

                if userExists:
                    errorList += '<li>El correo electrónico ya se encuentra registrado por favor inicie sessión</li>'
                if postData['user[password]'] != postData['user[password_confirmation]']:
                    errorList += '<li>Las Contraseñas no coinciden</li>'

                if errorList != '':
                    return JsonResponse({'status': 'error', 'message': errorList})
                else:
                    return JsonResponse({'status': 'success'})

            if step == '2':

                if postData["enterprise[type]"] == "legal_person":

                    if postData['enterprise[type]'] != '' and postData['enterprise[name]'] != '' and postData['enterprise[number_id]'] != '':
                        pass
                    else:
                        errorList += '<li>Todos los campos son obligatorios</li>'

                    enterpriseExists = models.Enterprises.objects.filter(name = postData['enterprise[name]']).first()

                    if enterpriseExists:
                        errorList += '<li>El nombre de empresa se encuentra registrado.</li>'

                    enterpriseExists = models.Enterprises.objects.filter(number_doc = postData['enterprise[number_id]']).first()

                    if enterpriseExists:
                        errorList += '<li>El documento de empresa se encuentra registrado.</li>'

                if postData["enterprise[type]"] == "natural_person":

                    if postData['enterprise[type]'] != '' and postData['enterprise[number_id]'] != '':
                        pass
                    else:
                        errorList += '<li>Todos los campos son obligatorios</li>'

                    enterpriseExists = models.Enterprises.objects.filter(number_doc = postData['enterprise[number_id]']).first()

                    if enterpriseExists:
                        errorList += '<li>El documento ingresado se encuentra registrado.</li>'

                if errorList != '':
                    return JsonResponse({'status': 'error', 'message': errorList})
                else:
                    code = random.randint(1000, 9999)
                    mail = postData['user[email]']
                    MailingCtrl.sendValidationCode(mail, code)

                    return JsonResponse({'status': 'success', 'data': { 'code': code }, 'message': f'Hemos enviado el código al correo {mail}' })

            if step == '3':

                now = UtilsCtrl.getTimeData()

                enterprise = models.Enterprises.objects.create(
                    name = postData['enterprise[name]'] if postData['enterprise[type]'] == 'legal_person' else f"{postData['user[name]']} {postData['user[last_name]']}" ,
                    number_doc = postData['enterprise[number_id]'],
                    created_at = now,
                    updated_at = now
                )

                EnterpriseController.defaultValues(enterprise.id)
                #EnterpriseController.createPucAccount(enterprise.id)
                EnterpriseController.insertPucAccounts(enterprise.id)
                EnterpriseController.createGroupAccounts(enterprise.id)
                admin = models.Rols.objects.filter(name = 'admin', enterprise_id = enterprise.id).first()

                newUser = models.User.objects._create_user(
                    email = postData['user[email]'],
                    password = postData['user[password]'],
                    name = 'Administrador',
                    enterprise_id = enterprise.id,
                    rol_id = admin.id,
                    created_at = now,
                    updated_at = now
                )

                request.session['userId'] = newUser.id
                request.session['enterpriseId'] = newUser.enterprise_id
                request.session['rolId'] = newUser.rol_id

                return JsonResponse({'status': 'success', 'message': 'Empresa creada con exito', 'redirect_to': '/dashboard'})

            return  JsonResponse({'status': 'error', 'message': 'Algo a fallado con el proceso de creación de usuario por favor intente nuevamente'})

    def signOut(request):

        if request.method == 'GET':
            request.session['remember_me'] = 0

            return redirect('/')

    def openUrls(request, urlTitle):

        if request.method == 'GET':

            if urlTitle == 'getbills':
                bills = models.Bills.objects.all()
                billsSerializer = serializers.BillsSerializer(bills, many = True)

                return JsonResponse({'status': 'success', 'data': billsSerializer.data})

            if urlTitle == 'getthirds':
                thirds = models.ThirdParties.objects.all()
                thirdsSerializer = serializers.ThirdPartiesSerializer(thirds, many = True)

                return JsonResponse({'status': 'success', 'data': thirdsSerializer.data})

            return JsonResponse({'status': 'error', 'message': 'No existe la ruta solicitada'})

    def options(request):
        response = HttpResponse()
        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type, X-CSRFToken'
        return response
