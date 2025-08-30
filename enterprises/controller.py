from data import models,serializers
from datetime import datetime
from utils.controllers import UtilsCtrl
import random
import string
import csv

class EnterpriseController:

    def defaultValues(enterpriseId):

        now = UtilsCtrl.getTimeData()

        models.Configs.objects.create(name_config = "Cantidad de decimales", value = "2", type_config = 1, enterprise_id = enterpriseId, created_at= now, updated_at= now)
        models.Configs.objects.create(name_config = "Secuencia de Articulos", value = "1", type_config = 2, enterprise_id = enterpriseId, created_at= now, updated_at= now)
        models.Configs.objects.create(name_config = "Secuencia de Cotización", value = "0", type_config = 3, enterprise_id = enterpriseId, created_at= now, updated_at= now)
    
        section = models.Sections.objects.create(name = "General", is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now)

        models.Families.objects.create(name = "General", section_id = section.id, is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now)

        models.Units.objects.create(name = "Unidad", is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now)

        models.Taxes.objects.create(name = "Excento", type_tax = 1, percentage = 0.0, is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now)
        models.Taxes.objects.create(name = "Excluido", type_tax = 1, percentage = 0.0, is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now) 
        models.Taxes.objects.create(name = "Iva 19%", type_tax = 1, percentage = 19.0, is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now) 
        models.Taxes.objects.create(name = "Iva 5%", type_tax = 1, percentage = 5.0, is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now) 

        models.PayFormats.objects.create(name = "Contado", number_day = "0", is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now)
        models.PayFormats.objects.create(name = "Crédito 15 días", number_day = "15", is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now)
        models.PayFormats.objects.create(name = "Crédito 30 días", number_day = "30", is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now)
        models.PayFormats.objects.create(name = "Crédito 60 días", number_day = "60", is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now)

        models.Consecutives.objects.create(enterprise_id= enterpriseId, type_bill= 4, current_number= 1, required_prefix= True, created_at= now, updated_at= now) #Factura venta
        models.Consecutives.objects.create(enterprise_id= enterpriseId, type_bill= 6, current_number= 1, required_prefix= False, created_at= now, updated_at= now) #Factura de compra
        models.Consecutives.objects.create(enterprise_id= enterpriseId, type_bill= 8, current_number= 1, required_prefix= False, prefix='NC',created_at= now, updated_at= now) #Nota Crédito
        models.Consecutives.objects.create(enterprise_id= enterpriseId, type_bill= 9, current_number= 1, required_prefix= False, prefix='ND',created_at= now, updated_at= now) #Nota Débito 
        models.Consecutives.objects.create(enterprise_id= enterpriseId, type_bill= 10, current_number= 1, required_prefix= False, prefix='CI', created_at= now, updated_at= now) #Comprobante de Ingreso 
        models.Consecutives.objects.create(enterprise_id= enterpriseId, type_bill= 11, current_number= 1, required_prefix= False, prefix='CE', created_at= now, updated_at= now)#Comprobante de Egreso 
        models.Consecutives.objects.create(enterprise_id= enterpriseId, type_bill= 12, current_number= 1, required_prefix= False, prefix='AI', created_at= now, updated_at= now)#Ajuste de inventarios
        models.Consecutives.objects.create(enterprise_id= enterpriseId, type_bill= 13, current_number= 1, required_prefix= False, prefix='RC', created_at= now, updated_at= now)#Nota Contable
        models.Consecutives.objects.create(enterprise_id= enterpriseId, type_bill= 14, current_number= 1, required_prefix= False, prefix='RV', created_at= now, updated_at= now)#Remisión de Venta
        models.Consecutives.objects.create(enterprise_id= enterpriseId, type_bill= 15, current_number= 1, required_prefix= False, prefix='DS', created_at= now, updated_at= now)#Documento Soporte

        rol = models.Rols.objects.create(name= 'admin', is_admin = 1, enterprise_id = enterpriseId, created_at= now, updated_at= now)
        modules = models.Modules.objects.all()
        for module in modules:
            models.RolPermissions.objects.create(
                module_id = module.id,
                rol_id = rol.id,
                on_access = True,
                on_create = True,
                on_edit = True,
                on_show = True,
                on_delete = True,
                created_at = now,
                updated_at = now,
            )

        rol = models.Rols.objects.create(name= 'seller', is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now)
        for module in modules:
            models.RolPermissions.objects.create(
                module_id = module.id,
                rol_id = rol.id,
                on_access = True,
                on_create = True,
                on_edit = True,
                on_show = True,
                on_delete = True,
                created_at = now,
                updated_at = now,
            )
        
        rol = models.Rols.objects.create(name= 'casher', is_admin = 0, enterprise_id = enterpriseId, created_at= now, updated_at= now)


        # ******** REGISTRO DE CLIENTE *********

        newClient = models.ThirdParties.objects.create(
            first_name = 'Consumidor',
            last_name= 'Final',
            type_doc= '1',
            number_doc= '222222222',
            business_name= 'Consumidor Final',
            trade_name = 'Consumidor Final',
            enterprise_id= enterpriseId,
            type = 'Client',
            is_available = True
        )

        models.Retentions.objects.create(name= 'Honorarios y Comisiones persona jurídica', description= 'persona jurídica o asimilada.', percentage= 11, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now, short_name='Honorarios P. Juridica.')
        models.Retentions.objects.create(name= 'Honorarios y Comisiones No declarante.', description= 'cuando el beneficiario del pago sea una persona natural No declarante', percentage= 10, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now, short_name='Honorarios No Declarante.')
        models.Retentions.objects.create(name= 'Contratos de consultoria y administración', description= '(Cuando el beneficiario sea una persona jurídica o asimilada)', percentage= 11, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now, short_name='Consultoria Declarantes.')
        models.Retentions.objects.create(name= 'Contratos de consultoria y administración  No declarantes.', description= 'delegada P.N. No declarantes.', percentage= 10, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name = 'Consultoria No Declarantes.')
        models.Retentions.objects.create(name= 'Servicios en general personas jurídicas y asimiladas y PN declarantes de renta.', description= '', percentage= 4, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name = 'Serv. Generales Declarantes.')
        models.Retentions.objects.create(name= 'Servicios en general PN no declarantes de renta.', description= '', percentage= 6, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name='Serv. Generales No Declarantes.')
        models.Retentions.objects.create(name= 'Servicios de transporte nacional de carga', description= 'Servicios de transporte nacional de carga (terrestre, aéreo o marítimo).', percentage= 1, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now, short_name = 'Transportes Nacionales.')
        models.Retentions.objects.create(name= 'Servicios prestados por Empresas Temporales de Empleo.', description= '', percentage= 1, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name = 'Serv. Emperesas Temporales.')
        models.Retentions.objects.create(name= 'Servicios de vigilancia y aseo', description= 'prestados por empresas de vigilancia y aseo.', percentage= 2, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name = 'Serv. Vigilancia y Aseo.')
        models.Retentions.objects.create(name= 'Arrendamiento de Bienes Muebles.', description= '', percentage= 4, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name ='Arrendamientos B. Muebles.')
        models.Retentions.objects.create(name= 'Arrendamiento de Bienes Inmuebles. DECLARANTES Y NO DECLARANTES.', description= '', percentage= 3.5, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name='Arrendamientos B. Inmuebles.')
        models.Retentions.objects.create(name= 'Compras y otros ingresos tributarios en general DECLARANTE.', description= '', percentage= 2.5, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name='Compras Declarantes.')
        models.Retentions.objects.create(name= 'Compras y otros ingresos tributarios en general NO DECLARANTE.', description= '', percentage= 3.5, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now, short_name = 'Compras No Declarantes.')
        models.Retentions.objects.create(name= 'Pagos a establecimientos comerciales', description= 'Pagos a establecimientos comerciales  que aceptan como medio de pago las tarjetas débito o crédito.', percentage= 1.5, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name='Pagos tarjetas Débito o Crédito.')
        models.Retentions.objects.create(name= 'Rendimientos financieros en general.', description= '', percentage= 7, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name='Rendimientos Financieros.')
        models.Retentions.objects.create(name= 'Dividendos y participaciones gravadas año gravable 2016 y anteriores', description= 'Dividendos gravadas año gravable 2016 y anteriores', percentage= 33, retention_type= 0, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name='Dividendos año 2016 o anterior.')
        models.Retentions.objects.create(name= 'Autoretención 0.4%', description= 'Comercio en general al por mayor y menor', percentage= 0.40, retention_type= 3, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name='Autoretención 0.4%')
        models.Retentions.objects.create(name= 'Autoretención 0.8%', description= 'Transporte de carga y pasajeros / Hotelería y mensajería /', percentage= 0.80, retention_type= 3, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name='Autoretención 0.8%')
        models.Retentions.objects.create(name= 'Retención de IVA', description= 'Pagos a establecimientos comerciales que aceptan como medio de pago las tarjetas débito o crédito (Servicios 4UVT, Bienes 27UVT.)', percentage= 15, retention_type= 2, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now, short_name='ReteIVA 15%')
        models.Retentions.objects.create(name= 'Por el pago de servicios gravados con IVA', description= 'y quien prestó el servicio es un no residente en Colombia.', percentage= 100, retention_type= 2, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name='ReteIVA 100%')
        models.Retentions.objects.create(name= 'Retención de Industria y Comercio', description= '', percentage= 0, retention_type= 1, is_admin= False, enterprise_id = enterpriseId, created_at= now, updated_at= now,short_name='ReteICA')

        models.ListPrices.objects.create(name = 'General', margin = 10.0, predetermined = 1, enterprise_id = enterpriseId, created_at= now, updated_at= now)

        models.ConfigResolutions.objects.create(enterprise_id = enterpriseId, required = 1, created_at = now, updated_at = now)

        resolution = models.Resolutions.objects.create(
            enterprise_id = enterpriseId, 
            required = 1, 
            number_resolutions = '01 General', 
            date = now,
            date_expiration = now,
            state = 1, 
            created_at = now, 
            updated_at = now,
            predefined = True
        )

        resolutionCode = models.ResolutionsCodes.objects.create(
            resolution_id = resolution.id, 
            prefix = 'FV', 
            number_start = '1',
            number_end = '99999999',
            current_number = 1, 
            created_at = now,
            updated_at = now, 
            predefined = True
        )


        models.Regimen.objects.create(name = 'Simple', enterprise_id = enterpriseId, created_at = now, updated_at = now)
        models.Regimen.objects.create(name = 'Común', enterprise_id = enterpriseId, created_at = now, updated_at = now)

        password = ''.join(random.choice(string.ascii_uppercase + string.digits) for x in range(15))

        rol = models.Rols.objects.filter(enterprise_id = enterpriseId, name = 'seller').first()


        newSeller = models.User()
        newSeller.email = 'seller'+str(enterpriseId)+'@sipreserve.com'
        newSeller.name = 'Vendedor'
        newSeller.last_name = 'General'
        newSeller.set_password(password)
        newSeller.enterprise_id = enterpriseId
        newSeller.rol_id = rol.id
        newSeller.created_at = UtilsCtrl.getTimeData()
        newSeller.updated_at = UtilsCtrl.getTimeData()
        newSeller.save()

        newWarehouse = models.WareHouses.objects.create(
            name = 'Principal' ,
            desc = 'Bodega principal',
            enterprise_id = enterpriseId,
            created_at = now,
            updated_at = now,
        )


        
        return True

    def getThirds(enterpriseId, getData):
        
        thirds = models.ThirdParties.objects.filter(enterprise_id = enterpriseId).order_by('-id')

        # >>>>>>>> FILTERS

        addedFilters = ''
        filters = {
            'business_name': '',
            'email': '',
            'per_page': 10,
        }

        if 'business_name' in getData:
            businessName = getData['business_name'] 
            thirds = thirds.filter(business_name__icontains = businessName)
            addedFilters += '&businessname ='+businessName
            filters['business_name'] = businessName 

        if 'email' in getData:
            email = getData['email'] 
            thirds = thirds.filter(email__icontains = email)
            addedFilters += '&email='+email
            filters['email'] = email 

        # END FILTERS <<<<<<<<<
        
        # >>>>>>>>> PAGINATION 

        totalThirds = thirds.count()
        page = 1
        perPage = 0
        totalPages = 0

        if 'page' in getData:
            page = int(getData['page'])
        
        if 'per_page' in getData:

            perPage = int(getData['per_page'])
            addedFilters += '&per_page='+str(perPage)
            filters['per_page'] = perPage
        
            maxRank = page * perPage
            minRank = maxRank - perPage

            countRows = thirds.count()
            totalPages = int(countRows / perPage)

            if totalPages < countRows / perPage:
                totalPages += 1

            thirds = thirds[minRank:maxRank]
        
        # END PAGINATION <<<<<<<<<<

        thirdsData = []

        for third in thirds:

            thirdsData.append({
                'id': third.id,
                'name': UtilsCtrl.getThirdName(third),
                'number_doc': third.number_doc,
                'address': third.address,
                'city': third.city.name if third.city else None,
                'business_name': UtilsCtrl.getThirdName(third),
                'email': third.email,
                'phone': third.phone_1,
                'list_price': third.list_price.id if third.list_price else None,
                'status': 'Activo' if third.is_available == True else 'Inactivo' ,
            })

        data = {
            'thirds': thirdsData, 
            'count': totalThirds,
            'currentPage': page, 
            'totalPages': totalPages, 
            'addedFilters': addedFilters, 
            'filters':filters
        }

        return data

    def insertPucAccounts(enterpriseId):

        # Abrir el archivo CSV
        with open('Puc.csv', newline='', encoding="utf-8") as csvfile:
            # Crear el objeto reader
            reader = csv.reader(csvfile, delimiter=',', quotechar='"')
            
            # Recorrer las filas del archivo CSV
            
            accountClass = ''
            accountGroup = ''
            account = ''
            subAccount = ''
            auxAccount = ''
            
            for row in reader:

                fullCode = row[0].replace(' ', '').replace('.','')
                name = row[1]
                
                if len(fullCode) == 1: #accountType = 'clase'
                    accountClass = None 
                    accountClass = models.PucClasses.objects.create(name=name, code=fullCode, enterprise_id = enterpriseId)
                
                if len(fullCode) == 2 : #accountType = 'grupo'
                    accountGroup = None 
                    accountGroup = models.Groups.objects.create(name=name, code=fullCode[len(fullCode)-1:len(fullCode)], full_code=fullCode, enterprise_id = enterpriseId, puc_class_id = accountClass.id)
                
                if len(fullCode) == 4 : #accountType = 'cuenta'
                    account = None 
                    account = models.Accounts.objects.create(name=name, code=fullCode[len(fullCode)-2:len(fullCode)], full_code=fullCode, enterprise_id = enterpriseId, group_id = accountGroup.id)
                    
                if len(fullCode) == 6 : #accountType = 'subcuenta'
                    subAccount = None
                    subAccount = models.SubAccounts.objects.create(name=name, code=fullCode[len(fullCode)-2:len(fullCode)], full_code=fullCode, enterprise_id = enterpriseId, account_id = account.id)
                
                if len(fullCode) == 8 : #accountType = 'auxiliar'
                    auxAccount = None 
                    auxAccount = models.ThirdAccounts.objects.create(name=name, code=fullCode[len(fullCode)-2:len(fullCode)], full_code=fullCode, enterprise_id = enterpriseId, sub_account_id = subAccount.id, initial_balance = 0)

            return True

    def createGroupAccounts(enterpriseId):
        
        # ********* REGISTRO DE GRUPOS DE CUENTAS *********

        movementCost = models.MovementType.objects.filter(name = 'Cuenta de Costos').first()
        movementStock = models.MovementType.objects.filter(name = 'Cuenta de Inventarios').first()
        movementIncomes = models.MovementType.objects.filter(name = 'Cuenta de Ingresos').first()

        # ********* MCIAS NO FABRICADAS *********

        accounts_group = models.AccountsProductGroup.objects.create(
            name = 'Mercancias No Fabricadas'
        )

        sub_account = models.SubAccounts.objects.filter(enterprise_id = enterpriseId, full_code = movementCost.sub_account).first()

        pred_account = models.PredAccount.objects.create(
            sub_account_id = sub_account.id,
            movement_type_id = movementCost.id,
            enterprise_id = enterpriseId,
        )

        accounts_group.pred_account.add(pred_account)

        sub_account = models.SubAccounts.objects.filter(enterprise_id = enterpriseId, full_code = movementStock.sub_account).first()

        pred_account = models.PredAccount.objects.create(
            sub_account_id = sub_account.id,
            movement_type_id = movementStock.id,
            enterprise_id = enterpriseId,
        )

        accounts_group.pred_account.add(pred_account)

        sub_account = models.SubAccounts.objects.filter(enterprise_id = enterpriseId, full_code = movementIncomes.sub_account).first()

        pred_account = models.PredAccount.objects.create(
            sub_account_id = sub_account.id,
            movement_type_id = movementIncomes.id,
            enterprise_id = enterpriseId,
        )

        accounts_group.pred_account.add(pred_account)

        # ********* END **********
        
        # ********* SERVICIOS *********

        accounts_group = models.AccountsProductGroup.objects.create(
            name = 'Servicios'
        )

        sub_account = models.SubAccounts.objects.filter(enterprise_id = enterpriseId, full_code = movementCost.sub_account).first()

        pred_account = models.PredAccount.objects.create(
            sub_account_id = sub_account.id,
            movement_type_id = movementCost.id,
            enterprise_id = enterpriseId,
        )

        accounts_group.pred_account.add(pred_account)

        sub_account = models.SubAccounts.objects.filter(enterprise_id = enterpriseId, full_code = movementIncomes.sub_account).first()

        pred_account = models.PredAccount.objects.create(
            sub_account_id = sub_account.id,
            movement_type_id = movementIncomes.id,
            enterprise_id = enterpriseId,
        )

        accounts_group.pred_account.add(pred_account)

        # ********* END **********

        # ********* END **********
        
        return True


