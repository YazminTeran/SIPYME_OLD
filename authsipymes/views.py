from authsipymes.controllers import AuthCtrl
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate
from django.http import JsonResponse
from django.middleware.csrf import get_token
from mailing.controllers import MailingCtrl
from data import models
from data import serializers
from api.controllers import ApiCtrl
from enterprises.controller import EnterpriseController
from utils.controllers import UtilsCtrl
from sipymes.settings import TYPE_DOCUMENT
import random

@csrf_exempt
def signIn (request):

    """
    def: User login endpoint

    method: POST

    parameters:
        json:
            'user_email': 'User email (str)',
            'user_password': 'User password (str)',
            'user_remember_me': 'Remember session in browser (int 0 False / 1 True) (optional)'

    returns:
        JsonResponse: parameters validations
    """

    if request.method == 'POST':
        # ******* Post data valdiations ********
        post_data =  request.POST if request.POST != {} else ApiCtrl.getJsonPostData(request)

        required_post_keys = {
            'user_email': 'Email de usuario (str)',
            'user_password': 'Contraseña de usuario (str)',
        }

        not_keys = ApiCtrl.postDataRequiredParams(post_data, required_post_keys)

        if not_keys != {}:
            return JsonResponse(
                {
                    'code': 'missing_params',
                    'message': 'Parametros requeridos',
                    'missing_params': not_keys,
                },
                status = 400
            )

        # *** END ***
        
        # ******** Authentication *********
        
        user = authenticate(username=post_data['user_email'],password=post_data['user_password'])

        if user != None:
            user_model = models.User.objects.filter(email = user).first()
            user_id = user_model.id
            auth_token = AuthCtrl.generate_jwt_token(user_id)
            csrf_token = get_token(request)

            user_model = models.User.objects.filter(email = user).first()

            user_data = {
                "id": user_model.id,
                "last_login": user_model.last_login,
                "email": user_model.email,
                "name": user_model.name,
                "last_name": user_model.last_name,
                "is_active": user_model.is_active,
                "created_at": user_model.created_at,
                "updated_at": user_model.updated_at,
                "rol": user_model.rol.id,
                "enterprise": user_model.enterprise.id,
            } 

            return JsonResponse(
                {
                    'user': user_data, 
                    'X-CSRFToken': csrf_token,
                    'auth-token': auth_token
                },
                status = 200
            )

        # *** END ***

        return JsonResponse(
            {
                'message': 'Datos incorrectos.',
                'code': 'incorrect_data'
            },
            status = 400
        )

@csrf_exempt
def signUp(request):

    if request.method == 'POST':
        post_data =  request.POST if request.POST != {} else ApiCtrl.getJsonPostData(request)
        step = request.GET['step'] if 'step' in request.GET else None

        if step == None:
            return JsonResponse(
                {
                    'code': 'missing_params',
                    'message':'Debe ingresar el step en la cabecera url de la petición. (1 / 2 / 3)',
                },
                status = 400
            )

        # User Validations Registry Step 1
        
        error_list = []

        if step == '1':

            required_post_keys = {
                'user_email': 'Email de usuario (str)',
                'user_name': 'Nombres de usuario (str)',
                'user_last_name': 'Apellidos de usuario (str)',
                'user_password': 'Contraseña de usuario (str)',
                'user_password_confirmation': 'Confirmación de contraseña (str)',
                'user_phone': 'Número de teléfono (str)',
                'enterprise_name': 'Nombre de la empresa (str)',
            }

            print(post_data)

            not_keys = ApiCtrl.postDataRequiredParams(post_data, required_post_keys)

            if not_keys != {}:
                return JsonResponse(
                    {
                        'code': 'missing_params',
                        'message': 'Parametros requeridos.',
                        'missing_params': not_keys
                    },
                    status = 400
                )

            user_exists = models.User.objects.filter(email = post_data['user_email']).first()

            if user_exists:
                error_list.append('El correo ingresado se encuentra registrado, por favor inicie sesión')

            if post_data['user_password'] != post_data['user_password_confirmation']:
                error_list.append('Las Contraseñas no coinciden')

            enterprise_exists = models.Enterprises.objects.filter(name = post_data['enterprise_name']).first()

            if enterprise_exists:
                error_list.append('El nombre de empresa se encuentra registrado.')

            if len(error_list) > 0:
                return JsonResponse(
                    {
                        'message': 'Error en validación de parametros.',
                        'code': 'params_validation',
                        'error': error_list
                    },
                    status = 400
                )
            else:
                code = random.randint(1000, 9999)
                mail = post_data['user_email']
                MailingCtrl.sendValidationCode(mail, code)

                return JsonResponse(
                    {
                        'status': 'success',
                        'data': { 'code': code }, 
                        'message': f'Hemos enviado el código al correo {code}' 
                    },
                    status = 200
                )

        if step == '2':

            required_post_keys = {
                'user_email': 'Email de usuario (str)',
                'user_name': 'Nombres de usuario (str)',
                'user_last_name': 'Apellidos de usuario (str)',
                'user_password': 'Contraseña de usuario (str)',
                'user_password_confirmation': 'Confirmación de contraseña (str)',
                'user_phone': 'Número de teléfono (str)',
                'enterprise_name': 'Nombre de la empresa (str)',
            }

            not_keys = ApiCtrl.postDataRequiredParams(post_data, required_post_keys)

            if not_keys != {}:
                return JsonResponse(
                    {
                        'code': 'missing_params',
                        'message': 'Parametros requeridos.',
                        'missing_params': not_keys
                    },
                    status = 400
                )

            try:

                now = UtilsCtrl.getTimeData()

                name = post_data['enterprise_name'] if post_data['enterprise_name'] != '' else f"{post_data['user_name']} {post_data['user_last_name]']}",

                enterprise = models.Enterprises.objects.create(
                    name = name,
                    created_at = now,
                    updated_at = now
                )

                EnterpriseController.defaultValues(enterprise.id)
                EnterpriseController.insertPucAccounts(enterprise.id)
                admin = models.Rols.objects.filter(name = 'admin', enterprise_id = enterprise.id).first()

                new_user = models.User.objects._create_user(
                    email = post_data['user_email'],
                    password = post_data['user_password'],
                    name = 'Administrador',
                    enterprise_id = enterprise.id,
                    rol_id = admin.id,
                    created_at = now,
                    updated_at = now
                )

                auth_token = AuthCtrl.generate_jwt_token(new_user.id)

                csrf_token = get_token(request)

                user_data = {
                    "id": new_user.id,
                    "last_login": new_user.last_login,
                    "email": new_user.email,
                    "name": new_user.name,
                    "last_name": new_user.last_name,
                    "is_active": new_user.is_active,
                    "created_at": new_user.created_at,
                    "updated_at": new_user.updated_at,
                    "rol": new_user.rol.id,
                    "enterprise": new_user.enterprise.id,
                } 

                return JsonResponse(
                    {
                        'message': 'Empresa creada con exito', 
                        'redirect_to': '/dashboard',
                        'user': user_data,
                        'X-CSRFToken': csrf_token,
                        'auth-token': auth_token
                    },
                    status = 201
                )

            except Exception as e:
                pass

        return  JsonResponse(
            {
                'code':'error',
                'message': 'Algo a fallado con el proceso de creación de usuario por favor intente nuevamente.'
            },
            status = 400
        )

