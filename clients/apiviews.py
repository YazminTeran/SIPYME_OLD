from api.controllers import ApiCtrl
from data import models, serializers
from authsipymes.controllers import AuthCtrl
from clients.controllers import ClientCtrl
from django.http import JsonResponse
from sipymes.settings import LEGAL_STATUS, TYPE_DOCUMENT
from utils.controllers import UtilsCtrl
from django.views.decorators.csrf import csrf_exempt

class ApiViews:

    @classmethod
    def get(cls, request):

        session_data = AuthCtrl.validate_jwt_token(request)

        if 'user_id' not in session_data:
            return JsonResponse(session_data, status=401, safe=True)

        if request.method == 'GET':
            enterprise_id = session_data['enterprise_id']
            get_data = request.GET
            data = ClientCtrl.getClients(enterprise_id, get_data)

            return JsonResponse(data, status=200)

    @classmethod
    def form_data(cls, request):

        session_data = AuthCtrl.validate_jwt_token(request)

        if 'user_id' not in session_data:
            return JsonResponse(session_data, status=401, safe=True)

        if request.method == 'GET':

            enterprise_id = session_data['enterprise_id']
            list_prices = models.ListPrices.objects.filter(enterprise_id = enterprise_id)
            list_prices_serializer = serializers.ListPricesSerializer(list_prices, many=True)
            pay_formats = models.PayFormats.objects.filter(enterprise_id = enterprise_id)
            pay_formats_serializer = serializers.PayFormatsSerializer(pay_formats, many = True)
            departments = models.Departments.objects.all().order_by('name')
            departments_serializer = serializers.DepartmentsSerializer(departments, many = True)
            tax_liabilities = models.TaxLiabilities.objects.all()
            tax_liabilities_serializer = serializers.TaxLiabilitiesSerializer(tax_liabilities, many=True)
            tax_obligations = models.TaxObligations.objects.all()
            tax_obligations_serializer = serializers.TaxObligationsSerializer(tax_obligations, many=True)

            response_data = {
                'document_types': TYPE_DOCUMENT, 
                'list_prices': list_prices_serializer.data,
                'pay_formats':pay_formats_serializer.data,
                'departments': departments_serializer.data, 
                'tax_liabilities': tax_liabilities_serializer.data, 
                'tax_obligations': tax_obligations_serializer.data
            }

            return JsonResponse(response_data, status=200)

    @classmethod
    @csrf_exempt
    def new(cls, request):

        methods_available = ['POST', 'OPTIONS']

        if request.method not in methods_available:
            return JsonResponse({'code': 'method_not_allowed', 'message': 'El método solicitado no esta disponible para este recurso.'}, status=405)

        session_data = AuthCtrl.validate_jwt_token(request)

        if 'user_id' not in session_data:
            return JsonResponse(session_data, status=401, safe=True)

        if request.method == 'POST':

            post_data = request.POST if request.POST != {} else ApiCtrl.getJsonPostData(request)
            enterprise_id = session_data['enterprise_id']
            now = UtilsCtrl.getTimeData()

            available_post_keys = {
                'client_first_name':'Primer nombre del cliente (str)',
                'client_name_2':'Segundo nombre del cliente (str)',
                'client_last_name':'Primer apellido del cliente (str)',
                'client_last_2':'Segundo apellido del cliente(str)',
                'client_type_doc':'Id para el tipo de documento (int)',
                'client_number_doc':'Número de documento (int)',
                'client_verification_digit':'Dígito de verificación para el documento (int)',
                'client_phone_1':'Número de teléfono (str)',
                'client_phone_2':'Segundo número de teléfono (str)',
                'client_cellphone':'Número de celular (str)',
                'client_email':'Dirección de correo electrónico (str)',
                'client_business_name':'Razón Social(str)',
                'client_trade_name':'Nombre comercial (str)',
                'client_observation':'Observaciones (str)',
                'client_city_id':'Id de la ciudad (int)',
                'client_list_price_id':'Id lista de precios (int)',
                'client_pay_format_id':'Id forma de pago (int)',
                'client_credit_coupe':'Cupo de crédito (float)',
                'client_webpage':'Url webpage (str)',
                'client_twitter':'Url twitter (str)',
                'client_facebook':'Url facebook (str)',
                'client_address':'Dirección (str)',
                'client_is_provider':'Es proveedor? (bool)',
                'client_is_available':'Esta disponible? (bool)',
                'client_legal_status':'Id de personeria (int)',
                'client_tax_liability_id':'Id de responsabilidad tributaria (int)',
                'client_tax_obligations':'Lista de Ids de obligaciones tributarias (list<int>)',
            }

            if post_data == {}:
                return JsonResponse(
                    {
                        'code': 'missing_params', 
                        'message': 'Debes enviar los parametros en el body de la solicitud',
                        'parametros_permitidos': available_post_keys
                    },
                    status=400
                )
                
            required_post_keys = {}

            required_post_keys = {
                'client_legal_status':'Id de personeria (int)',
                'client_type_doc':'Id para el tipo de documento (int)',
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

            if post_data['client_type_doc'] == 4:

                required_post_keys = {
                    'client_number_doc':'Número de documento (int)',
                    'client_verification_digit':'Dígito de verificación para el documento (int)',
                    'client_business_name':'Razón Social(str)',
                    'client_city_id':'Id de la ciudad (int)',
                    'client_email':'Dirección de correo electrónico (str)',
                    'client_tax_liability_id':'Id de responsabilidad tributaria (int)',
                }

            else:

                required_post_keys = {
                    'client_number_doc':'Número de documento (int)',
                    'client_first_name':'Primer nombre del cliente (str)',
                    'client_last_name':'Primer apellido del cliente (str)',
                    'client_city_id':'Id de la ciudad (int)',
                    'client_email':'Dirección de correo electrónico (str)',
                    'client_tax_liability_id':'Id de responsabilidad tributaria (int)',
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

            # ********* DATA FORM VALIDATE ********

            # Validating if document number exists

            client_validate = models.ThirdParties.objects.filter(number_doc = post_data['client_number_doc'], enterprise_id = enterprise_id).first()

            if client_validate != None:
                return JsonResponse({'code': 'duplicated_document', 'message': 'El número de documento ya se encuentra registrado'}, status=409)
            
            # Validating if email exists

            client_validate = models.ThirdParties.objects.filter(email = post_data['client_email'], enterprise_id = enterprise_id).first()

            if client_validate != None:
                return JsonResponse({'code': 'duplicated_email', 'message': 'El email ya se encuentra registrado'}, status=409)

            # New client registry

            client_type = 'Client/Provider' if post_data.get('client_is_provider', False) == True else 'Client'

            client = models.ThirdParties.objects.create(
                first_name = post_data.get('client_first_name', ''),
                name_2 = post_data.get('client_name_2', ''),
                last_name = post_data.get('client_last_name', ''),
                last_2 = post_data.get('client_last_2', ''),
                type_doc = post_data.get('client_type_doc', None),
                number_doc= post_data.get('client_number_doc', ''),
                verification_digit = post_data.get('client_verification_digit', ''),
                phone_1 = post_data.get('client_phone_1', ''),
                phone_2 = post_data.get('client_phone_2', ''),
                cellphone = post_data.get('client_cellphone', ''),
                email = post_data.get('client_email',''),
                business_name = post_data.get('client_business_name', ''),
                trade_name = post_data.get('client_trade_name', f"{post_data.get('client_first_name','')} {post_data.get('client_last_name', '')}"),
                observation = post_data.get('client_observation', ''),
                city_id = post_data.get('client_city_id', None),
                list_price_id = post_data.get('client_list_price_id', None),
                pay_format_id = post_data.get('client_pay_format_id', None),
                credit_coupe = post_data.get('client_credit_coupe', 0),
                webpage = post_data.get('client_webpage', ''),
                twitter = post_data.get('client_twitter', ''),
                facebook = post_data.get('client_facebook', ''),
                address = post_data.get('client_address', ''),
                enterprise_id = enterprise_id,
                created_at = now,
                updated_at = now,
                type = client_type,
                is_available = post_data.get('client_is_available', False),
                legal_status = post_data.get('client_legal_status', 1),
                tax_liability_id = post_data.get('client_tax_liability_id', None),
            )
            
            if 'client_tax_obligations' in post_data:
                tax_obligations = post_data.get('client_tax_obligations',[])
                client.tax_obligations.add(*tax_obligations)
                client.save()

            return JsonResponse({'message': 'Cliente creado con exito', 'redirect_to': '/clients'}, status=200)

    @classmethod
    @csrf_exempt
    def edit(cls, request,client_id):
    
        methods_available = ['GET','POST','OPTIONS']

        if request.method not in methods_available:
            return JsonResponse({'code': 'method_not_allowed', 'message': 'El método solicitado no esta disponible para este recurso.'}, status=405)

        session_data = AuthCtrl.validate_jwt_token(request)

        if 'user_id' not in session_data:
            return JsonResponse(session_data, status=401, safe=True)
    
        if request.method == 'GET':

            enterprise_id = session_data['enterprise_id']
            client = models.ThirdParties.objects.filter(id = client_id, enterprise_id = enterprise_id).first()
            
            if client:
                client_serializer = serializers.ThirdPartiesSerializer(client)    
                department = client.city.department.id 

                client_data = client_serializer.data

                client_data.update({
                    'department': department
                })

                return JsonResponse( { 'client':client_data }, status = 200)

            return JsonResponse({'code': 'invalid_data', 'message': 'Id de cliente no encontrado'}, status=400)

        if request.method == 'POST':

            post_data = request.POST if request.POST != {} else ApiCtrl.getJsonPostData(request)
            enterprise_id = session_data['enterprise_id']
            now = UtilsCtrl.getTimeData()

            available_post_keys = {
                'client_first_name':'Primer nombre del cliente (str)',
                'client_name_2':'Segundo nombre del cliente (str)',
                'client_last_name':'Primer apellido del cliente (str)',
                'client_last_2':'Segundo apellido del cliente(str)',
                'client_type_doc':'Id para el tipo de documento (int)',
                'client_number_doc':'Número de documento (int)',
                'client_verification_digit':'Dígito de verificación para el documento (int)',
                'client_phone_1':'Número de teléfono (str)',
                'client_phone_2':'Segundo número de teléfono (str)',
                'client_cellphone':'Número de celular (str)',
                'client_email':'Dirección de correo electrónico (str)',
                'client_business_name':'Razón Social(str)',
                'client_trade_name':'Nombre comercial (str)',
                'client_observation':'Observaciones (str)',
                'client_city_id':'Id de la ciudad (int)',
                'client_list_price_id':'Id lista de precios (int)',
                'client_pay_format_id':'Id forma de pago (int)',
                'client_credit_coupe':'Cupo de crédito (float)',
                'client_webpage':'Url webpage (str)',
                'client_twitter':'Url twitter (str)',
                'client_facebook':'Url facebook (str)',
                'client_address':'Dirección (str)',
                'client_is_provider':'Es proveedor? (bool)',
                'client_is_available':'Esta disponible? (bool)',
                'client_legal_status':'Id de personeria (int)',
                'client_tax_liability_id':'Id de responsabilidad tributaria (int)',
                'client_tax_obligations':'Lista de Ids de obligaciones tributarias (list<int>)',
            }

            if post_data == {}:
                return JsonResponse(
                    {
                        'code': 'missing_params', 
                        'message': 'Debes enviar los parametros en el body de la solicitud',
                        'parametros_permitidos': available_post_keys
                    },
                    status=400
                )
                
            required_post_keys = {}

            required_post_keys = {
                'client_legal_status':'Id de personeria (int)',
                'client_type_doc':'Id para el tipo de documento (int)',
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

            if post_data['client_type_doc'] == 4:

                required_post_keys = {
                    'client_number_doc':'Número de documento (int)',
                    'client_verification_digit':'Dígito de verificación para el documento (int)',
                    'client_business_name':'Razón Social(str)',
                    'client_city_id':'Id de la ciudad (int)',
                    'client_email':'Dirección de correo electrónico (str)',
                    'client_tax_liability_id':'Id de responsabilidad tributaria (int)',
                }

            else:

                required_post_keys = {
                    'client_number_doc':'Número de documento (int)',
                    'client_first_name':'Primer nombre del cliente (str)',
                    'client_last_name':'Primer apellido del cliente (str)',
                    'client_city_id':'Id de la ciudad (int)',
                    'client_email':'Dirección de correo electrónico (str)',
                    'client_tax_liability_id':'Id de responsabilidad tributaria (int)',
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

            # ********* DATA FORM VALIDATE ********

            # Validating if document number exists

            client_validate = models.ThirdParties.objects.filter(number_doc = post_data['client_number_doc'], enterprise_id = enterprise_id).first()

            if client_validate != None and client_validate.id != int(client_id):
                return JsonResponse({'code': 'duplicated_document', 'message': 'El número de documento ya se encuentra registrado'}, status=409)
            
            # Validating if email exists

            client_validate = models.ThirdParties.objects.filter(email = post_data['client_email'], enterprise_id = enterprise_id).first()

            if client_validate != None and client_validate.id != int(client_id):
                return JsonResponse({'code': 'duplicated_email', 'message': 'El email ya se encuentra registrado'}, status=409)

            # New client registry

            client_type = 'Client/Provider' if post_data.get('client_is_provider', False) == True else 'Client'

            client = models.ThirdParties.objects.filter(id = client_id, enterprise_id = enterprise_id).first()

            if client:
                client.first_name = post_data.get('client_first_name', '')
                client.name_2 = post_data.get('client_name_2', '')
                client.last_name = post_data.get('client_last_name', '')
                client.last_2 = post_data.get('client_last_2', '')
                client.type_doc = post_data.get('client_type_doc', None)
                client.number_doc= post_data.get('client_number_doc', '')
                client.verification_digit = post_data.get('client_verification_digit', '')
                client.phone_1 = post_data.get('client_phone_1', '')
                client.phone_2 = post_data.get('client_phone_2', '')
                client.cellphone = post_data.get('client_cellphone', '')
                client.email = post_data.get('client_email','')
                client.business_name = post_data.get('client_business_name', '')
                client.trade_name = post_data.get('client_trade_name', f"{post_data.get('client_first_name','')} {post_data.get('client_last_name', '')}")
                client.observation = post_data.get('client_observation', '')
                client.city_id = post_data.get('client_city_id', None)
                client.list_price_id = post_data.get('client_list_price_id', None)
                client.pay_format_id = post_data.get('client_pay_format_id', None)
                client.credit_coupe = post_data.get('client_credit_coupe', 0)
                client.webpage = post_data.get('client_webpage', '')
                client.twitter = post_data.get('client_twitter', '')
                client.facebook = post_data.get('client_facebook', '')
                client.address = post_data.get('client_address', '')
                client.enterprise_id = enterprise_id
                client.created_at = now
                client.updated_at = now
                client.type = client_type
                client.is_available = post_data.get('client_is_available', False)
                client.legal_status = post_data.get('client_legal_status', 1)
                client.tax_liability_id = post_data.get('client_tax_liability_id', None)
                
                if 'client_tax_obligations' in post_data:
                    client.tax_obligations.clear()
                    tax_obligations = post_data.get('client_tax_obligations',[])
                    client.tax_obligations.add(*tax_obligations)

                client.save()

                return JsonResponse({'message': 'Cliente actualizado con exito', 'redirect_to': '/clients'}, status=200)

            return JsonResponse({'code': 'invalid_data', 'message': 'Id de cliente no encontrado'}, status=400)

    @classmethod
    def get_client(cls, request, client_id):

        methods_available = ['GET','OPTIONS']

        if request.method not in methods_available:
            return JsonResponse({'code': 'method_not_allowed', 'message': 'El método solicitado no esta disponible para este recurso.'}, status=405)

        session_data = AuthCtrl.validate_jwt_token(request)

        if 'user_id' not in session_data:
            return JsonResponse(session_data, status=401, safe=True)

        if request.method == 'GET':

            enterprise_id = session_data['enterprise_id']
            client = models.ThirdParties.objects.filter(id = client_id, enterprise_id = enterprise_id).first()

            if client:

                client_serializer = serializers.ThirdPartiesSerializer(client)
                client_data = client_serializer.data
                
                tax_obligation_ids = client.tax_obligations.all()
                tax_obligations = models.TaxObligations.objects.filter(id__in=tax_obligation_ids)
                tax_obligation_names = [tax_obligation.name for tax_obligation in tax_obligations]

                client_data.update({
                    'type_doc': UtilsCtrl.find_document_type_by_id(client.type_doc, TYPE_DOCUMENT),
                    'legal_status': LEGAL_STATUS[client.legal_status],
                    "city": client.city.name,
                    "department": client.city.department.name,
                    "list_price": client.list_price.name,
                    "pay_format": client.pay_format.name,
                    "tax_liability": client.tax_liability.name,
                    "tax_obligations": tax_obligation_names
                })

                return JsonResponse({'client': client_data}, status=200)

            return JsonResponse({'code': 'invalid_data', 'message': 'Id de cliente no encontrado'}, status=400)

