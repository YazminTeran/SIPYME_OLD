from utils.controllers import UtilsCtrl
from django.http import HttpResponse
import xlrd
import xlwt
import json
from data import models
from sipymes.settings import TYPE_DOCUMENT, RETENTION_AGENT

class ImportsCtrl:

    def readXls(file, typeData):
        input_excel = file 
        book = xlrd.open_workbook(file_contents=input_excel.read(),encoding_override = 'utf8')
        sh = book.sheet_by_index(0)
        bookData = []
        rows = []
        titles = []
        model = []

        for rx in range(sh.nrows):
            row = []
            if rx > 0:
                i = 1
                for column in sh.row(rx):
                    row.append(column.value)
                    i += 1

            else :
                i = 0
                for column in sh.row(rx):
                    titles.append({'column': i, 'title': column.value})
                    i += 1

                i = 1
                for column in sh.row(rx):
                    row.append(column.value)
                    i += 1

            rows.append(row)

        if typeData == '0':
            model = [
                'Código de barras',
                'Referencia',
                'Descripción',
                'unidad',
                'Es Servicio',
                'Sección',
                'Familia',
                'Costo',
                'Nombre',
                'Impuesto',
            ]

        if typeData == '1':
            model = [
                'Tipo de Documento',
                'Número de Documento',
                'Dígito de Verificación',
                'Nombre',
                'Segundo Nombre',
                'Apelllido',
                'Segundo Apellido',
                'Razón Social',
                'Nombre Comercial',
                'Teléfono1',
                'Teléfono2',
                'Celular',
                'Email',
                'Ciudad',
                'Dirección',
                'Cupo de Crédito',
                'Forma de Pago',
                'Página Web',
                'Es proveedor?'
            ]

        if typeData == '2':
            model = [
                'Tipo de Documento',
                'Número de Documento',
                'Dígito de Verificación',
                'Nombre',
                'Segundo Nombre',
                'Apelllido',
                'Segundo Apellido',
                'Razón Social',
                'Nombre Comercial',
                'Teléfono1',
                'Teléfono2',
                'Celular',
                'Email',
                'Ciudad',
                'Dirección',
                'Cupo de Crédito',
                'Forma de Pago',
                'Página Web',
                'Es cliente?'
            ]

        bookData = {
            'titles': titles,
            'rows': rows,
            'model': model,
            'type_data': typeData,
        }

        bookData.update({'data_json': json.dumps(bookData)})

        return bookData

    def exportExcel(importType, enterpriseId):
        title = ''
        model = []
        instructions = {}

        if importType == 0:
            title = 'importar-producto-servicio'
            model = [
                'Código de barras',
                'Referencia',
                'Descripción',
                'unidad',
                'Es Servicio',
                'Sección',
                'Familia',
                'Costo',
                'Nombre',
                'Impuesto',
            ]

            instructions = {
                'unidad': 'Nombre unidad, si no se encuentra en la base se crea automaticamente',
                'Es Servicio':	'si / no',
                'Sección':	'Nombre sección, si no se encuentra en la base se crea automaticamente',
                'Familia':	'Nombre familia, si no se encuentra en la base se crea automaticamente',
                'Costo':	'valor sin comas ni puntos',
                'Impuesto':	'Debe ingresar el impuesto relacionado en la hoja de ayuda',
            }

        if importType == 1:
            title = 'importar-cliente'
            model = [
                'Tipo de Documento',
                'Número de Documento',
                'Dígito de Verificación',
                'Nombre',
                'Segundo Nombre',
                'Apelllido',
                'Segundo Apellido',
                'Razón Social',
                'Nombre Comercial',
                'Teléfono1',
                'Teléfono2',
                'Celular',
                'Email',
                'Ciudad',
                'Dirección',
                'Cupo de Crédito',
                'Forma de Pago',
                'Página Web',
                'Es proveedor?'
            ]
            instructions = {
                'Tipo de documento':	'Debe ingresar el tipo de documento relacionado en la hoja de ayuda',
                'Ciudad':	'Debe ingresar el códigouna de la ciudad de acuerdo a la tabla en la hoja de ayuda',
                'Forma de Pago':	'Debe ingresar una forma de pago en la hoja de ayuda',
            }

        if importType == 2:
            title = 'importar-proveedor'
            model = [
                'Tipo de Documento',
                'Número de Documento',
                'Dígito de Verificación',
                'Nombre',
                'Segundo Nombre',
                'Apelllido',
                'Segundo Apellido',
                'Razón Social',
                'Nombre Comercial',
                'Teléfono1',
                'Teléfono2',
                'Celular',
                'Email',
                'Ciudad',
                'Dirección',
                'Cupo de Crédito',
                'Forma de Pago',
                'Página Web',
                'Es cliente?'
            ]

        response = HttpResponse(content_type='application/ms-excel')
        response['Content-Disposition'] = 'attachment; filename="'+title+'.xls"'
        wb = xlwt.Workbook(encoding='utf-8')
        ws = wb.add_sheet(title)
        row_num = 0
        font_style_bold = xlwt.XFStyle()
        font_style = xlwt.XFStyle()
        font_style_bold.font.bold = True

        for col_num in range(len(model)):
            ws.write(row_num, col_num, model[col_num], font_style_bold)

        if len(instructions) > 0:

            ws = wb.add_sheet('Instrucciones')

            ws.write(0, 0, 'Instrucciones', font_style_bold)
            ws.write(3, 0, 'Campo', font_style_bold)
            ws.write(3, 1, 'Detalle', font_style_bold)

            row = 4

            for key in instructions:
                ws.write(row, 0, key, font_style)
                ws.write(row, 1, instructions[key], font_style)
                row +=1
        
        if importType == 1 or importType == 2:
            cities = models.Cities.objects.all()
            ws = wb.add_sheet('Ayuda')
            ws.write(0, 0, 'Ciudades', font_style_bold)

            ws.write(1, 0, 'Código', font_style_bold)
            ws.write(1, 1, 'Nombre', font_style_bold)
            ws.write(1, 2, 'Departamento', font_style_bold)

            i = 2

            for city in cities:
                ws.write(i, 0, city.id, font_style)
                ws.write(i, 1, city.name, font_style)
                ws.write(i, 2, city.department.name, font_style)

                i += 1
            
            ws.write(0, 4, 'Tipos de Documento', font_style_bold)
            ws.write(1, 4, 'Nombre', font_style_bold)

            i = 2

            for documentType in TYPE_DOCUMENT:
                ws.write(i, 4, documentType['name'], font_style)
                i += 1

            ws.write(0, 6, 'Formas de Pago', font_style_bold)
            ws.write(1, 6, 'Nombre', font_style_bold)
            ws.write(1, 7, 'Dias', font_style_bold)

            i = 2

            payFormats = models.PayFormats.objects.filter(enterprise_id = enterpriseId)

            for payFormat in payFormats:
                ws.write(i, 6, payFormat.name, font_style)
                ws.write(i, 7, payFormat.number_day, font_style)
                i += 1

        if importType == 0:
            taxes = models.Taxes.objects.filter(enterprise_id = enterpriseId)
            ws = wb.add_sheet('Ayuda')
            ws.write(0, 0, 'Impuestos', font_style_bold)

            ws.write(1, 0, 'Nombre', font_style_bold)
            ws.write(1, 1, 'Porcentaje', font_style_bold)

            i = 2

            for tax in taxes:
                ws.write(i, 0, tax.name, font_style)
                ws.write(i, 1, tax.percentage, font_style)

                i += 1

        wb.save(response)

        return response

    def dataProcessing(postData, enterpriseId):
        data = json.loads(postData['importData'])

        if data['type_data'] == '0':
            servicesData = []
            model = [
                'barcode',
                'reference',
                'description',
                'unit',
                'is_service',
                'section',
                'family',
                'cost_price',
                'name',
                'tax',
            ]

            message = []

            index = 0

            for row in data['rows']:
                serviceData = {}
                message = []
                i = 1

                for column in model:

                    if postData['check_value'] == '1' and index == 0:
                        print('Espacio para cabecera')

                    else:
                        serviceData.update({column: str(row[int(postData['model_data_'+str(i)+'[select_column]'])]).replace('.0','')})

                        if column == 'barcode':
                            service = models.Services.objects.filter(enterprise_id = enterpriseId, barcode = serviceData['barcode'])
                            if len(service) > 0:
                                serviceData.update({column + '_error': 'Código de barras duplicado'})
                                message.append('Código de barras duplicado')

                        if column == 'reference':
                            service = models.Services.objects.filter(enterprise_id = enterpriseId, reference = serviceData['reference'])
                            if len(service) > 0:
                                serviceData.update({column + '_error': 'Referencia duplicada'})
                                message.append('Referencia duplicada')

                        if column == 'is_service':
                            if serviceData['is_service'] == '':
                                serviceData['is_service'] = 'no'

                        if column == 'cost_price':
                            if serviceData['cost_price'] == '' or float(serviceData['cost_price']) <= 0:
                                    message.append('El costo debe ser mayor a 0')

                        if column == 'tax':
                            tax = models.Taxes.objects.filter(enterprise_id = enterpriseId, name = serviceData['tax'])
                            if len(tax) == 0:
                                serviceData.update({column + '_error': 'No se encontro el impuesto ingresado'})
                                message.append('No se encontro el impuesto ingresado')

                        if column == 'name':
                            if serviceData['name'] == '':
                                serviceData.update({column + '_error': 'El campo nombre no puede estar vacio'})
                                message.append('El campo nombre no puede estar vacio')

                        if column == 'provider':
                            if 'provider' in serviceData and serviceData['provider'] != '':
                                provider = models.ThirdParties.objects.filter(enterprise_id = enterpriseId, business_name = serviceData['provider'])

                                if len(provider) == 0:
                                    serviceData.update({column + '_error': 'No se encontro el proveedor indicado'})
                                    message.append('No se encontro el proveedor indicado')

                    i += 1

                if len(message) == 0:
                    serviceData.update({'status': 'success'})
                    serviceData.update({'message': message})
                else:
                    serviceData.update({'status': 'error'})
                    serviceData.update({'message': message})

                servicesData.append(serviceData)

                index += 1

            if postData['check_value'] == '1':
                servicesData.pop(0)

            dataResponse = {
                'titles': data['model'],
                'type_data': data['type_data'],
                'rows': servicesData
            }

            dataResponse.update({'data-json': json.dumps(dataResponse)})

            return dataResponse

        if data['type_data'] == '1' or data['type_data'] == '2':
            thirdsData = []
            model = [
                'type_doc',
                'number_doc',
                'verification_digit',
                'first_name',
                'name_2',
                'last_name',
                'last_2',
                'business_name',
                'trade_name',
                'phone_1',
                'phone_2',
                'cellphone',
                'email',
                'city_id',
                'address',
                'credit_coupe',
                'pay_format',
                'webpage',
                'type'
            ]

            message = []

            index = 0

            for row in data['rows']:
                thirdData = {}
                message = []
                i = 1

                for column in model:

                    if postData['check_value'] == '1' and index == 0:
                        print('Espacio para cabecera')

                    else:
                        thirdData.update({column: str(row[int(postData['model_data_'+str(i)+'[select_column]'])]).replace('.0','')})

                        # For any document except nit

                        #'type_doc',
                        if column == 'type_doc':
                            inTypeDocument = False
                            for typeDocument in TYPE_DOCUMENT:
                                if typeDocument['name'] == thirdData['type_doc']:
                                    inTypeDocument = True
                                    break

                            if inTypeDocument == False:
                                thirdData.update({column + '_error': 'El tipo de documento no se encuentra registrado'})
                                message.append('El tipo de documento no se encuentra registrado')

                        #'number_doc',
                        if column == 'number_doc':
                            if thirdData['number_doc'] != '':
                                thirdParty = models.ThirdParties.objects.filter(enterprise_id = enterpriseId, number_doc = thirdData['number_doc']).first()
                                if thirdParty != None:
                                    thirdData.update({column + '_error': 'El número de documento se encuentra registrado'})
                                    message.append('El número de documento se encuentra registrado')
                            else:
                                thirdData.update({column + '_error': 'El número de documento no puede ser vacio'})
                                message.append('El número de documento no puede ser vacio')

                        #'verification_digit',
                        if column == 'verification_digit' and thirdData['type_doc'] == 'Nit':
                            if thirdData['verification_digit'] == '':
                                thirdData.update({column + '_error': 'El dígito de verificación no puede ser vacio'})
                                message.append('El dígito de verificación no puede ser vacio')

                        #'business_name',
                        if column == 'business_name' and thirdData['type_doc'] == 'Nit':
                            if thirdData['business_name'] == '':
                                thirdData.update({column + '_error': 'La razon social no puede ser vacia'})
                                message.append('La razon social no puede ser vacia')
                            else:
                                thirdParty = models.ThirdParties.objects.filter(enterprise_id = enterpriseId, business_name = thirdData['business_name']).first()
                                if thirdParty != None:
                                    thirdData.update({column + '_error': 'La razon social se encuentra registrada'})
                                    message.append('La razon social se encuentra registrada')

                        #'first_name',
                        if column == 'first_name' and thirdData['type_doc'] != 'Nit':
                            if thirdData['first_name'] == '':
                                thirdData.update({column + '_error': 'El campo Nombre no puede ser vacio'})
                                message.append('El campo Nombre no puede ser vacio')

                        #'last_name',
                        if column == 'last_name' and thirdData['type_doc'] != 'Nit':
                            if thirdData['last_name'] == '':
                                thirdData.update({column + '_error': 'El campo Apellido no puede ser vacio'})
                                message.append('El campo Apellido no puede ser vacio')

                        #'email',
                        if column == 'email':
                            if thirdData['email'] == '':
                                thirdData.update({column + '_error': 'El email no puede ser vacio'})
                                message.append('El email no puede ser vacio')
                            else:
                                thirdParty = models.ThirdParties.objects.filter(enterprise_id = enterpriseId, email = thirdData['email']).first()
                                if thirdParty != None:
                                    thirdData.update({column + '_error': 'El email se encuentra registrado'})
                                    message.append('El email se encuentra registrado')

                        #'city_id',
                        if column == 'city_id':
                            if thirdData['city_id'] != '':
                                city = models.Cities.objects.get(id = thirdData['city_id'])
                                if city == None:
                                    thirdData.update({column + '_error': 'La ciudad no se encuentra registrada'})
                                    message.append('La ciudad no se encuentra registrada')
                            else:
                                thirdData.update({column + '_error': 'La ciudad no se encuentra registrada'})
                                message.append('La ciudad no se encuentra registrada')

                    i += 1

                if len(message) == 0:
                    thirdData.update({'status': 'success'})
                    thirdData.update({'message': message})
                else:
                    thirdData.update({'status': 'error'})
                    thirdData.update({'message': message})

                thirdsData.append(thirdData)

                index += 1

            if postData['check_value'] == '1':
                thirdsData.pop(0)

            dataResponse = {
                'titles': data['model'],
                'type_data': data['type_data'],
                'rows': thirdsData
            }

            dataResponse.update({'data-json': json.dumps(dataResponse)})

            return dataResponse

        return {'status': "type data does'nt exists"}

    def dataInsert(postData, enterpriseId):
        print(postData)
        if postData['importData'] == '0':
            servicesData = []
            model = [
                'barcode',
                'reference',
                'description',
                'unit',
                'is_service',
                'section',
                'family',
                'cost_price',
                'name',
                'tax',
                #'provider',
            ]
            titles = [
                'Código de barras',
                'Referencia',
                'Descripción',
                'unidad',
                'Es Servicio',
                'Sección',
                'Familia',
                'Costo',
                'Nombre',
                'Impuesto',
                #'Proveedor',
            ]

            message = []

            i = 0

            while 'import_row_' + str(i) + '[check]' in postData:
                serviceData = {}
                message = []
                key = 'import_row_' + str(i)

                if postData[key + '[check]'] == '1':
                    for column in model:
                        serviceData.update({column: str(postData[key + '['+column+']']).replace('.0','')})

                        if column == 'barcode':
                            service = models.Services.objects.filter(enterprise_id = enterpriseId, barcode = serviceData['barcode'])
                            if len(service) > 0:
                                message.append('Código de barras duplicado')

                        if column == 'reference':
                            service = models.Services.objects.filter(enterprise_id = enterpriseId, reference = serviceData['reference'])
                            if len(service) > 0:
                                message.append('Referencia duplicada')

                        if column == 'is_service':
                            if serviceData['is_service'] == '':
                                serviceData['is_service'] = 'no'

                        if column == 'cost_price':
                            if serviceData['cost_price'] == '' or float(serviceData['cost_price']) <= 0:
                                    message.append('El costo debe ser mayor a 0')

                        if column == 'tax':
                            tax = models.Taxes.objects.filter(enterprise_id = enterpriseId, name = serviceData['tax'])
                            if len(tax) == 0:
                                message.append('No se encontro el impuesto ingresado')

                        if column == 'name':
                            if serviceData['name'] == '':
                                message.append('El campo nombre no puede estar vacio')

                        if column == 'provider':
                            if 'provider' in serviceData and serviceData['provider'] != '':
                                provider = models.ThirdParties.objects.filter(enterprise_id = enterpriseId, business_name = serviceData['provider'])

                                if len(provider) == 0:
                                    message.append('No se encontro el proveedor indicado')

                    if len(message) == 0:
                        now = UtilsCtrl.getTimeData()

                        config = models.Configs.objects.filter(enterprise_id = enterpriseId, type_config = 2).first()
                        unit = models.Units.objects.filter(name = serviceData['unit'], enterprise_id = enterpriseId).first()
                        if unit == None: unit = models.Units.objects.create( name = serviceData['unit'],
                                description = '',
                                is_admin = 0,
                                enterprise_id = enterpriseId,
                                created_at = now,
                                updated_at = now
                            )

                        section = models.Sections.objects.filter(name = serviceData['section'], enterprise_id = enterpriseId).first()

                        if section == None:
                            section = models.Sections.objects.create(
                                name = serviceData['section'],
                                description = '',
                                is_admin = 0,
                                enterprise_id = enterpriseId,
                                created_at = now,
                                updated_at = now,
                            )

                        if serviceData['family'] != '':

                            family = models.Families.objects.filter(section_id = section.id, name = serviceData['family']).first()

                            if family == None:
                                family = models.Families.objects.create(
                                    name = serviceData['family'],
                                    description = '',
                                    section_id =  section.id,
                                    is_admin = 0,
                                    enterprise_id = enterpriseId,
                                    created_at = now,
                                    updated_at = now,
                                )

                        tax = models.Taxes.objects.filter(enterprise_id = enterpriseId, name = serviceData['tax']).first()

                        priceTax = float(serviceData['cost_price']) + (float(serviceData['cost_price']) * float(tax.percentage / 100))

                        if 'provider' in serviceData and serviceData['provider'] != '':
                            provider = models.ThirdParties.objects.filter(business_name = serviceData['provider'], enterprise_id = enterpriseId).first()

                        service = models.Services.objects.create(
                            code = config.value,
                            code_auto = 1,
                            barcode = serviceData['barcode'],
                            reference = serviceData['reference'],
                            description = serviceData['description'] if 'description' in serviceData else '',
                            unit_id = unit.id,
                            is_service = 1 if serviceData['is_service'] == 'si' else 0,
                            section_id = section.id,
                            family_id = family.id if serviceData['family'] != '' else None,
                            cost_price = serviceData['cost_price'],
                            average_price = serviceData['cost_price'],
                            name = serviceData['name'],
                            tax_id = tax.id,
                            price_tax = priceTax,
                            enterprise_id = enterpriseId,
                            provider_id = provider.id if 'provider' in serviceData and serviceData['provider'] != '' else None,
                            status = 'nostock',
                            created_at = now,
                            updated_at = now,
                        )

                        listPrices = models.ListPrices.objects.filter(enterprise_id = enterpriseId)

                        for price in listPrices:
                            priceSold = float(service.cost_price) + (float(service.cost_price) * price.margin / 100)
                            priceSoldTax = priceSold + (priceSold * tax.percentage / 100)
                            temp = models.ListPriceValues.objects.create(
                                service_id = service.id,
                                list_price_id = price.id,
                                margin = price.margin,
                                predetermined = price.predetermined,
                                price_sold = priceSold,
                                price_sold_tax = priceSoldTax,
                                created_at = now,
                                updated_at = now,
                            )

                        if service.is_service == 0:
                            warehouse = models.WareHouses.objects.filter(enterprise_id = enterpriseId).first()
                            stock = models.Stocks.objects.create(
                                service_id = service.id,
                                count = 0,
                                enterprise_id = enterpriseId,
                                created_at = now,
                                updated_at = now,
                                warehouse_id = warehouse.id,
                            )

                        config.value =  str(int(config.value) + 1)
                        config.updated_at =  now
                        config.save()

                        serviceData.update({'status': 'success'})
                        serviceData.update({'id_db': service.id})
                    else:
                        serviceData.update({'status': 'error'})
                        serviceData.update({'message': message})

                    servicesData.append(serviceData)

                i += 1

            dataResponse = {
                'titles': titles,
                'rows': servicesData
            }

            dataResponse.update({'data-json': json.dumps(dataResponse)})

            return dataResponse

        if postData['importData'] == '1' or postData['importData'] == '2':
            thirdsData = []
            model = [
                'type_doc',
                'number_doc',
                'verification_digit',
                'first_name',
                'name_2',
                'last_name',
                'last_2',
                'business_name',
                'trade_name',
                'phone_1',
                'phone_2',
                'cellphone',
                'email',
                'city_id',
                'address',
                'credit_coupe',
                'pay_format',
                'webpage',
                'type'
            ]
            titles = [
                'Tipo de Documento',
                'Número de Documento',
                'Dígito de Verificación',
                'Nombre',
                'Segundo Nombre',
                'Apelllido',
                'Segundo Apellido',
                'Razón Social',
                'Nombre Comercial',
                'Teléfono1',
                'Teléfono2',
                'Celular',
                'Email',
                'Ciudad',
                'Dirección',
                'Cupo de Crédito',
                'Forma de Pago',
                'Página Web',
                'Es proveedor?' if postData['importData'] == '1' else 'Es Cliente?'
            ]

            message = []

            i = 0

            while 'import_row_' + str(i) + '[check]' in postData:
                thirdData = {}
                message = []
                key = 'import_row_' + str(i)

                if postData[key + '[check]'] == '1':
                    for column in model:
                        thirdData.update({column: str(postData[key + '['+column+']']).replace('.0','')})

                        #'type_doc',
                        if column == 'type_doc':
                            inTypeDocument = False
                            for typeDocument in TYPE_DOCUMENT:
                                if typeDocument['name'] == thirdData['type_doc']:
                                    inTypeDocument = True
                                    break

                            if inTypeDocument == False:
                                thirdData.update({column + '_error': 'El tipo de documento no se encuentra registrado'})
                                message.append('El tipo de documento no se encuentra registrado')

                        #'number_doc',
                        if column == 'number_doc':
                            if thirdData['number_doc'] != '':
                                thirdParty = models.ThirdParties.objects.filter(enterprise_id = enterpriseId, number_doc = thirdData['number_doc']).first()
                                if thirdParty != None:
                                    thirdData.update({column + '_error': 'El número de documento se encuentra registrado'})
                                    message.append('El número de documento se encuentra registrado')
                            else:
                                thirdData.update({column + '_error': 'El número de documento no puede ser vacio'})
                                message.append('El número de documento no puede ser vacio')

                        #'verification_digit',
                        if column == 'verification_digit' and thirdData['type_doc'] == 'Nit':
                            if thirdData['verification_digit'] == '':
                                thirdData.update({column + '_error': 'El dígito de verificación no puede ser vacio'})
                                message.append('El dígito de verificación no puede ser vacio')

                        #'business_name',
                        if column == 'business_name' and thirdData['type_doc'] == 'Nit':
                            if thirdData['business_name'] == '':
                                thirdData.update({column + '_error': 'La razon social no puede ser vacia'})
                                message.append('La razon social no puede ser vacia')
                            else:
                                thirdParty = models.ThirdParties.objects.filter(enterprise_id = enterpriseId, business_name = thirdData['business_name']).first()
                                if thirdParty != None:
                                    thirdData.update({column + '_error': 'La razon social se encuentra registrada'})
                                    message.append('La razon social se encuentra registrada')

                        #'first_name',
                        if column == 'first_name' and thirdData['type_doc'] != 'Nit':
                            if thirdData['first_name'] == '':
                                thirdData.update({column + '_error': 'El campo Nombre no puede ser vacio'})
                                message.append('El campo Nombre no puede ser vacio')

                        #'last_name',
                        if column == 'last_name' and thirdData['type_doc'] != 'Nit':
                            if thirdData['last_name'] == '':
                                thirdData.update({column + '_error': 'El campo Apellido no puede ser vacio'})
                                message.append('El campo Apellido no puede ser vacio')

                        #'email',
                        if column == 'email':
                            if thirdData['email'] == '':
                                thirdData.update({column + '_error': 'El email no puede ser vacio'})
                                message.append('El email no puede ser vacio')
                            else:
                                thirdParty = models.ThirdParties.objects.filter(enterprise_id = enterpriseId, email = thirdData['email']).first()
                                if thirdParty != None:
                                    thirdData.update({column + '_error': 'El email se encuentra registrado'})
                                    message.append('El email se encuentra registrado')

                        #'city_id',
                        if column == 'city_id':
                            if thirdData['city_id'] != '':
                                city = models.Cities.objects.get(id = thirdData['city_id'])
                                if city == None:
                                    thirdData.update({column + '_error': 'La ciudad no se encuentra registrada'})
                                    message.append('La ciudad no se encuentra registrada')
                            else:
                                thirdData.update({column + '_error': 'La ciudad no se encuentra registrada'})
                                message.append('La ciudad no se encuentra registrada')

                    if len(message) == 0:
                        now = UtilsCtrl.getTimeData()

                        for typeDocument in TYPE_DOCUMENT:
                            if typeDocument['name'] == thirdData['type_doc']:
                                typeDocumentId = typeDocument['id']
                                break

                        city = models.Cities.objects.get(id = thirdData['city_id'])

                        if postData['importData'] == '1':
                            thirdType = 'Client'

                            if thirdData['type'].upper() == 'SI':
                                thirdType += ' / Provider'

                        if postData['importData'] == '2':
                            thirdType = 'Provider'

                            if thirdData['type'].upper() == 'SI':
                                thirdType += ' / Client'

                        listPrice = models.ListPrices.objects.filter(enterprise_id = enterpriseId).first()
                        regimen = models.Regimen.objects.filter(enterprise_id = enterpriseId).first()
                        seller = models.User.objects.filter(rol__name = 'seller',enterprise_id = enterpriseId).first()
                        payFormat = models.PayFormats.objects.filter(enterprise_id = enterpriseId).first()

                        third = models.ThirdParties.objects.create(
                            first_name = thirdData['first_name'],
                            last_name =  thirdData['last_name'],
                            type_doc = typeDocumentId,
                            number_doc = thirdData['number_doc'],
                            phone_1 = thirdData['phone_1'],
                            phone_2 = thirdData['phone_2'],
                            cellphone = thirdData['cellphone'],
                            city_id = city.id,
                            email = thirdData['email'],
                            business_name = thirdData['business_name'],
                            regimen_id = regimen.id,
                            list_price_id = listPrice.id,
                            seller_id = seller.id,
                            pay_format_id = payFormat.id,
                            credit_coupe = int(thirdData['credit_coupe']) if thirdData['credit_coupe'] != '' else 0,
                            address = thirdData['address'],
                            enterprise_id = enterpriseId,
                            created_at = now,
                            updated_at =  now,
                            type = thirdType,
                            verification_digit = thirdData['verification_digit'],
                            trade_name = thirdData['trade_name'],
                            webpage = thirdData['webpage'],
                            name_2 = thirdData['name_2'],
                            last_2 = thirdData['last_2'],
                        )

                        third.save()

                        thirdData.update({'status': 'success'})
                        thirdData.update({'id_db': third.id})
                    else:
                        thirdData.update({'status': 'error'})
                        thirdData.update({'message': message})

                    thirdsData.append(thirdData)

                i += 1

            dataResponse = {
                'titles': titles,
                'rows': thirdsData
            }

            dataResponse.update({'data-json': json.dumps(dataResponse)})

            return dataResponse
