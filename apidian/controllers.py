from data import models
from apidian.services import ServicesApidian
from apidian.strings import Strings
from sipymes.settings import NOTE_CONCEPTS
from utils.controllers import UtilsCtrl
import pprint

class ApiDianCtrl:

    @classmethod
    def billDataGenerate(cls, billId,enterpriseId):

        bill = models.Bills.objects.get(id = billId)
        enterprise = models.Enterprises.objects.get(id = enterpriseId)

        billDate = str(bill.created_at.date())
        billTime = str(bill.created_at.time())[0:8]
        billNumber = int(bill.code) + 990000000
        billDateDue = str(bill.date_due)

        third = bill.third_party
        billServices = models.ServiceBills.objects.filter(bill_id = bill.id)
        totalTaxes = {}
        invoiceLines = []

        for billService in billServices:
            if billService.tax_id in totalTaxes:
                totalTaxes[billService.tax_id]['cost_price_tax'] += (billService.cost_price_tax - billService.cost_price_with_discount) * billService.count 
                totalTaxes[billService.tax_id]['taxable_base'] += billService.subtotal 
            else:
                totalTaxes[billService.tax_id] = {
                    'cost_price_tax': (billService.cost_price_tax - billService.cost_price_with_discount) * billService.count,
                    'tax_name': billService.tax_name,
                    'taxable_base': billService.sub_total,
                    'percent': billService.percentage
                } 

            taxLine = []

            if 'Excluido' not in billService.tax_name:
                taxLine.append({
                    "tax_id": 1,
                    "tax_amount": str((billService.cost_price_tax - billService.cost_price_with_discount) * billService.count),
                    "taxable_amount": str(billService.sub_total),
                    "percent": str(billService.percentage)
                })

            discountLine = []

            if billService.discount > 0:
                discountLine.append({
                    "charge_indicator": False,
                    "allowance_charge_reason": "DESCUENTO GENERAL",
                    "amount": str(billService.total / (1-billService.discount/100) - billService.total) ,
                    "base_amount": str(billService.total / (1-billService.discount/100)) 
                })

            dataInvoice = {
                "unit_measure_id": 70,
                "invoiced_quantity": str(billService.count),
                "line_extension_amount": str(billService.sub_total),
                "free_of_charge_indicator": False,
                "tax_totals": taxLine,
                "description": f"{billService.service.reference} || {billService.service.name}",
                "notes": f"{billService.service.reference} || {billService.service.name}",
                "code": billService.service.barcode,
                "type_item_identification_id": 4,
                "price_amount": str(billService.cost_price),
                "base_quantity": str(billService.count) ,
            } 

            if len(discountLine) > 0 :
                dataInvoice.update({
                    'allowance_charges': discountLine
                })

            invoiceLines.append(dataInvoice)

        totalTaxesFormatted = []
        totalTaxableBase = 0
        totalRetentions = 0
        discountRetentions = []
        taxableBase = [ bill.subtotal - bill.discount, bill.subtotal - bill.discount, 0]

        retentionsBill = models.RetentionBills.objects.filter(bill_id = bill.id)

        for key in totalTaxes:
            if "Excluido" not in totalTaxes[key]['tax_name']:
                totalTaxesFormatted.append({
                    "tax_id": 1,
                    "tax_amount": str(totalTaxes[key]['cost_price_tax']),
                    "percent": str(totalTaxes[key]['percent']),
                    "taxable_amount": str(totalTaxes[key]['taxable_base']) 
                })

                totalTaxableBase += totalTaxes[key]['taxable_base']
                taxableBase[2] += totalTaxes[key]['cost_price_tax']

        for retention in retentionsBill:
            totalRetentions += retention.value
            taxId = [ 6, 7, 5 ]

            discountRetentions.append({
                "tax_id": taxId[retention.retention_type],
                "tax_amount": str(retention.value),
                "percent": str(retention.percentaje),
                "taxable_amount": str(taxableBase[retention.retention_type]) 
            })

        resolutionNumber = bill.prefix.resolution.number_resolutions
        resolutionPrefix = bill.prefix.prefix
        payFormat = models.PayFormats.objects.get(id = bill.pay_format_id)
        #paymentMethod = models.Payments.objects.filter(bill_id = bill.id).first()

        data = {
            "number": billNumber,
            "type_document_id": Strings.typeDocumentIds['Factura de Venta Nacional'],
            "date": billDate,
            "time": billTime,
            "resolution_number": resolutionNumber,
            "prefix": resolutionPrefix,
            "notes": "PRUEBA DESDE SIPYMES",
            "disable_confirmation_text": True,
            "establishment_name": enterprise.business_name,
            "establishment_address": enterprise.address_enterprise,
            "establishment_phone": enterprise.phone_1,
            "establishment_municipality": 149,
            "establishment_email": enterprise.email_enterprise,
            "sendmail": True,
            "sendmailtome": True,
            "send_customer_credentials": True,
            "seze": "2021-2017",
            "email_cc_list": [],
            "annexes":[],
            "html_header": f'<h1 style="color: #5e9ca0;">Se&ntilde;or(es), {third.trade_name} identificado con NIT {third.number_doc}</h1><h2 style="color: #2e6c80;">Le informamos que ha recibido un documento electronico de:{enterprise.name}</h2>',
            "html_buttons": f'<table style="border-collapse: collapse; width: 100%;" border="1"><tbody><tr><td style="width: 100%;"><h2><strong><span style="color: #008080;">Puede descargar su factura mediante el siguiente enlace:</span></strong></h2></td></tr><tr><td style="width: 100%;"><h4><a href="https://45.79.28.120:4030/api/invoice/1136881880/FES-{resolutionPrefix}{billNumber}.pdf" target="_blank">Haga click aqui para descargar su factura.</a></h4></td></tr></tbody></table>',
            "html_footer": "<table style=\"border-collapse: collapse; width: 100%;\" border=\"1\"><tbody><tr><td style=\"width: 100%;\"><h2><strong><span style=\"color: #008080;\">Previamente recibio un correo con las credenciales de ingreso a la plataforma.</span></strong></h2></td></tr><tr><td style=\"width: 100%;\"><div><h4><strong>Este es un sistema autom&aacute;tico de aviso, por favor no responda este mensaje de correo.</strong></h4></div></td></tr></tbody></table>",
            "head_note": "PRUEBA DE TEXTO LIBRE QUE DEBE POSICIONARSE EN EL ENCABEZADO DE PAGINA DE LA REPRESENTACION GRAFICA DE LA FACTURA ELECTRONICA VALIDACION PREVIA DIAN",
            "foot_note": "PRUEBA DE TEXTO LIBRE QUE DEBE POSICIONARSE EN EL PIE DE PAGINA DE LA REPRESENTACION GRAFICA DE LA FACTURA ELECTRONICA VALIDACION PREVIA DIAN",
            "customer": {
                "identification_number": third.number_doc,
                "name": third.trade_name,
                "phone": third.phone_1 if third.phone_1 != '' else "000000000",
                "address": third.address,
                "email": third.email,
                "merchant_registration": "0000000-00",
                "type_document_identification_id": Strings.typeDocumentIdentificationIds[third.type_doc],
                "type_organization_id": 2,
                "type_liability_id": Strings.typeRetentionAgent[third.retention_agent_id],
                "municipality_id": 149,
                "type_regime_id": 2
            },
            "payment_form": {
                "payment_form_id": Strings.paymentFormsIds[payFormat.name],
                #"payment_method_id": Strings.paymentMethodsIds[paymentMethod.method_id],
                "payment_due_date": billDateDue,
                "duration_measure": str(payFormat.number_day)
            },  
            "legal_monetary_totals": {
                "line_extension_amount": str(bill.subtotal - bill.discount),
                "tax_exclusive_amount": str(totalTaxableBase),
                "tax_inclusive_amount": str(bill.total),
                "payable_amount": str(bill.total)
            },
            "tax_totals": totalTaxesFormatted,
            "invoice_lines": invoiceLines,
            "with_holding_tax_total": discountRetentions 
        }

        #pprint.pprint(data)

        res = ServicesApidian.sendBillSale(data)

        if res['status'] == 'success':
            bill.uuid_ei = res['uuid'] 
            bill.attached_document = res['attacheddocument']
            bill.url_invoice_attached = res['urlinvoiceattached']
            bill.status_ei = 'issued'
            bill.save()

        return True

    @classmethod
    def getLastConsecutive(cls, typeDocumentId,prefix):
        data = {
            "type_document_id": typeDocumentId,
            "prefix": prefix
        }

        res = ServicesApidian.getConsecutive(data)
        print(res)

        if typeDocumentId == 1:
            consecutive = res['number'] - 990000000
        else: 
            consecutive = res['number']

        return consecutive

    @classmethod
    def creditNoteGenerate(cls, noteId, enterpriseId):

        note = models.Bills.objects.get(id = noteId)
        bill = models.Bills.objects.get(id = note.bill_id)
        third = bill.third_party
        enterprise = models.Enterprises.objects.get(id = enterpriseId)

        code = 990000000 + int(bill.code)
        number = bill.prefix.prefix + str(code) 
        noteDate = str(note.created_at.date())
        noteTime = str(note.created_at.time())[0:8]
        concept = ''

        noteServices = models.ServiceBills.objects.filter(bill_id = note.id)
        totalTaxes = {}
        invoiceLines = []
        subtotalNote= 0
        totalNote= 0

        for noteService in noteServices:
            if noteService.count > 0:
                count = noteService.count
                subtotal = noteService.sub_total
                total = noteService.total

                subtotalNote += subtotal
                totalNote += total 

                billService = models.ServiceBills.objects.filter(bill_id = bill.id, service_id = noteService.service.id).first()

                if billService.tax_id in totalTaxes:
                    totalTaxes[billService.tax_id]['cost_price_tax'] += (billService.cost_price_tax - billService.cost_price_with_discount) * count 
                    totalTaxes[billService.tax_id]['taxable_base'] += subtotal 
                else:
                    totalTaxes[billService.tax_id] = {
                        'cost_price_tax': (billService.cost_price_tax - billService.cost_price_with_discount) * count,
                        'tax_name': billService.tax_name,
                        'taxable_base': subtotal,
                        'percent': billService.percentage
                    } 

                taxLine = []

                if 'Excluido' not in billService.tax_name:
                    taxLine.append({
                        "tax_id": 1,
                        "tax_amount": str((billService.cost_price_tax - billService.cost_price_with_discount) * count),
                        "taxable_amount": str(subtotal),
                        "percent": str(billService.percentage)
                    })

                discountLine = []

                if billService.discount > 0:
                    discountLine.append({
                        "charge_indicator": False,
                        "allowance_charge_reason": "DESCUENTO GENERAL",
                        "amount": str(total / (1-billService.discount/100) - total) ,
                        "base_amount": str(total / (1-billService.discount/100)) 
                    })

                dataInvoice = {
                    "unit_measure_id": 70,
                    "invoiced_quantity": str(count),
                    "line_extension_amount": str(subtotal),
                    "free_of_charge_indicator": False,
                    "tax_totals": taxLine,
                    "description": f"{billService.service.reference} || {billService.service.name}",
                    "notes": f"{billService.service.reference} || {billService.service.name}",
                    "code": billService.service.barcode,
                    "type_item_identification_id": 4,
                    "price_amount": str(billService.cost_price),
                    "base_quantity": str(count) ,
                } 

                if len(discountLine) > 0 :
                    dataInvoice.update({
                        'allowance_charges': discountLine
                    })

                invoiceLines.append(dataInvoice)

        # Para descuentos especiales

        if note.concept_id == 2 or note.concept_id == 1:

            billServices = models.ServiceBills.objects.filter(bill_id = bill.id)

            for billService in billServices:
                count = billService.count
                subtotal = billService.sub_total
                total = billService.total

                subtotalNote += subtotal
                totalNote += total 

                if billService.tax_id in totalTaxes:
                    totalTaxes[billService.tax_id]['cost_price_tax'] += (billService.cost_price_tax - billService.cost_price_with_discount) * count 
                    totalTaxes[billService.tax_id]['taxable_base'] += subtotal 
                else:
                    totalTaxes[billService.tax_id] = {
                        'cost_price_tax': (billService.cost_price_tax - billService.cost_price_with_discount) * count,
                        'tax_name': billService.tax_name,
                        'taxable_base': subtotal,
                        'percent': billService.percentage
                    } 

                taxLine = []

                if 'Excluido' not in billService.tax_name:
                    taxLine.append({
                        "tax_id": 1,
                        "tax_amount": str((billService.cost_price_tax - billService.cost_price_with_discount) * count),
                        "taxable_amount": str(subtotal),
                        "percent": str(billService.percentage)
                    })

                discountLine = []

                if billService.discount > 0:
                    discountLine.append({
                        "charge_indicator": False,
                        "allowance_charge_reason": "DESCUENTO GENERAL",
                        "amount": str(total / (1-billService.discount/100) - total) ,
                        "base_amount": str(total / (1-billService.discount/100)) 
                    })

                dataInvoice = {
                    "unit_measure_id": 70,
                    "invoiced_quantity": str(count),
                    "line_extension_amount": str(subtotal),
                    "free_of_charge_indicator": False,
                    "tax_totals": taxLine,
                    "description": f"{billService.service.reference} || {billService.service.name}",
                    "notes": f"{billService.service.reference} || {billService.service.name}",
                    "code": billService.service.barcode,
                    "type_item_identification_id": 4,
                    "price_amount": str(billService.cost_price),
                    "base_quantity": str(count) ,
                } 

                if len(discountLine) > 0 :
                    dataInvoice.update({
                        'allowance_charges': discountLine
                    })

                invoiceLines.append(dataInvoice)


        totalTaxesFormatted = []
        totalTaxableBase = 0
        totalRetentions = 0
        discountRetentions = []
        taxableBase = [ subtotalNote - bill.discount, subtotalNote - bill.discount, 0]

        for key in totalTaxes:
            if "Excluido" not in totalTaxes[key]['tax_name']:
                totalTaxesFormatted.append({
                    "tax_id": 1,
                    "tax_amount": str(totalTaxes[key]['cost_price_tax']),
                    "percent": str(totalTaxes[key]['percent']),
                    "taxable_amount": str(totalTaxes[key]['taxable_base']) 
                })

                totalTaxableBase += totalTaxes[key]['taxable_base']
                taxableBase[2] += totalTaxes[key]['cost_price_tax']

        for conceptNote in NOTE_CONCEPTS:
            if conceptNote['id'] == note.concept_id:
                concept = conceptNote['name']

        # Implement discounts for note concept

        globalDiscount = []

        if note.concept_id == 2:
            globalDiscount.append({
                "discount_id": 1,
                "charge_indicator": False,
                "allowance_charge_reason": "DESCUENTO ESPECIAL NOTA",
                "amount": str(note.total),
                "base_amount": str(bill.total) 
            })

        data = {
            "billing_reference": {
                "number": number,
                "uuid": bill.uuid_ei,
                "issue_date": noteDate
            },
            "discrepancyresponsecode": Strings.creditNoteDiscrepancies[note.concept_id],
            "discrepancyresponsedescription": f"PRUEBA NOTA CREDITO POR CONCEPTO: {concept}",
            "notes": f"PRUEBA NOTA CREDITO POR CONCEPTO: {concept}",
            "resolution_number": "18760000001",
            "prefix": "NC",
            "number": note.code,
            "type_document_id": 4,
            "date": noteDate,
            "time": noteTime,
            "establishment_name": enterprise.business_name,
            "establishment_address": enterprise.address_enterprise,
            "establishment_phone": enterprise.phone_1,
            "establishment_municipality": 149,
            "sendmail": True,
            "sendmailtome": True,
            "seze": "2021-2017",
            "head_note": "PRUEBA DE TEXTO LIBRE QUE DEBE POSICIONARSE EN EL ENCABEZADO DE PAGINA DE LA REPRESENTACION GRAFICA DE LA FACTURA ELECTRONICA VALIDACION PREVIA DIAN",
            "foot_note": "PRUEBA DE TEXTO LIBRE QUE DEBE POSICIONARSE EN EL ENCABEZADO DE PAGINA DE LA REPRESENTACION GRAFICA DE LA FACTURA ELECTRONICA VALIDACION PREVIA DIAN",
            "customer": {
                "identification_number": third.number_doc,
                "name": third.trade_name,
                "phone": third.phone_1 if third.phone_1 != '' else "000000000",
                "address": third.address,
                "email": third.email,
                "merchant_registration": "0000000-00",
                "type_document_identification_id": Strings.typeDocumentIdentificationIds[third.type_doc],
                "type_organization_id": 2,
                "type_liability_id": Strings.typeRetentionAgent[third.retention_agent_id],
                "municipality_id": 149,
                "type_regime_id": 2
            },
            "legal_monetary_totals": {
                "line_extension_amount": str(subtotalNote - bill.discount),
                "tax_exclusive_amount": str(totalTaxableBase),
                "tax_inclusive_amount": str(totalNote),
                "payable_amount": str(totalNote)
            },
            "credit_note_lines": invoiceLines,
            "tax_totals": totalTaxesFormatted,
        }

        if len(globalDiscount) > 0:
            data.update({
                "allowance_charges": globalDiscount,
            })
            data["legal_monetary_totals"].update({
                "allowance_total_amount": str(note.total),
                "payable_amount": str(bill.total - note.total) 
            })

        print(data)

        res = ServicesApidian.sendCreditNote(data)

        if res:
            note.is_electronic_invoice = True
            note.status_ei = 'issued'
            note.uuid_ei = res['uuid'] 
            note.attached_document = res['attacheddocument']
            note.url_invoice_attached = res['urlinvoiceattached']
            note.save()

        return True

    @classmethod
    def debitNoteGenerate(cls, noteId, enterpriseId):

        note = models.Bills.objects.get(id = noteId)
        bill = models.Bills.objects.get(id = note.bill_id)
        third = bill.third_party
        enterprise = models.Enterprises.objects.get(id = enterpriseId)

        code = 990000000 + int(bill.code)
        number = bill.prefix.prefix + str(code) 
        noteDate = str(note.created_at.date())
        noteTime = str(note.created_at.time())[0:8]
        concept = 'Cambio de valor'

        noteServices = models.ServiceBills.objects.filter(bill_id = note.id)
        totalTaxes = {}
        invoiceLines = []
        subtotalNote= 0
        totalNote= 0

        for noteService in noteServices:
            if noteService.count > 0:
                count = noteService.count
                subtotal = noteService.sub_total
                total = noteService.total

                subtotalNote += subtotal
                totalNote += total 

                if noteService.tax_id in totalTaxes:
                    totalTaxes[noteService.tax_id]['cost_price_tax'] += (noteService.cost_price_tax - noteService.cost_price_with_discount) * count 
                    totalTaxes[noteService.tax_id]['taxable_base'] += subtotal 
                else:
                    totalTaxes[noteService.tax_id] = {
                        'cost_price_tax': (noteService.cost_price_tax - noteService.cost_price_with_discount) * count,
                        'tax_name': noteService.tax_name,
                        'taxable_base': subtotal,
                        'percent': noteService.percentage
                    } 

                taxLine = []

                if 'Excluido' not in noteService.tax_name:
                    taxLine.append({
                        "tax_id": 1,
                        "tax_amount": str((noteService.cost_price_tax - noteService.cost_price_with_discount) * count),
                        "taxable_amount": str(subtotal),
                        "percent": str(noteService.percentage)
                    })

                discountLine = []

                if noteService.discount > 0:
                    discountLine.append({
                        "charge_indicator": False,
                        "allowance_charge_reason": "DESCUENTO GENERAL",
                        "amount": str(total / (1-noteService.discount/100) - total) ,
                        "base_amount": str(total / (1-noteService.discount/100)) 
                    })

                dataInvoice = {
                    "unit_measure_id": 70,
                    "invoiced_quantity": str(count),
                    "line_extension_amount": str(subtotal),
                    "free_of_charge_indicator": False,
                    "tax_totals": taxLine,
                    "description": f"{noteService.service.reference} || {noteService.service.name}",
                    "notes": f"{noteService.service.reference} || {noteService.service.name}", "code": noteService.service.barcode,
                    "type_item_identification_id": 4,
                    "price_amount": str(noteService.cost_price),
                    "base_quantity": str(count) ,
                } 

                if len(discountLine) > 0 :
                    dataInvoice.update({
                        'allowance_charges': discountLine
                    })

                invoiceLines.append(dataInvoice)

        totalTaxesFormatted = []
        totalTaxableBase = 0
        totalRetentions = 0
        discountRetentions = []
        taxableBase = [ subtotalNote - note.discount, subtotalNote - note.discount, 0]

        for key in totalTaxes:
            if "Excluido" not in totalTaxes[key]['tax_name']:
                totalTaxesFormatted.append({
                    "tax_id": 1,
                    "tax_amount": str(totalTaxes[key]['cost_price_tax']),
                    "percent": str(totalTaxes[key]['percent']),
                    "taxable_amount": str(totalTaxes[key]['taxable_base']) 
                })

                totalTaxableBase += totalTaxes[key]['taxable_base']
                taxableBase[2] += totalTaxes[key]['cost_price_tax']

        data = {
            "billing_reference": {
                "number": number,
                "uuid": bill.uuid_ei,
                "issue_date": noteDate
            },
            "discrepancyresponsecode": 3,   #Por concept de cambio de valor
            "discrepancyresponsedescription": f"PRUEBA NOTA DEBITO POR CONCEPTO: {concept}",
            "notes": f"PRUEBA NOTA DEBITO POR CONCEPTO: {concept}",
            "resolution_number": "18760000001",
            "prefix": "ND",
            "number": note.code,
            "type_document_id": 5,
            "date": noteDate,
            "time": noteTime,
            "establishment_name": enterprise.business_name,
            "establishment_address": enterprise.address_enterprise,
            "establishment_phone": enterprise.phone_1,
            "establishment_municipality": 149,
            "sendmail": True,
            "sendmailtome": True,
            "seze": "2021-2017",
            "head_note": "PRUEBA DE TEXTO LIBRE QUE DEBE POSICIONARSE EN EL ENCABEZADO DE PAGINA DE LA REPRESENTACION GRAFICA DE LA FACTURA ELECTRONICA VALIDACION PREVIA DIAN",
            "foot_note": "PRUEBA DE TEXTO LIBRE QUE DEBE POSICIONARSE EN EL ENCABEZADO DE PAGINA DE LA REPRESENTACION GRAFICA DE LA FACTURA ELECTRONICA VALIDACION PREVIA DIAN",
            "customer": {
                "identification_number": third.number_doc,
                "name": third.trade_name,
                "phone": third.phone_1 if third.phone_1 != '' else "000000000",
                "address": third.address,
                "email": third.email,
                "merchant_registration": "0000000-00",
                "type_document_identification_id": Strings.typeDocumentIdentificationIds[third.type_doc],
                "type_organization_id": 2,
                "type_liability_id": Strings.typeRetentionAgent[third.retention_agent_id],
                "municipality_id": 149,
                "type_regime_id": 2
            },
            "requested_monetary_totals": {
                "line_extension_amount": str(subtotalNote - bill.discount),
                "tax_exclusive_amount": str(totalTaxableBase),
                "tax_inclusive_amount": str(totalNote),
                "payable_amount": str(totalNote)
            },
            "debit_note_lines": invoiceLines,
            "tax_totals": totalTaxesFormatted,
        }

        print(data)

        res = ServicesApidian.sendDebitNote(data)

        if res:
            note.is_electronic_invoice = True
            note.status_ei = 'issued'
            note.uuid_ei = res['uuid'] 
            note.attached_document = res['attacheddocument']
            note.url_invoice_attached = res['urlinvoiceattached']
            note.save()

        return True
    
    @classmethod
    def sendEvent(cls, billId, enterpriseId, eventId, rejectType = ''):
        bill = models.Bills.objects.get(id = billId)
        enterprise = models.Enterprises.objects.get(id = enterpriseId)

        data = {
            "event_id": str(eventId),
            "sendmail": True,
            "sendmailtome": True,
            "base64_attacheddocument": bill.attached_document,
            "base64_attacheddocument_name": bill.url_invoice_attached
        }

        if eventId == '2':
            data.update({
                'type_rejection_id': int(rejectType)
            })

        pprint.pprint(data)

        res = ServicesApidian.sendEvent(data)

        if res['status'] == 'success':
            return {
                'status': 'success',
                'message': f'Se ha registrado el evento: {Strings.billEvents[int(eventId)]}',
                'redirect_to': '/billing/bill_sales'
            }
        else:
            message = ''
            errList = str(res['message'])

            for key in Strings.errDianList:
                if key in errList:
                    message += f' {Strings.errDianList[key]}'

            if message == '':
                message = res['message']

            return {
                'status': 'error',
                'message': message,
            }

    @classmethod
    def getBillEvents(cls, billId):

        bill = models.Bills.objects.get(id = billId)

        res = ServicesApidian.getBillEvents(bill.uuid_ei)
        print(res)
        
        if 'success' not in res:
            
            data = []
            lastEvent = ''
            prefix = bill.prefix.prefix
            code = int(bill.code) + 990000000
            enterprise =  models.Enterprises.objects.get(id = bill.enterprise_id)
            numberDoc = enterprise.number_doc

            for key in res:
                if len(res[key]) > 0:
                    lastEvent = key
                    res[key][0].update({
                        'url_pdf':f'https://45.79.28.120:4030/api/invoice/{numberDoc}/EVS-{numberDoc}{prefix}{code}{key[7:10]}.pdf'
                    })
                    data.append(res[key][0])

            if lastEvent != 'message':
                bill = models.Bills.objects.get(id = billId)
                bill.status_ei = Strings.statusEventsDian[lastEvent]
                bill.save()

            return data 

        else:
            return False

    @classmethod
    def sendReceivedDocumentEvent(cls, documentId, eventId, rejectType = ''):
        document = models.ReceivedInvoices.objects.get(id = documentId)

        data = {
            "event_id": str(eventId),
            "sendmail": True,
            "sendmailtome": True,
            "base64_attacheddocument": document.file_encode,
            "base64_attacheddocument_name": document.file_name
        }

        if eventId == '2':
            data.update({
                'type_rejection_id': int(rejectType)
            })

        pprint.pprint(data)

        res = ServicesApidian.sendEvent(data)

        if res['status'] == 'success':
            return {
                'status': 'success',
                'message': f'Se ha registrado el evento: {Strings.billEvents[int(eventId)]}',
                'redirect_to': '/billing/received_documents'
            }
        else:
            message = ''
            errList = str(res['message'])

            for key in Strings.errDianList:
                if key in errList:
                    message += f' {Strings.errDianList[key]}'

            if message == '':
                message = res['message']

            return {
                'status': 'error',
                'message': message,
            }

    @classmethod
    def getReceivedDocumentsEvents(cls, documentId):

        document = models.ReceivedInvoices.objects.get(id = documentId)

        res = ServicesApidian.getBillEvents(document.uuid)

        data = []

        lastEvent = ''

        code = document.code 
        numberDoc = document.company_id 

        for key in res:
            if len(res[key]) > 0:
                lastEvent = key

                try:
                    res[key][0].update({
                        'url_pdf':f'https://45.79.28.120:4030/api/invoice/{numberDoc}/EVS-{numberDoc}{code}{key[7:10]}.pdf'
                    })
                except Exception as e:
                    pass
                data.append(res[key][0])

        if lastEvent != 'message':
            document.status_ei = Strings.statusEventsDian[lastEvent]
            document.save()

        return data

    @classmethod
    def invoiceSuppDocumentGenerate(cls, documentId):

        suppDocument = models.Bills.objects.get(id = documentId)
        enterprise = models.Enterprises.objects.get(id = suppDocument.enterprise_id) 

        number = int(suppDocument.code) + 984000000 #// just only for a test data
        obs = 'SIN OBSERVACIONES'
        resolutionNumber = suppDocument.prefix.resolution.number_resolutions if suppDocument.prefix else '18760000001'
        resolutionPrefix = suppDocument.prefix.prefix if suppDocument.prefix else 'SEDS'
        provider = suppDocument.third_party

        sellerData = {
            "identification_number": provider.number_doc,
            "dv": provider.verification_digit if provider.verification_digit != '' else '9',
            "name": UtilsCtrl.getThirdName(provider),
            "phone": provider.phone_1 if provider.phone_1 != '' else '0000000000',
            "address": provider.address,
            "email": provider.email,
            "merchant_registration": "0000-00",
            "postal_zone_code": 630001,
            "type_document_identification_id": 3,
            "type_organization_id": 2,
            "municipality_id": 820,
            "type_liability_id": 117,
            "type_regime_id": 1
        }

        payFormat = models.PayFormats.objects.get(id = suppDocument.pay_format_id)

        paymentFormData = {
            "payment_form_id": Strings.paymentFormsIds[payFormat.name],
            "payment_due_date": UtilsCtrl.siimpleDateFormatter(suppDocument.date_due, 'date'),
            "duration_measure": str(payFormat.number_day)
        }

        billServices = models.ServiceBills.objects.filter(bill_id = suppDocument.id)
        totalTaxes = {}
        invoiceLines = []

        for billService in billServices:
            costPriceWithDiscount = billService.cost_price - ( billService.cost_price * billService.discount / 100 )
            subtotal = costPriceWithDiscount * billService.count

            if billService.tax_id in totalTaxes:
                totalTaxes[billService.tax_id]['cost_price_tax'] += (billService.cost_price_tax - costPriceWithDiscount) * billService.count 
                totalTaxes[billService.tax_id]['taxable_base'] += billService.subtotal 
            else:
                totalTaxes[billService.tax_id] = {
                    'cost_price_tax': (billService.cost_price_tax - costPriceWithDiscount ) * billService.count,
                    'tax_name': billService.tax_name,
                    'taxable_base': costPriceWithDiscount * billService.count,
                    'percent': billService.percentage
                } 

            taxLine = []

            if 'Excluido' not in billService.tax_name:
                taxLine.append({
                    "tax_id": 1,
                    "tax_amount": str((billService.cost_price_tax - costPriceWithDiscount) * billService.count),
                    "taxable_amount": str(subtotal),
                    "percent": str(billService.percentage)
                })

            discountLine = []

            if billService.discount > 0:
                discountLine.append({
                    "charge_indicator": False,
                    "allowance_charge_reason": "DESCUENTO GENERAL",
                    "amount": str(billService.total / (1-billService.discount/100) - billService.total) ,
                    "base_amount": str(billService.total / (1-billService.discount/100)) 
                })

            dataInvoice = {
                "unit_measure_id": 70,
                "invoiced_quantity": str(billService.count),
                "line_extension_amount": subtotal,
                "free_of_charge_indicator": False,
                "tax_totals": taxLine,
                "description": f"{billService.service.reference} || {billService.service.name}",
                "notes": f"{billService.service.reference} || {billService.service.name}",
                "code": billService.service.barcode,
                "type_item_identification_id": 4,
                "price_amount": str(billService.cost_price),
                "base_quantity": str(billService.count) ,
                "type_generation_transmition_id": 1,
                "start_date": UtilsCtrl.siimpleDateFormatter(suppDocument.date_bill, 'date')
            } 

            if len(discountLine) > 0 :
                dataInvoice.update({
                    'allowance_charges': discountLine
                })

            invoiceLines.append(dataInvoice)

        totalTaxesFormatted = []
        totalTaxableBase = 0
        totalRetentions = 0
        discountRetentions = []
        taxableBase = [ suppDocument.subtotal - suppDocument.discount, suppDocument.subtotal - suppDocument.discount, 0]

        retentionsBill = models.RetentionBills.objects.filter(bill_id = suppDocument.id)

        for key in totalTaxes:
            if "Excluido" not in totalTaxes[key]['tax_name']:
                totalTaxesFormatted.append({
                    "tax_id": 1,
                    "tax_amount": str(totalTaxes[key]['cost_price_tax']),
                    "percent": str(totalTaxes[key]['percent']),
                    "taxable_amount": str(totalTaxes[key]['taxable_base']) 
                })

                totalTaxableBase += totalTaxes[key]['taxable_base']
                taxableBase[2] += totalTaxes[key]['cost_price_tax']

        for retention in retentionsBill:
            totalRetentions += retention.value
            taxId = [ 6, 7, 5 ]

            discountRetentions.append({
                "tax_id": taxId[retention.retention_type],
                "tax_amount": str(retention.value),
                "percent": str(retention.percentaje),
                "taxable_amount": str(taxableBase[retention.retention_type]) 
            })

        legalMonetaryTotals = {
            "line_extension_amount": str(suppDocument.subtotal - suppDocument.discount),
            "tax_exclusive_amount": str(totalTaxableBase),
            "tax_inclusive_amount": str(suppDocument.total),
            "payable_amount": str(suppDocument.total)
        }

        data = {
            "number": number,
            "type_document_id": 11,
            "date": UtilsCtrl.siimpleDateFormatter(suppDocument.date_bill, 'date'),
            "time": UtilsCtrl.siimpleDateFormatter(suppDocument.date_bill, 'time'),
            "notes": obs,
            "foot_note": "Modalidad de Emision de Facturas Electronicas: SOFTWARE PROPIO - Fabricante Software: Sipymes - Nit: 000000000-0",
            "sendmail": True,
            "sendmailtome": True,
            "resolution_number": resolutionNumber,
            "prefix": resolutionPrefix,
            "establishment_name": enterprise.name,   
            "seller": sellerData,
            "payment_form": paymentFormData,
            "legal_monetary_totals": legalMonetaryTotals,
            "tax_totals": totalTaxesFormatted,
            "invoice_lines": invoiceLines,
        }

        res = ServicesApidian.sendInvoiceSuppDocument(data)

        if res['status'] == 'success':
            suppDocument.uuid_ei = res['uuid'] 
            suppDocument.attached_document = res['attacheddocument']
            suppDocument.url_invoice_attached = res['urlinvoiceattached']
            suppDocument.status_ei = 'issued'
            suppDocument.save()

        return True
