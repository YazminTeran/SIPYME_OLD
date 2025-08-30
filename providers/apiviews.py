from api.controllers import ApiCtrl
from authsipymes.controllers import AuthCtrl
from data import models, serializers
from providers.controllers import ProviderCtrl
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
            data = ProviderCtrl.getProviders(enterprise_id, get_data)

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

        methods_available = ['POST','OPTIONS']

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
                'provider_first_name':'Primer nombre del proveedor (str)',
                'provider_name_2':'Segundo nombre del proveedor(str)',
                'provider_last_name':'Primer apellido del proveedor(str)',
                'provider_last_2':'Segundo apellido del proveedor(str)',
                'provider_type_doc':'Id para el tipo de documento (int)',
                'provider_number_doc':'Número de documento (int)',
                'provider_verification_digit':'Dígito de verificación para el documento (int)',
                'provider_phone_1':'Número de teléfono (str)',
                'provider_phone_2':'Segundo número de teléfono (str)',
                'provider_cellphone':'Número de celular (str)',
                'provider_email':'Dirección de correo electrónico (str)',
                'provider_business_name':'Razón Social(str)',
                'provider_trade_name':'Nombre comercial (str)',
                'provider_observation':'Observaciones (str)',
                'provider_city_id':'Id de la ciudad (int)',
                'provider_list_price_id':'Id lista de precios (int)',
                'provider_pay_format_id':'Id forma de pago (int)',
                'provider_credit_coupe':'Cupo de crédito (float)',
                'provider_webpage':'Url webpage (str)',
                'provider_twitter':'Url twitter (str)',
                'provider_facebook':'Url facebook (str)',
                'provider_address':'Dirección (str)',
                'provider_is_client':'Es cliente? (bool)',
                'provider_is_available':'Esta disponible? (bool)',
                'provider_legal_status':'Id de personeria (int)',
                'provider_tax_liability_id':'Id de responsabilidad tributaria (int)',
                'provider_tax_obligations':'Lista de Ids de obligaciones tributarias (list<int>)',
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
                'provider_legal_status':'Id de personeria (int)',
                'provider_type_doc':'Id para el tipo de documento (int)',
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

            if post_data['provider_type_doc'] == 4:

                required_post_keys = {
                    'provider_number_doc':'Número de documento (int)',
                    'provider_verification_digit':'Dígito de verificación para el documento (int)',
                    'provider_business_name':'Razón Social(str)',
                    'provider_city_id':'Id de la ciudad (int)',
                    'provider_email':'Dirección de correo electrónico (str)',
                    'provider_tax_liability_id':'Id de responsabilidad tributaria (int)',
                }

            else:

                required_post_keys = {
                    'provider_number_doc':'Número de documento (int)',
                    'provider_first_name':'Primer nombre del proveedor(str)',
                    'provider_last_name':'Primer apellido del proveedor(str)',
                    'provider_city_id':'Id de la ciudad (int)',
                    'provider_email':'Dirección de correo electrónico (str)',
                    'provider_tax_liability_id':'Id de responsabilidad tributaria (int)',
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

            provider_validate = models.ThirdParties.objects.filter(number_doc = post_data['provider_number_doc'], enterprise_id = enterprise_id).first()

            if provider_validate != None:
                return JsonResponse({'code': 'duplicated_document', 'message': 'El número de documento ya se encuentra registrado'}, status=409)
            
            # Validating if email exists

            provider_validate = models.ThirdParties.objects.filter(email = post_data['provider_email'], enterprise_id = enterprise_id).first()

            if provider_validate != None:
                return JsonResponse({'code': 'duplicated_email', 'message': 'El email ya se encuentra registrado'}, status=409)

            # New client registry

            provider_type = 'Client/Provider' if post_data.get('provider_is_client', False) == True else 'Provider'

            provider = models.ThirdParties.objects.create(
                first_name = post_data.get('provider_first_name', ''),
                name_2 = post_data.get('provider_name_2', ''),
                last_name = post_data.get('provider_last_name', ''),
                last_2 = post_data.get('provider_last_2', ''),
                type_doc = post_data.get('provider_type_doc', None),
                number_doc= post_data.get('provider_number_doc', ''),
                verification_digit = post_data.get('provider_verification_digit', ''),
                phone_1 = post_data.get('provider_phone_1', ''),
                phone_2 = post_data.get('provider_phone_2', ''),
                cellphone = post_data.get('provider_cellphone', ''),
                email = post_data.get('provider_email',''),
                business_name = post_data.get('provider_business_name', ''),
                trade_name = post_data.get('provider_trade_name', f"{post_data.get('provider_first_name','')} {post_data.get('provider_last_name', '')}"),
                observation = post_data.get('provider_observation', ''),
                city_id = post_data.get('provider_city_id', None),
                list_price_id = post_data.get('provider_list_price_id', None),
                pay_format_id = post_data.get('provider_pay_format_id', None),
                credit_coupe = post_data.get('provider_credit_coupe', 0),
                webpage = post_data.get('provider_webpage', ''),
                twitter = post_data.get('provider_twitter', ''),
                facebook = post_data.get('provider_facebook', ''),
                address = post_data.get('provider_address', ''),
                enterprise_id = enterprise_id,
                created_at = now,
                updated_at = now,
                type = provider_type,
                is_available = post_data.get('provider_is_available', False),
                legal_status = post_data.get('provider_legal_status', 1),
                tax_liability_id = post_data.get('provider_tax_liability_id', None),
            )
            
            if 'provider_tax_obligations' in post_data:
                tax_obligations = post_data.get('provider_tax_obligations',[])
                provider.tax_obligations.add(*tax_obligations)
                provider.save()

            return JsonResponse({'message': 'Proveedor creado con exito', 'redirect_to': '/providers'}, status=200)

    @classmethod
    @csrf_exempt
    def edit(cls, request, provider_id):
    
        methods_available = ['GET','POST','OPTIONS']

        if request.method not in methods_available:
            return JsonResponse({'code': 'method_not_allowed', 'message': 'El método solicitado no esta disponible para este recurso.'}, status=405)

        session_data = AuthCtrl.validate_jwt_token(request)

        if 'user_id' not in session_data:
            return JsonResponse(session_data, status=401, safe=True)
    
        if request.method == 'GET':

            enterprise_id = session_data['enterprise_id']
            provider = models.ThirdParties.objects.filter(id = provider_id, enterprise_id = enterprise_id).first()
            
            if provider:
                provider_serializer = serializers.ThirdPartiesSerializer(provider)    
                department = provider.city.department.id 

                provider_data = provider_serializer.data

                provider_data.update({
                    'department': department
                })

                return JsonResponse( { 'provider':provider_data }, status = 200)

            return JsonResponse({'code': 'invalid_data', 'message': 'Id de proveedor no encontrado'}, status=400)
        
        if request.method == 'POST':

            post_data = request.POST if request.POST != {} else ApiCtrl.getJsonPostData(request)
            enterprise_id = session_data['enterprise_id']
            now = UtilsCtrl.getTimeData()

            available_post_keys = {
                'provider_first_name':'Primer nombre del proveedor (str)',
                'provider_name_2':'Segundo nombre del proveedor(str)',
                'provider_last_name':'Primer apellido del proveedor(str)',
                'provider_last_2':'Segundo apellido del proveedor(str)',
                'provider_type_doc':'Id para el tipo de documento (int)',
                'provider_number_doc':'Número de documento (int)',
                'provider_verification_digit':'Dígito de verificación para el documento (int)',
                'provider_phone_1':'Número de teléfono (str)',
                'provider_phone_2':'Segundo número de teléfono (str)',
                'provider_cellphone':'Número de celular (str)',
                'provider_email':'Dirección de correo electrónico (str)',
                'provider_business_name':'Razón Social(str)',
                'provider_trade_name':'Nombre comercial (str)',
                'provider_observation':'Observaciones (str)',
                'provider_city_id':'Id de la ciudad (int)',
                'provider_list_price_id':'Id lista de precios (int)',
                'provider_pay_format_id':'Id forma de pago (int)',
                'provider_credit_coupe':'Cupo de crédito (float)',
                'provider_webpage':'Url webpage (str)',
                'provider_twitter':'Url twitter (str)',
                'provider_facebook':'Url facebook (str)',
                'provider_address':'Dirección (str)',
                'provider_is_client':'Es cliente? (bool)',
                'provider_is_available':'Esta disponible? (bool)',
                'provider_legal_status':'Id de personeria (int)',
                'provider_tax_liability_id':'Id de responsabilidad tributaria (int)',
                'provider_tax_obligations':'Lista de Ids de obligaciones tributarias (list<int>)',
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
                'provider_legal_status':'Id de personeria (int)',
                'provider_type_doc':'Id para el tipo de documento (int)',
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

            if post_data['provider_type_doc'] == 4:

                required_post_keys = {
                    'provider_number_doc':'Número de documento (int)',
                    'provider_verification_digit':'Dígito de verificación para el documento (int)',
                    'provider_business_name':'Razón Social(str)',
                    'provider_city_id':'Id de la ciudad (int)',
                    'provider_email':'Dirección de correo electrónico (str)',
                    'provider_tax_liability_id':'Id de responsabilidad tributaria (int)',
                }

            else:

                required_post_keys = {
                    'provider_number_doc':'Número de documento (int)',
                    'provider_first_name':'Primer nombre del proveedor(str)',
                    'provider_last_name':'Primer apellido del proveedor(str)',
                    'provider_city_id':'Id de la ciudad (int)',
                    'provider_email':'Dirección de correo electrónico (str)',
                    'provider_tax_liability_id':'Id de responsabilidad tributaria (int)',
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

            provider_validate = models.ThirdParties.objects.filter(number_doc = post_data['provider_number_doc'], enterprise_id = enterprise_id).first()

            if provider_validate != None and provider_validate.id != int(provider_id):
                return JsonResponse({'code': 'duplicated_document', 'message': 'El número de documento ya se encuentra registrado'}, status=409)
            
            # Validating if email exists

            provider_validate = models.ThirdParties.objects.filter(email = post_data['provider_email'], enterprise_id = enterprise_id).first()

            if provider_validate != None and provider_validate.id != int(provider_id):
                return JsonResponse({'code': 'duplicated_email', 'message': 'El email ya se encuentra registrado'}, status=409)

            # New client registry

            provider_type = 'Client/Provider' if post_data.get('provider_is_client', False) == True else 'Provider'
            provider = models.ThirdParties.objects.filter(id = provider_id, enterprise_id = enterprise_id).first()

            if provider:
                provider.first_name = post_data.get('provider_first_name', '')
                provider.name_2 = post_data.get('provider_name_2', '')
                provider.last_name = post_data.get('provider_last_name', '')
                provider.last_2 = post_data.get('provider_last_2', '')
                provider.type_doc = post_data.get('provider_type_doc', None)
                provider.number_doc= post_data.get('provider_number_doc', '')
                provider.verification_digit = post_data.get('provider_verification_digit', '')
                provider.phone_1 = post_data.get('provider_phone_1', '')
                provider.phone_2 = post_data.get('provider_phone_2', '')
                provider.cellphone = post_data.get('provider_cellphone', '')
                provider.email = post_data.get('provider_email','')
                provider.business_name = post_data.get('provider_business_name', '')
                provider.trade_name = post_data.get('provider_trade_name', f"{post_data.get('provider_first_name','')} {post_data.get('provider_last_name', '')}")
                provider.observation = post_data.get('provider_observation', '')
                provider.city_id = post_data.get('provider_city_id', None)
                provider.list_price_id = post_data.get('provider_list_price_id', None)
                provider.pay_format_id = post_data.get('provider_pay_format_id', None)
                provider.credit_coupe = post_data.get('provider_credit_coupe', 0)
                provider.webpage = post_data.get('provider_webpage', '')
                provider.twitter = post_data.get('provider_twitter', '')
                provider.facebook = post_data.get('provider_facebook', '')
                provider.address = post_data.get('provider_address', '')
                provider.enterprise_id = enterprise_id
                provider.created_at = now
                provider.updated_at = now
                provider.type = provider_type
                provider.is_available = post_data.get('provider_is_available', False)
                provider.legal_status = post_data.get('provider_legal_status', 1)
                provider.tax_liability_id = post_data.get('provider_tax_liability_id', None)
            
                if 'provider_tax_obligations' in post_data:
                    provider.tax_obligations.clear()
                    tax_obligations = post_data.get('provider_tax_obligations',[])
                    provider.tax_obligations.add(*tax_obligations)

                provider.save()

                return JsonResponse({'message': 'Proveedor actualizado con exito', 'redirect_to': '/providers'}, status=200)

            return JsonResponse({'code': 'invalid_data', 'message': 'Id de proveedor no encontrado'}, status=400)

    @classmethod
    def get_provider(cls, request, provider_id):

        methods_available = ['GET','OPTIONS']

        if request.method not in methods_available:
            return JsonResponse({'code': 'method_not_allowed', 'message': 'El método solicitado no esta disponible para este recurso.'}, status=405)

        session_data = AuthCtrl.validate_jwt_token(request)

        if 'user_id' not in session_data:
            return JsonResponse(session_data, status=401, safe=True)

        if request.method == 'GET':

            enterprise_id = session_data['enterprise_id']
            provider = models.ThirdParties.objects.filter(id = provider_id, enterprise_id = enterprise_id).first()

            if provider:

                provider_serializer = serializers.ThirdPartiesSerializer(provider)
                provider_data = provider_serializer.data
                
                tax_obligation_ids = provider.tax_obligations.all()
                tax_obligations = models.TaxObligations.objects.filter(id__in=tax_obligation_ids)
                tax_obligation_names = [tax_obligation.name for tax_obligation in tax_obligations]

                provider_data.update({
                    'type_doc': UtilsCtrl.find_document_type_by_id(provider.type_doc, TYPE_DOCUMENT),
                    'legal_status': LEGAL_STATUS[provider.legal_status],
                    "city": provider.city.name,
                    "department": provider.city.department.name,
                    "list_price": provider.list_price.name,
                    "pay_format": provider.pay_format.name,
                    "tax_liability": provider.tax_liability.name,
                    "tax_obligations": tax_obligation_names
                })

                return JsonResponse({'provider': provider_data}, status=200)

            return JsonResponse({'code': 'invalid_data', 'message': 'Id de proveedor no encontrado'}, status=400)