def signOut(request):
    
    """
    def: Endpoint to logout the user and terminate the session.
    method: GET

    Returns:
        JsonResponse: A JSON response indicating a successful logout and redirection.

    Remarks:
        This endpoint removes the 'userId', 'enterpriseId', and 'remember_me' keys from the session,
        effectively terminating the user's session. It returns a JSON response with a success message
        and a redirection URL to the homepage ('/').
    """

    if request.method == 'GET':
        del request.session['userId']
        del request.session['enterpriseId']
        del request.session['remember_me']

        return JsonResponse(
            {
                'message': 'Sesión cerrada con exito', 
                'redirect_to': '/'
            },
            status = 200
        )

@csrf_exempt
def resetPassword(request, token):

    if request.method == 'POST':

        post_data = request.POST if request.POST != {} else ApiCtrl.getJsonPostData(request)
        now = UtilsCtrl.getTimeData()

        required_post_keys = {
            'password': 'Contraseña de usuario (str)',
            'confirm_password': 'Confirmación de contraseña de usuario (str)',
        }

        not_keys = ApiCtrl.postDataRequiredParams(post_data, required_post_keys)

        if not_keys != {}:
            return JsonResponse(
                {
                    'code': 'missing_params',
                    'message': 'Parametros requeridos',
                    'missing_params': not_keys,
                },
                status = 400
            )

        password = post_data['password']
        user = models.User.objects.filter(reset_password = token).first()

        if user:
            user.set_password(password)
            user.reset_password = None
            user.updated_at = now
            user.save()

            return JsonResponse(
                {
                    'message': 'Contraseña actualizada con exito'
                },
                status = 200
            )

        else:
            return JsonResponse(
                {
                    'code': 'invalid_data',
                    'message': 'No se encuentra una solicitud de restablecimiento para el token enviado.'
                },
                status = 400
            )

@csrf_exempt
def resetPasswordRequest(request):

    if request.method == 'GET':

        email = ''
        now = UtilsCtrl.getTimeData()

        if 'email' in request.GET:
            email = request.GET['email']
        else:
            return JsonResponse(
                    {
                        'code': 'missing_params',
                        'message': 'Parametros requeridos',
                        'missing_params': {
                            'email': 'Email del usuario (str)',
                        },
                    },
                    status = 400
                )

        user = models.User.objects.filter(email = email).first()

        if user:

            clave = ApiCtrl.generateKey(16)
            user.reset_password = clave
            user.updated_at = now
            user.save()

            ApiCtrl.sendResetPassword(email, clave)

            return JsonResponse(
                {
                    'message': 'Hemos enviado un correo electronico con las instrucciones para el restablecimiento de la contraseña',
                },
                status = 200
            )

        else:
            return JsonResponse(
                {
                    'code': 'invalid_data',
                    'message': 'usuario no encontrado',
                },
                status = 400
            )
