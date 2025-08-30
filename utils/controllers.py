from datetime import datetime, timedelta
from data import models, serializers
from users.controllers import UsersCtrl
from weasyprint import HTML
import xlsxwriter
from django.template.loader import render_to_string, get_template
from django.http import HttpResponse, JsonResponse
import io
from sipymes.settings import BILL_STATES
import json
from django.utils import timezone

def getPermissions(request,permissionsList,moduleCode = 'billingModule'):
    userId = request.session['userId']
    status = UsersCtrl.getPermissions(userId,moduleCode,permissionsList)
    return status

class UtilsCtrl:

    def getTimeData():
        data = timezone.localtime(timezone.now())
        return data

    def getBillType(billType):
        print('****** Bill Type')
        print(billType)
        btypes = [
            {'code': 'BillSale','name': 'Factura venta'},
            {'code': 'BillInvoice','name': 'Factura de compra'},
            {'code': 'CreditNote','name': 'Nota Crédito'},
            {'code': 'DebitNote','name': 'Nota Débito'},
            {'code': 'Income','name': 'Comprobante de Ingreso'},
            {'code': 'Expense','name': 'Comprobante de Egreso'},
            {'code': 'StockAdj','name': 'Ajuste de Inventario'},
            {'code': 'AccountRecord','name': 'Nota Contable'},
        ]

        for btype in btypes:
            if btype['code'] == billType:
                return btype['name']

        return 'No name'
    
    def getBillTypeCode(bill):
        billType = ''
        billCode = ''
        billUrl = ''

        if bill.type == 'BillSale':
            billType = 'Factura de Venta'
            billCode = bill.code
            billUrl = '/billing/bill_sales/' + str(bill.id)
            if bill.prefix != None:
                billCode = bill.prefix.prefix + ' ' + bill.code

        if bill.type == 'BillInvoice':
            billType = 'Factura de Compra'
            billCode = bill.code
            billUrl = '/billing/bill_invoices/' + str(bill.id)
            prefix = models.PrefixBill.objects.filter(bill_id = bill.id).first()
            if prefix != None:
                billCode = prefix.prefix + ' ' + bill.code
        
        if bill.type == 'BillQuotation':
            billType = 'Cotización'
            billCode = bill.code
            billUrl = '/billing/bill_quotations/' + str(bill.id)
            prefix = models.PrefixBill.objects.filter(bill_id = bill.id).first()
            if prefix != None:
                billCode = prefix.prefix + ' ' + bill.code

        if bill.type == 'Income':
            billType = 'Comprobante de Ingreso'
            billCode = 'CI ' + bill.code
            billUrl = '/clients/incomes/' + str(bill.id) + '/show' 

        if bill.type == 'Expense':
            billType = 'Comprobante de Egreso'
            billCode = 'CE ' + bill.code
            billUrl = '/providers/expenses/' + str(bill.id) + '/show' 

        if bill.type == 'CreditNote':
            billType = 'Nota Crédito Cliente'
            billCode = 'NC ' + bill.code
            billUrl = '/clients/credit_notes/' + str(bill.id) + '/show' 

        if bill.type == 'DebitNote':
            billType = 'Nota Débito Cliente'
            billCode = 'ND ' + bill.code
            billUrl = '/clients/debit_notes/' + str(bill.id) + '/show' 

        if bill.type == 'DebitNoteProvider':
            billType = 'Nota Débito Proveedor'
            billCode = 'ND ' + bill.code
            billUrl = '/providers/debit_notes/' + str(bill.id) + '/show' 

        if bill.type == 'CreditNoteProvider':
            billType = 'Nota Crédito Proveedor'
            billCode = bill.code
            billUrl = '/providers/credit_notes/' + str(bill.id) + '/show' 
            prefix = models.PrefixBill.objects.filter(bill_id = bill).first()
            if prefix != None:
                billCode = prefix.prefix + ' ' + bill.code
        
        if bill.type == 'StockAdj':
            billType = 'Ajuste de Inventario'
            billCode = 'AI ' + bill.code
            billUrl = '/stocks/adjustment/' + str(bill.id) + '/show' 

        if bill.type == 'AccountRecord':
            billType = 'Resgistro de Cuenta'
            billCode = 'RC' + bill.code
            billUrl = '/accounts/records/' + str(bill.id) + '/show' 

        if bill.type == 'SaleReferral':
            billType = 'Remisión de Venta'
            billCode = bill.code
            billUrl = '/billing/sales_referral/' + str(bill.id)
            prefix = models.PrefixBill.objects.filter(bill_id = bill.id).first()
            if prefix != None:
                billCode = prefix.prefix + ' ' + bill.code

        return {'billType': billType, 'billCode': billCode, 'billUrl': billUrl}

    def getBillUrls(request, bill):
        billUrlShow = '#'
        billUrlEdit = '#'
        billDirectUrl = '#'

        if bill.type == 'BillSale':

            billUrlShow = '/billing/bill_sales/' + str(bill.id)
            billUrlEdit = '/billing/bill_sales/' + str(bill.id) + '/edit'

            billDirectUrl = '/billing/bill_sales?page=1&bill_code=' + bill.code

        if bill.type == 'BillInvoice':

            billUrlShow = '/billing/bill_invoices/' + str(bill.id)
            billUrlEdit = '/billing/bill_invoices/' + str(bill.id) + '/edit'

            billDirectUrl = '/billing/bill_invoices?page=1&bill_code=' + bill.code

        if bill.type == 'Income':

            billUrlShow = '/clients/incomes/' + str(bill.id) + '/show'
            billUrlEdit = '/clients/incomes/' + str(bill.id) + '/edit'

            billDirectUrl = '/clients/incomes?page=1&bill_code=' + bill.code

        if bill.type == 'Expense':

            billUrlShow = '/providers/expenses/' + str(bill.id) + '/show'
            billUrlEdit = '/providers/expenses/' + str(bill.id) + '/edit'

            billDirectUrl = '/providers/expenses?page=1&bill_code=' + bill.code

        if bill.type == 'CreditNote':

            billUrlShow = '/clients/credit_notes/' + str(bill.id) + '/show'
            billUrlEdit = '#'
            billDirectUrl = '/clients/credit_notes?page=1&note_code=' + bill.code

        #if bill.type == 'DebitNote':

        if bill.type == 'CreditNoteProvider':

            billUrlShow = '/providers/credit_notes/' + str(bill.id) + '/show'
            billUrlEdit = '#'
            billDirectUrl = '/providers/credit_notes?page=1&note_code=' + bill.code

        #if bill.type == 'DebitNoteProvider':

        if bill.type == 'StockAdj':

            billUrlShow = '/stock/adjustment/' + str(bill.id) + '/show'
            billUrlEdit = '#'
            billDirectUrl = '/stock/adjustment?page=1&code=' + bill.code

        return {'billUrlShow': billUrlShow, 'billUrlEdit': billUrlEdit, 'billDirectUrl': billDirectUrl}

    def isFloat(value):
        try:
            float(value)
            return True
        except Exception as e:
            return False
    
    def moneyFormatter(value,countDecimals):
        value = round(value,int(countDecimals))
        valueFormated = str(value)

        commaPos = valueFormated.find('.')

        if commaPos == -1 :
            valueFormated += '.'

            for n in range(0,int(countDecimals)) :
                valueFormated += '0'
        else:
            diff = len(valueFormated) - 1 - commaPos  
            decimalsToAdd = int(countDecimals) - diff

            for n in range(0,decimalsToAdd):
                valueFormated += '0'

        commaPos = valueFormated.find('.')
        i = len(valueFormated) - 1
        n = 0
        valueTemp = ''
        while i >= 0:
            if i >= commaPos:
                valueTemp = valueFormated[i] + valueTemp
            else:
                n += 1
                valueTemp = valueFormated[i] + valueTemp
                if i > 0 and valueFormated[i-1] != '-':
                    if n == 3 and i > 0:
                        valueTemp = ',' + valueTemp
                        n = 0

            i -= 1 

        valueFormated = valueTemp

        return valueFormated
    
    def exportToPdf(title,template,data):
        now = UtilsCtrl.getTimeData()
        strToday = now.strftime("%Y%m%d")
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename=' + title + strToday + '.pdf'

        html_string = render_to_string(template,data)
        html = HTML(string=html_string)
        result = html.write_pdf()
        response.write(result)

        return response


    def exportToXlsx(title,columns,rows):
        today = datetime.now()
        strToday = today.strftime("%Y%m%d")

        output = io.BytesIO()
        wb = xlsxwriter.Workbook(output)
        ws = wb.add_worksheet(title)
        cell_format = wb.add_format({'bold': True})

        row_num = 0
        col_num = 0

        for column in columns:
            ws.write(row_num, col_num, column, cell_format)
            col_num += 1
        
        for row in rows:
            row_num += 1            
            col_num = 0
            for col_num in range(len(row)):
                ws.write(row_num, col_num, row[col_num])
        
        wb.close()
        output.seek(0)

        response = HttpResponse(output,content_type='application/ms-excel')
        response['Content-Disposition'] = 'attachment; filename="'+title+strToday+'.xlsx"'

        return response
    
    def statusTranslate(status):
        if status in BILL_STATES:
            return BILL_STATES[status]
        
        return 'Estado no disponible'

    def siimpleDateFormatter(date, typeDate):
        if typeDate == 'date':
            return "{0:%Y-%m-%d}".format(date)

        if typeDate == 'dateTime':
            return "{0:%Y-%m-%d %H:%M}".format(timezone.localtime(date))

        if typeDate == 'time':
            return "{0:%H:%M:%S}".format(date)
    
    def getThirdName(third):
        if third != None:
            if third.type_doc == 4:
                if third.trade_name.replace(' ','') != '':
                    return third.trade_name
                else:
                    return third.business_name
        
            return third.first_name + ' ' +third.last_name
        
        return 'N/A'


    def getCountDecimals(enterpriseId):
        countDecimals = models.Configs.objects.filter(type_config = 1, enterprise_id = enterpriseId).first()

        return int(countDecimals.value)
    
    def getThirdsList(enterpriseId, thirdType = None):
        thirds = models.ThirdParties.objects.filter(enterprise_id = enterpriseId)

        if thirdType != None:
            thirds = thirds.filter(type__icontains = thirdType)

        thirdsData = []

        for third in thirds:

            thirdSerialized = serializers.ThirdPartiesSerializer(third)

            thirdsData.append({
                'id': third.id,
                'name': UtilsCtrl.getThirdName(third),
                'number_doc': third.number_doc,
                'json':json.dumps(thirdSerialized.data)
            })

        return thirdsData
    
    def documentTypesByTypeBill(typeBill):
        list = {
            #'4':'Factura de Venta',
            '6':'Factura de Compra',
            '8':'Nota Crédito',
            '9':'Nota Débito',
            '10':'Comprobante de Ingreso',
            '11':'Comprobante de Egreso',
            '12':'Ajuste de Inventarios',
            '13':'Nota Contable',
            '14':'Remisión de Venta',
            '15':'Documento Soporte',
        }
        return list[str(typeBill)] if str(typeBill) in list else None

    @classmethod
    def find_document_type_by_id(cls, document_id, document_list):
        for document in document_list:
            if document['id'] == document_id:
                return document['name']
        return None
