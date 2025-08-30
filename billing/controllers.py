from django.http import HttpResponse
import billing
from data import models, serializers
from datetime import datetime, timedelta
from utils.controllers import UtilsCtrl
import xlwt
import base64
import xml.etree.ElementTree as ET

class BillCtrl:

    def thirdaccountMovementRegistry(fullCode, enterpriseId, valueDebit, valueCredit, billId, state):
            
        now = UtilsCtrl.getTimeData()
        pucThirdAccount = models.ThirdAccounts.objects.filter(full_code = fullCode, enterprise_id = enterpriseId).first()
        pucSubAccount = models.SubAccounts.objects.get(id = pucThirdAccount.sub_account_id)
        pucAccount = models.Accounts.objects.get(id = pucSubAccount.account_id)
        pucGroup = models.Groups.objects.get(id = pucAccount.group_id)
        pucClass = models.PucClasses.objects.get(id = pucGroup.puc_class_id)

        accountMovement = {
            'puc_class': pucClass.id, 
            'puc_group': pucGroup.id, 
            'puc_account': pucAccount.id,
            'puc_sub_account': pucSubAccount.id, 
            'puc_third_account': pucThirdAccount.id, 
            'value_debit': valueDebit, 
            'value_credit': valueCredit,
            'bill': billId,
            'enterprise': enterpriseId,
            'created_at': now, 
            'updated_at': now,
            'state': state, 
        }

        accountMovementSerializer = serializers.AccountMovementsSerializer(data = accountMovement)

        if accountMovementSerializer.is_valid():
            accountMovementSerializer.save()
            print('>>>>>>>>> REGISTERED <<<<<<<<<')
        else :
            print(accountMovementSerializer.errors)

        return True

    def subaccountMovementRegistry(fullCode, enterpriseId, valueDebit, valueCredit, billId, state, concept = ''):
            
        now = UtilsCtrl.getTimeData()
        pucSubAccount = models.SubAccounts.objects.filter(full_code = fullCode, enterprise_id = enterpriseId).first()
        pucAccount = models.Accounts.objects.get(id = pucSubAccount.account_id)
        pucGroup = models.Groups.objects.get(id = pucAccount.group_id)
        pucClass = models.PucClasses.objects.get(id = pucGroup.puc_class_id)

        accountMovement = {
            'puc_class': pucClass.id, 
            'puc_group': pucGroup.id, 
            'puc_account': pucAccount.id,
            'puc_sub_account': pucSubAccount.id, 
            'value_debit': valueDebit, 
            'value_credit': valueCredit,
            'bill': billId,
            'enterprise': enterpriseId,
            'created_at': now, 
            'updated_at': now,
            'state': state, 
            'concept': concept,
        }

        accountMovementSerializer = serializers.AccountMovementsSerializer(data = accountMovement)

        if accountMovementSerializer.is_valid():
            accountMovementSerializer.save()
            print('>>>>>>>>> REGISTERED <<<<<<<<<')
        else :
            print(accountMovementSerializer.errors)

        return True

    def accountMovementRegistry(fullCode, enterpriseId, valueDebit, valueCredit, billId, state, concept = ''):
            
        now = UtilsCtrl.getTimeData()
        pucAccount = models.Accounts.objects.filter(full_code = fullCode, enterprise_id = enterpriseId).first()
        pucGroup = models.Groups.objects.get(id = pucAccount.group_id)
        pucClass = models.PucClasses.objects.get(id = pucGroup.puc_class_id)

        accountMovement = {
            'puc_class': pucClass.id, 
            'puc_group': pucGroup.id, 
            'puc_account': pucAccount.id,
            'value_debit': valueDebit, 
            'value_credit': valueCredit,
            'bill': billId,
            'enterprise': enterpriseId,
            'created_at': now, 
            'updated_at': now,
            'state': state, 
            'concept': concept
        }

        accountMovementSerializer = serializers.AccountMovementsSerializer(data = accountMovement)

        if accountMovementSerializer.is_valid():
            accountMovementSerializer.save()
            print('>>>>>>>>> REGISTERED <<<<<<<<<')
        else :
            print(accountMovementSerializer.errors)

        return True
    
    def exportExcel(title,columns,rows):
        today = UtilsCtrl.getTimeData()
        strToday = today.strftime("%Y%m%d")
        
        response = HttpResponse(content_type='application/ms-excel')
        response['Content-Disposition'] = 'attachment; filename="'+title+strToday+'.xls"'
        wb = xlwt.Workbook(encoding='utf-8')
        ws = wb.add_sheet(title)
        row_num = 0

        font_style = xlwt.XFStyle()
        font_style.font.bold = True

        for col_num in range(len(columns)):
            ws.write(row_num, col_num, columns[col_num], font_style)
        
        font_style = xlwt.XFStyle()

        for row in rows:
            row_num += 1            
            for col_num in range(len(row)):
                ws.write(row_num, col_num, row[col_num], font_style)
        
        wb.save(response)
        return response

    def exportExcelColumns(title,columns,rows):
        today = UtilsCtrl.getTimeData()
        strToday = today.strftime("%Y%m%d")
        
        response = HttpResponse(content_type='application/ms-excel')
        response['Content-Disposition'] = 'attachment; filename="'+title+strToday+'.xlsx"'
        wb = xlwt.Workbook(encoding='utf-8')
        ws = wb.add_sheet(title)
        row_num = 0

        font_style = xlwt.XFStyle()
        font_style.font.bold = True

        for row_column in columns:
            row_num += 1
            for col_num in range(len(row_column)):
                ws.write(row_num, col_num, row_column[col_num], font_style)
        
        font_style = xlwt.XFStyle()

        for row in rows:
            row_num += 1            
            for col_num in range(len(row)):
                ws.write(row_num, col_num, row[col_num], font_style)
        
        wb.save(response)
        return response

    def updateAcountMovement(fullCode, enterpriseId, valueDebit, valueCredit, billId, state):
            
        now = UtilsCtrl.getTimeData()
        print(fullCode)
        pucSubAccount = models.SubAccounts.objects.filter(full_code = fullCode, enterprise_id = enterpriseId).first()
        accountMovement = models.AccountMovements.objects.filter(bill_id = billId, puc_sub_account_id = pucSubAccount.id).first()

        accountMovement.value_debit = valueDebit
        accountMovement.value_credit = valueCredit
        accountMovement.updated_at = now
        accountMovement.save()

        return True

    def getBillsData(enterpriseId, filters, billType):
        bills = models.Bills.objects.filter(enterprise_id = enterpriseId, type = billType).order_by('-id')

        # ****** FILTERS ******
        
        if filters['start_date'] != '':
            start_date = filters['start_date'] 
            bills = bills.filter(date_bill__gte = start_date)

        if filters['end_date'] != '':
            end_date = filters['end_date'] 
            bills = bills.filter(date_bill__lte = end_date)

        if filters['client_id'] != '':
            clientId = filters['client_id'] 
            bills = bills.filter(third_party__id = clientId)

        if filters['status'] != '':
            status = filters['status'] 
            bills = bills.filter(status__icontains = status)

        if filters['bill_code'] != '':
            billCode = filters['bill_code'] 
            bills = bills.filter(code = billCode)

        # END FILTERS <<<<<<<<<
        
        # ********* PAGINATION 

        page = 1
        perPage = 10

        if filters['page'] != '':
            page = int(filters['page'])
        
        if filters['per_page'] != '':
            perPage = int(filters['per_page'])

        maxRank = page * perPage
        minRank = maxRank - perPage

        countRows = bills.count()
        totalPages = int(countRows / perPage)

        if totalPages < countRows / perPage:
            totalPages += 1

        bills = bills[minRank:maxRank]
        
        # END PAGINATION <<<<<<<<<<

        # ****** FORMATING ******

        billsTemp = []
        countDecimals = UtilsCtrl.getCountDecimals(enterpriseId)

        for bill in bills:
            billCode = UtilsCtrl.getBillTypeCode(bill = bill)
            relatedBillData = []

            if bill.bill_id != None:
                relatedBill = models.Bills.objects.get(id = bill.bill_id)
                relatedBillData = UtilsCtrl.getBillTypeCode(bill = relatedBill)
            
            billsTemp.append({
                'id': bill.id,
                'code': billCode['billCode'],
                'third': UtilsCtrl.getThirdName(bill.third_party) if bill.third_party != None else '',
                'date': UtilsCtrl.siimpleDateFormatter(date = bill.date_bill ,typeDate = 'date'),
                'total': UtilsCtrl.moneyFormatter(value = bill.total, countDecimals = countDecimals),
                'bill': relatedBillData['billCode'] if 'billCode' in relatedBillData else '',
                'status': UtilsCtrl.statusTranslate(bill.status)
            })
        
        bills = billsTemp

        return bills

    def getXmlBIll(document_id):
        received_document = models.ReceivedInvoices.objects.get(id = document_id)
        prefix = ''.join(filter(str.isalpha, received_document.code))
        code = ''.join(filter(str.isdigit, received_document.code))

        third = models.ThirdParties.objects.filter(number_doc = received_document.company_id).first()


        received_document_data = {
            'id': received_document.id,
            'prefix': prefix,
            'code': code,
            'third_id': third.id if third is not None else '',
            'company_name': received_document.company,
            'company_id': received_document.company_id,
            'date': UtilsCtrl.siimpleDateFormatter(received_document.date, 'date'),
        }

        xml_encoded = received_document.file_encode 
        xml_decoded = base64.b64decode(xml_encoded)
        root = ET.fromstring(xml_decoded)

        # Obtener el XML del elemento <cbc:Description>
        description_element = root.find(".//cbc:Description", {"cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"})
        xml_value = description_element.text

        root = ET.fromstring(xml_value)
        invoice_line_elements = root.findall('.//cac:InvoiceLine', namespaces={'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2'})
        items_data = []

        for invoice_line_element in invoice_line_elements:
            id = invoice_line_element.find('cbc:ID', namespaces={'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            quantity = invoice_line_element.find('cbc:InvoicedQuantity', namespaces={'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            extension_amount = invoice_line_element.find('cbc:LineExtensionAmount', namespaces={'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            free_of_charge = invoice_line_element.find('cbc:FreeOfChargeIndicator', namespaces={'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            tax_amount = invoice_line_element.find('cac:TaxTotal/cbc:TaxAmount', namespaces={'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2', 'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            tax_total = invoice_line_element.find('cac:TaxTotal/cac:TaxSubtotal/cbc:TaxableAmount', namespaces={'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2', 'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            tax_percent = invoice_line_element.find('cac:TaxTotal/cac:TaxSubtotal/cac:TaxCategory/cbc:Percent', namespaces={'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2', 'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            tax_id = invoice_line_element.find('cac:TaxTotal/cac:TaxSubtotal/cac:TaxCategory/cac:TaxScheme/cbc:ID', namespaces={'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2', 'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            tax_name = invoice_line_element.find('cac:TaxTotal/cac:TaxSubtotal/cac:TaxCategory/cac:TaxScheme/cbc:Name', namespaces={'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2', 'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            description = invoice_line_element.find('cac:Item/cbc:Description', namespaces={'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2', 'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            item_id = invoice_line_element.find('cac:Item/cac:StandardItemIdentification/cbc:ID', namespaces={'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2', 'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            price_amount = invoice_line_element.find('cac:Price/cbc:PriceAmount', namespaces={'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2', 'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})
            base_quantity = invoice_line_element.find('cac:Price/cbc:BaseQuantity', namespaces={'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2', 'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'})

            items_data.append({
                'id': id.text if id is not None else '',
                'quantity': float(quantity.text) if quantity is not None else 0,
                'extension_amount': extension_amount.text if extension_amount is not None else '',
                'free_of_charge': free_of_charge.text if free_of_charge is not None else '',
                'tax_amount': tax_amount.text if tax_amount is not None else '',
                'tax_total': tax_total.text if tax_total is not None else '',
                'tax_percent': tax_percent.text if tax_percent is not None else '',
                'tax_id': tax_id.text if tax_id is not None else '',
                'tax_name': tax_name.text if tax_name is not None else '',
                'description': description.text if description is not None else '',
                'item_id': item_id.text if item_id is not None else '',
                'price_amount': float(price_amount.text) if price_amount is not None else '',
                'base_quantity': base_quantity.text if base_quantity is not None else '',
            })

        return {
            'data': received_document_data, 
            'items': items_data
        }
