from datetime import datetime, timedelta
from django.utils import timezone
from data import models, serializers
from django.http import JsonResponse
from utils.controllers import UtilsCtrl
import json
import csv

def getTimeData(request):
    data = timezone.localtime(timezone.now())
    return JsonResponse({'data': data})

def firstImplementation(request):

    if request.method == 'GET':

        departments = models.Departments.objects.all()

        if len(departments) == 0:
            with open('static/documents/colombia.json') as file:
                data = json.load(file)
                now = UtilsCtrl.getTimeData()
                country = models.Countries.objects.create(name = 'Colombia', created_at= now, updated_at = now)

                for department in data:
                    departmentNew = models.Departments.objects.create(
                        name = department['departamento'], 
                        country_id = country.id, 
                        capital = department['capital'],
                        created_at = now, 
                        updated_at = now
                    )
                    for city in department['ciudades']:
                        models.Cities.objects.create(name = city, department_id = departmentNew.id, created_at = now, updated_at = now)
    
            cities = models.Cities.objects.all().order_by('name')
            citiesSerializer = serializers.CitiesSerializer(cities, many = True)

            modules = models.Modules.objects.all()

            if len(modules) == 0:
                now = UtilsCtrl.getTimeData()
                modules = [
                    [ 'Módulo Articulos/Servicios', 'servicesModule', None, True, True, True, True, True, now, now],
                    [ 'Módulo Clientes', 'clientsModule', None, True, True, True, True, True, now, now],
                    [ 'Clientes', 'clients', 'clientsModule', True, True, True, False, True, now, now],
                    [ 'Ingresos', 'incomes', 'clientsModule', True, True, True, True, True, now, now],
                    [ 'Notas Credito Clientes', 'clientsCreditNotes', 'clientsModule', True, True, True, True, True, now, now],
                    [ 'Módulo Proveedores', 'providersModule', None, True, True, True, True, True, now, now],
                    [ 'Proveedores', 'providers', 'providersModule', True, True, True, False, True, now, now],
                    [ 'Egresos', 'expenses', 'providersModule', True, True, True, True, True, now, now],
                    [ 'Notas Credito Proveedores', 'providersCreditNotes', 'providersModule', True, True, True, True, True, now, now],
                    [ 'Módulo Facturación', 'billingModule', None, True, True, True, True, True, now, now],
                    [ 'Cotización', 'quotationBills', 'billingModule', True, True, True, True, True, now, now],
                    [ 'Factura de Venta', 'saleBills', 'billingModule', True, True, True, True, True, now, now],
                    [ 'Factura de Compra', 'invoiceBills', 'billingModule', True, True, True, True, True, now, now],
                    [ 'Pedido', 'orderBills', 'billingModule', True, True, True, True, True, now, now],
                    [ 'Módulo de Importación', 'importsModule', None, True, False, False, False, False, now, now],
                    [ 'Módulo Lista de Precios', 'listPricesModule', None, True, True, True, False, True, now, now],
                    [ 'Módulo Inventarios', 'stocksModule', None, True, True, True, True, True, now, now],
                    [ 'Stock', 'stocks', 'stocksModule', True, False, False, False, False, now, now],
                    [ 'Kardex', 'kardex', 'stocksModule', True, False, False, False, False, now, now],
                    [ 'Ajustes de Inventarios', 'stockAdjustments', 'stocksModule', True, True, True, True, False, now, now],
                    [ 'Módulo Impuestos', 'taxesModule', None, True, True, False, False, True, now, now],
                    [ 'Módulo Retenciones', 'retentionsModule', None, True, True, False, False, False, now, now],
                    [ 'Módulo Configuración', 'configsModule', None, True, True, True, False, True, now, now],
                    [ 'Módulo Cuentas', 'accountsModule', None, True, False, False, False, False, now, now],
                    [ 'Módulo Roles', 'rolsModule', None, True, True, True, False, True, now, now],
                    [ 'Módulo Usuarios', 'usersMódule', None, True, True, True, False, True, now, now],
                    [ 'Módulo Empresa', 'enterpriseModule', None, True, True, False, False, False, now, now],
                    [ 'Módulo Parametrización', 'parametersModule', None, True, True, True, False, True, now, now],
                    [ 'Unidades', 'units', 'parametersModule', True, True, True, False, True, now, now],
                    [ 'Secciones', 'sections', 'parametersModule', True, True, True, False, True, now, now],
                    [ 'Familias', 'families', 'parametersModule', True, True, True, False, True, now, now],
                    [ 'Régimen', 'regimen', 'parametersModule', True, True, True, False, True, now, now],
                    [ 'Formatos de Pago', 'paymentFormats', 'parametersModule', True, True, False, False, False, now, now],
                ]

                for module in modules:
                    if module[2] == None:
                        parentModule = models.Modules.objects.create(
                            name = module[0],
                            code = module[1],
                            parent = module[2],
                            on_access = module[3],
                            on_create = module[4],
                            on_edit = module[5],
                            on_show = module[6],
                            on_delete = module[7],
                            created_at = module[8],
                            updated_at = module[9],
                        )
                    else:
                        models.Modules.objects.create(
                            name = module[0],
                            code = module[1],
                            parent_id = parentModule.id,
                            on_access = module[3],
                            on_create = module[4],
                            on_edit = module[5],
                            on_show = module[6],
                            on_delete = module[7],
                            created_at = module[8],
                            updated_at = module[9],
                        )

                modulesData = models.Modules.objects.all()
                modulesSerializer = serializers.ModulesSerializer(modulesData, many = True)

                #********* Create Group Acconts ********#
                models.MovementType.objects.create (
                    name = 'Cuenta de Costos', 
                    description = '', 
                    sub_account = '613595', 
                    aux_account = '61359501',
                    created_at  = now,
                    updated_at  = now
                    )
                
                models.MovementType.objects.create (
                    name = 'Cuenta de Inventarios', 
                    description = '', 
                    sub_account = '143501', 
                    aux_account = '14350101',
                    created_at  = now,
                    updated_at  = now
                    )
                
                models.MovementType.objects.create (
                    name = 'Cuenta de Ingresos', 
                    description = '', 
                    sub_account = '413595', 
                    aux_account = '41359501',
                    created_at  = now,
                    updated_at  = now
                    )
                #********* End Create Group Acconunts ********* #

                #********* Create Tax Liabilities ***********#
                models.TaxLiabilities.objects.create(name = 'Responsable de IVA')
                models.TaxLiabilities.objects.create(name = 'No Responsable de IVA')
                models.TaxLiabilities.objects.create(name = 'Impuesto Nacional de Consumo')
                models.TaxLiabilities.objects.create(name = 'Responsable de IVA e INC')
                models.TaxLiabilities.objects.create(name = 'Regimen Especial')
                #********* End Create Tax Liabilities *********#

                #********* Create Tax Obligations *********#
                models.TaxObligations.objects.create(name = 'Gran Contribuyente')
                models.TaxObligations.objects.create(name = 'Autoretenedor')
                models.TaxObligations.objects.create(name = 'Regimen Simple')
                models.TaxObligations.objects.create(name = 'Autoretenedor de IVA')
                #********* End Create Tax Obligations *********#

                return JsonResponse({'status': 'succes', 'message': 'Implementación inicial realizada con exito','cities': citiesSerializer.data, 'modules': modulesSerializer.data})

        return JsonResponse({'data': 'Data cargada anteriormente'})

def testing(request):

    if request.method == 'GET':

        return JsonResponse({'data': 'Test success'})

