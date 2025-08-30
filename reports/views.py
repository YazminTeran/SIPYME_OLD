from api.controllers import ApiCtrl
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.db.models import Sum
from data import models, serializers
from reports.controllers import ReportsCtrl
from utils.controllers import UtilsCtrl
from billing.controllers import BillCtrl 
from accounts.controllers import AccountsCtrl
from datetime import datetime, timedelta, date


# Create your views here.
def index(request):

    if request.method == 'GET':
        return render(request, 'reports/index.html', {'reports_ctrl': 'active'})
       

def getReport(request):

    #if not getPermissions(request,{'on_access'}):
    #    return redirect('dashboard')

    if request.method == 'GET':

        #if not getPermissions(request,{'on_access'},'clients'):
        #    return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']

        reportType = request.GET['type']

        #Informe Libro de diario (Cuentas)
        if reportType == '1':
            reportName = 'Informe de Libro Diario'
            movements = models.AccountMovements.objects.filter(enterprise_id = enterpriseId).order_by('-id')

            # >>>>>>>> FILTERS

            addedFilters = ''
            filters = {
                'start_date': '',
                'end_date': '',
                'third_id': '',
                'class_id': '',
                'group_id': '',
                'account_id': '',
                'sub_account_id': '',
                'third_account_id': '',
                'per_page': 10,
            }

            # END FILTERS <<<<<<<<<

            if 'start_date' in request.GET:
                start_date = request.GET['start_date'] 
                movements = movements.filter(created_at__gte = start_date)
                addedFilters += '&start_date='+start_date
                filters['start_date'] = start_date

            if 'end_date' in request.GET:
                end_date = request.GET['end_date'] 
                movements = movements.filter(created_at__lte = end_date)
                addedFilters += '&end_date='+end_date
                filters['end_date'] = end_date

            if 'third_id' in request.GET:
                thirdId = request.GET['third_id'] 
                movements = movements.filter(bill__third_party_id = thirdId)
                addedFilters += '&third_id='+thirdId
                filters['third_id'] = int(thirdId)

            if 'class_id' in request.GET:
                classId = request.GET['class_id'] 
                movements = movements.filter(puc_class_id = classId)
                addedFilters += '&class_id='+classId
                filters['class_id'] = int(classId)

            if 'group_id' in request.GET:
                groupId = request.GET['group_id'] 
                movements = movements.filter(puc_group_id = groupId)
                addedFilters += '&group_id='+groupId
                filters['group_id'] = int(groupId)

            if 'account_id' in request.GET:
                accountId = request.GET['account_id'] 
                movements = movements.filter(puc_account_id = accountId)
                addedFilters += '&account_id='+accountId
                filters['account_id'] = int(accountId)

            if 'sub_account_id' in request.GET:
                subAccountId = request.GET['sub_account_id'] 
                movements = movements.filter(puc_sub_account_id = subAccountId)
                addedFilters += '&sub_account_id='+subAccountId
                filters['sub_account_id'] = int(subAccountId)

            if 'third_account_id' in request.GET:
                thirdAccountId = request.GET['third_account_id'] 
                movements = movements.filter(puc_third_account_id = thirdAccountId)
                addedFilters += '&third_account_id='+thirdAccountId
                filters['third_account_id'] = int(thirdAccountId)
        
            # Calculate totals

            totalDebit = movements.aggregate(total = Sum('value_debit'))
            totalCredit = movements.aggregate(total = Sum('value_credit'))        
            totalBalance = 0

            if totalDebit['total'] != None:
                totalBalance = (totalDebit['total'] - totalCredit['total'])

            # >>>>>>>>> PAGINATION 

            page = 1
            perPage = 10

            if 'page' in request.GET:
                page = int(request.GET['page'])
        
            if 'per_page' in request.GET:
                perPage = int(request.GET['per_page'])
                addedFilters += '&per_page='+str(perPage)
                filters['per_page'] = perPage

            maxRank = page * perPage
            minRank = maxRank - perPage

            countRows = movements.count()
            totalPages = int(countRows / perPage)

            if totalPages < countRows / perPage:
                totalPages += 1

            movements = movements[minRank:maxRank]
        
            # END PAGINATION <<<<<<<<<<

            reportData = []
            for movement in movements:
                ctaCode = 0
                ctaName = '' 
                if movement.puc_third_account != None:
                    ctaCode = movement.puc_third_account.full_code
                    ctaName = movement.puc_third_account.name
                else:
                    if movement.puc_sub_account != None:
                        ctaCode = movement.puc_sub_account.full_code
                        ctaName = movement.puc_sub_account.name
                    else:
                        ctaCode = movement.puc_account.full_code
                        ctaName = movement.puc_account.name

                third = ''
                if movement.bill != None:
                    billData = UtilsCtrl.getBillTypeCode(movement.bill)
                    third = movement.bill.third_party.trade_name if movement.bill.third_party != None else ''
                else:
                    billData = {
                        'billCode': '',
                        'billType': '',
                    }

                data = {
                    'cta_code':ctaCode,
                    'cta_name':ctaName,
                    'third':third,
                    'bill_type':billData['billType'],
                    'bill_code':billData['billCode'],
                    'debit':movement.value_debit,
                    'credit':movement.value_credit,
                }

                reportData.append(data)
            
            thirds = models.ThirdParties.objects.filter(enterprise_id = enterpriseId)

            classes = models.PucClasses.objects.filter(enterprise_id = enterpriseId)
            groups = models.Groups.objects.filter(enterprise_id = enterpriseId)
            accounts = models.Accounts.objects.filter(enterprise_id = enterpriseId)
            subAccounts = models.SubAccounts.objects.filter(enterprise_id = enterpriseId)
            thirdAccounts = models.ThirdAccounts.objects.filter(enterprise_id = enterpriseId)

            return render(request,'reports/journal_book_report.html',{'reports_ctrl': 'active', 'listData': reportData, 'reportName': reportName, 'totalDebit': totalDebit,'totalCredit': totalCredit, 'totalBalance':totalBalance, 'currentPage': page, 'rangePages': range(totalPages + 2),'totalPages': totalPages, 'addedFilters': addedFilters, 'filters':filters, 'thirds': thirds, 'groups': groups, 'accounts': accounts, 'subAccounts': subAccounts,'thirdAccounts': thirdAccounts, 'classes': classes})
        
        if reportType == '2':
            reportName = 'Estado de Resultados'

            # ****** ADDED FILTERS *****

            filters = {
                'start_date': request.GET['start_date'] if 'start_date' in request.GET else '' ,
                'end_date': request.GET['end_date'] if 'end_date' in request.GET else '',
            }

            addedFilters = 'start_date=' + filters['start_date'] + '&end_date=' + filters['end_date'] 

            accountsListData = []
            accountsListData = ReportsCtrl.getIncomeStatementReportData(enterpriseId = enterpriseId, filters = filters)

            return render(request,'reports/income_statement_report.html',{'reports_ctrl': 'active', 'reportName': reportName, 'accountsList': accountsListData, 'filters': filters, 'addedFilters': addedFilters})

        if reportType == '3':
            reportName = 'Balance General'

            # ****** ADDED FILTERS *****

            filters = {
                'start_date': request.GET['start_date'] if 'start_date' in request.GET else '' ,
                'end_date': request.GET['end_date'] if 'end_date' in request.GET else '',
            }

            addedFilters = 'start_date=' + filters['start_date'] + '&end_date=' + filters['end_date'] 

            accountsListData = []
            accountsListData = ReportsCtrl.getBalanceSheetReportData(enterpriseId = enterpriseId, filters = filters)

            return render(request,'reports/balance_sheet_report.html',{'reports_ctrl': 'active', 'reportName': reportName, 'accountsList': accountsListData, 'filters': filters, 'addedFilters': addedFilters})

        if reportType == '4':
            reportName = 'Clientes / Proveedores'

            # ****** ADDED FILTERS *****

            filters = {
                'start_date': request.GET['start_date'] if 'start_date' in request.GET else '' ,
                'end_date': request.GET['end_date'] if 'end_date' in request.GET else '',
                'start_date_due': request.GET['start_date_due'] if 'start_date_due' in request.GET else '' ,
                'end_date_due': request.GET['end_date_due'] if 'end_date_due' in request.GET else '',
                'third': request.GET['third'] if 'third' in request.GET else '',
            }

            addedFilters = 'start_date=' + filters['start_date'] + '&end_date=' + filters['end_date'] 
            addedFilters += '&start_date_due=' + filters['start_date_due'] + '&end_date_due=' + filters['end_date_due'] 
            addedFilters += '&third=' + filters['third'] 

            billsList = ReportsCtrl.getClientProviderReportData(enterpriseId, filters)

            thirds = models.ThirdParties.objects.filter(enterprise_id = enterpriseId)

            thirdsData = []

            for third in thirds:

                thirdsData.append({
                    'id': third.id,
                    'name': UtilsCtrl.getThirdName(third),
                    'number_doc': third.number_doc
                })

            return render(request,'reports/clients_providers_report.html',{'reports_ctrl': 'active', 'reportName': reportName, 'billsList': billsList, 'filters': filters, 'addedFilters': addedFilters, 'thirds': thirdsData})
        
        return JsonResponse({'status': 'error'}) 

def exportReport(request):
    
    #if not getPermissions(request,{'on_access'}):
    #    return redirect('dashboard')

    if request.method == 'GET':

        #if not getPermissions(request,{'on_access'},'clients'):
        #    return redirect('dashboard')

        enterpriseId = request.session['enterpriseId']

        reportType = request.GET['type']
        reportFormat = request.GET['format']

        #Informe Libro de diario (Cuentas)
        if reportType == '1':
            reportName = 'inf-libro-de-diario'
            movements = models.AccountMovements.objects.filter(enterprise_id = enterpriseId).order_by('-id')

            # >>>>>>>> FILTERS

            addedFilters = ''
            filters = {
                'start_date': '',
                'end_date': '',
                'third_id': '',
                'class_id': '',
                'group_id': '',
                'account_id': '',
                'sub_account_id': '',
                'third_account_id': '',
                'per_page': 10,
            }

            # END FILTERS <<<<<<<<<

            if 'start_date' in request.GET:
                start_date = request.GET['start_date'] 
                movements = movements.filter(created_at__gte = start_date)
                addedFilters += '&start_date='+start_date
                filters['start_date'] = start_date

            if 'end_date' in request.GET:
                end_date = request.GET['end_date'] 
                movements = movements.filter(created_at__lte = end_date)
                addedFilters += '&end_date='+end_date
                filters['end_date'] = end_date

            if 'third_id' in request.GET:
                thirdId = request.GET['third_id'] 
                movements = movements.filter(bill__third_party_id = thirdId)
                addedFilters += '&third_id='+thirdId
                filters['third_id'] = int(thirdId)

            if 'class_id' in request.GET:
                classId = request.GET['class_id'] 
                movements = movements.filter(puc_class_id = classId)
                addedFilters += '&class_id='+classId
                filters['class_id'] = int(classId)

            if 'group_id' in request.GET:
                groupId = request.GET['group_id'] 
                movements = movements.filter(puc_group_id = groupId)
                addedFilters += '&group_id='+groupId
                filters['group_id'] = int(groupId)

            if 'account_id' in request.GET:
                accountId = request.GET['account_id'] 
                movements = movements.filter(puc_account_id = accountId)
                addedFilters += '&account_id='+accountId
                filters['account_id'] = int(accountId)

            if 'sub_account_id' in request.GET:
                subAccountId = request.GET['sub_account_id'] 
                movements = movements.filter(puc_sub_account_id = subAccountId)
                addedFilters += '&sub_account_id='+subAccountId
                filters['sub_account_id'] = int(subAccountId)

            if 'third_account_id' in request.GET:
                thirdAccountId = request.GET['third_account_id'] 
                movements = movements.filter(puc_third_account_id = thirdAccountId)
                addedFilters += '&third_account_id='+thirdAccountId
                filters['third_account_id'] = int(thirdAccountId)
        
            # Calculate totals

            totalDebit = movements.aggregate(total = Sum('value_debit'))
            totalCredit = movements.aggregate(total = Sum('value_credit'))        
            totalBalance = 0

            if totalDebit['total'] != None:
                totalBalance = (totalDebit['total'] - totalCredit['total'])

            columns = [
                'Fecha Movimiento','Código Cta Contable','Nombre Cta', 'Tercero', 'Tipo Documento', 'No Documento', 'Valor Débito', 'Valor Crédito'
            ]
            rows = []

            for movement in movements:
                ctaCode = 0
                ctaName = '' 
                if movement.puc_third_account != None:
                    ctaCode = movement.puc_third_account.full_code
                    ctaName = movement.puc_third_account.name
                else:
                    if movement.puc_sub_account != None:
                        ctaCode = movement.puc_sub_account.full_code
                        ctaName = movement.puc_sub_account.name
                    else:
                        ctaCode = movement.puc_account.full_code
                        ctaName = movement.puc_account.name
                
                third = ''
                if movement.bill != None:
                    billData = UtilsCtrl.getBillTypeCode(movement.bill)
                    third = movement.bill.third_party.trade_name if movement.bill.third_party != None else ''
                else:
                    billData = {
                        'billCode': '',
                        'billType': '',
                    }

                rows.append([
                    "{0:%Y-%m-%d %H:%M}".format(movement.created_at),
                    ctaCode,
                    ctaName,
                    third,
                    billData['billType'],
                    billData['billCode'],
                    movement.value_debit,
                    movement.value_credit,
                ])
            
            rows.append(['','','','','','','Saldo',totalBalance])

            response = BillCtrl.exportExcel(title = reportName, columns = columns, rows = rows)

            return response
        
        if reportType == '2':
            reportName = 'Estado de Resultados'

            # ****** ADDED FILTERS *****

            filters = {
                'start_date': request.GET['start_date'] if 'start_date' in request.GET else '' ,
                'end_date': request.GET['end_date'] if 'end_date' in request.GET else '',
            }

            accountsListData = []
            accountsListData = ReportsCtrl.getIncomeStatementReportData(enterpriseId = enterpriseId, filters = filters)

            if reportFormat == 'excel':
                columns = [
                    'Código','Cuenta','Saldos'
                ]
                rows = []

                for account in accountsListData:

                    rows.append([
                        account['code'],
                        account['name'],
                        '$' + account['balance']
                    ])

                #response = BillCtrl.exportExcel(title = reportName, columns = columns, rows = rows)
                response = UtilsCtrl.exportToXlsx(title = reportName.lower().replace(' ','-'), columns = columns, rows = rows)
            
            if reportFormat == 'pdf':

                response = UtilsCtrl.exportToPdf(title = reportName.lower().replace(' ','-'), template = 'reports/templates/income_statement_report.html',data = {'accountsList': accountsListData})

            return response
        
        if reportType == '3':
            reportName = 'Balance General'

            # ****** ADDED FILTERS *****

            filters = {
                'start_date': request.GET['start_date'] if 'start_date' in request.GET else '' ,
                'end_date': request.GET['end_date'] if 'end_date' in request.GET else '',
            }

            accountsListData = []
            accountsListData = ReportsCtrl.getBalanceSheetReportData(enterpriseId = enterpriseId, filters = filters)

            if reportFormat == 'excel':
                columns = [
                    'Descripción','Saldos'
                ]
                rows = []

                for account in accountsListData:

                    rows.append([
                        account['name'],
                        '$' + account['balance']
                    ])

                #response = BillCtrl.exportExcel(title = reportName, columns = columns, rows = rows)
                response = UtilsCtrl.exportToXlsx(title = reportName.lower().replace(' ','-'), columns = columns, rows = rows)
            
            if reportFormat == 'pdf':

                response = UtilsCtrl.exportToPdf(title = reportName.lower().replace(' ','-'), template = 'reports/templates/balance_sheet_report.html',data = {'accountsList': accountsListData})

            return response

        if reportType == '4':
            reportName = 'Clientes-Proveedores'

            # ****** ADDED FILTERS *****

            filters = {
                'start_date': request.GET['start_date'] if 'start_date' in request.GET else '' ,
                'end_date': request.GET['end_date'] if 'end_date' in request.GET else '',
                'start_date_due': request.GET['start_date_due'] if 'start_date_due' in request.GET else '' ,
                'end_date_due': request.GET['end_date_due'] if 'end_date_due' in request.GET else '',
                'third': request.GET['third'] if 'third' in request.GET else '',
            }

            addedFilters = 'start_date=' + filters['start_date'] + '&end_date=' + filters['end_date'] 
            addedFilters += '&start_date_due=' + filters['start_date_due'] + '&end_date_due=' + filters['end_date_due'] 
            addedFilters += '&third=' + filters['third'] 

            billsList = ReportsCtrl.getClientProviderReportData(enterpriseId, filters)

            if reportFormat == 'excel':
                columns = [
                   'FECHA', 'FECHA VENCIMIENTO FACTURA', 'N DOCUMENTO', 'TERCERO', 'FACTURA', 'TOTAL FACTURA', 'SALDO', 'ESTADO'
 
                ]

                rows = []

                for bill in billsList:
                    rows.append([
                        bill['date_bill'],
                        bill['date_due'],
                        bill['document'],
                        bill['third'],
                        bill['code'],
                        bill['total'],
                        bill['balance'],
                        bill['status'] 
                    ])

                response = UtilsCtrl.exportToXlsx(title = reportName.lower().replace(' ','-'), columns = columns, rows = rows)
            
            if reportFormat == 'pdf':

                response = UtilsCtrl.exportToPdf(title = reportName.lower().replace(' ','-'), template = 'reports/templates/clients_providers_report.html',data = {'billsList': billsList})

            return response

        return JsonResponse({'status': 'error'}) 

def reportTemplateTest(request):
        
    enterpriseId = request.session['enterpriseId']
    reportName = 'Clientes / Proveedores'

    # ****** ADDED FILTERS *****

    filters = {
        'start_date': request.GET['start_date'] if 'start_date' in request.GET else '' ,
        'end_date': request.GET['end_date'] if 'end_date' in request.GET else '',
        'start_date_due': request.GET['start_date_due'] if 'start_date_due' in request.GET else '' ,
        'end_date_due': request.GET['end_date_due'] if 'end_date_due' in request.GET else '',
        'third': request.GET['third'] if 'third' in request.GET else '',
    }

    addedFilters = 'start_date=' + filters['start_date'] + '&end_date=' + filters['end_date'] 
    addedFilters += '&start_date_due=' + filters['start_date_due'] + '&end_date_due=' + filters['end_date_due'] 
    addedFilters += '&third=' + filters['third'] 

    billsList = ReportsCtrl.getClientProviderReportData(enterpriseId, filters)

    return render(request,'reports/templates/clients_providers_report.html',{'billsList': billsList})

def salesAccountsReceivableIndex(request):

    if request.method == 'GET':

        return render(request, 'reports/sales/accounts_receivable.html', {'reportName': 'Reporte de cartera - Cuentas por cobrar'})

# REPORTE DE CARTERA  - CUENTAS POR COBRAR
def salesAccountsReceivable(request):

    if request.method == 'GET':

        enterprise_id = request.session['enterpriseId']
        count_decimals = UtilsCtrl.getCountDecimals(enterprise_id)
        report_name = ''
        data_report = []

        data_totals = {
            'total_amount': 0,
            'amount_paid': 0,
            'balance': 0,
        }

        today = date.today()
        start_date = date(today.year, today.month, 1) 
        
        # ******** FILTERS ********

        applied_filters = {
            'start_date':start_date,
            'end_date':today, 
            'start_date_due': datetime.strptime("2023-01-01", "%Y-%m-%d").date(), 
            'end_date_due': datetime.strptime("2050-01-01", "%Y-%m-%d").date(),
            'client_id': '',
            'status': '',
            'document_type': 'BillSale',
            'seller_id': '',
            'per_page': 10,
            'page': 1,
            'type': '0',
        }

        if 'start_date' in request.GET:
            filter = request.GET['start_date']
            start_date_str = filter
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            applied_filters['start_date'] = start_date

        if 'end_date' in request.GET:
            filter = request.GET['end_date']
            end_date_str = filter
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            applied_filters['end_date'] = end_date 

        if 'start_date_due' in request.GET:
            filter = request.GET['start_date_due']
            start_date_str = filter
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            applied_filters['start_date_due'] = start_date 

        if 'end_date_due' in request.GET:
            filter = request.GET['end_date_due']
            end_date_str = filter
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            applied_filters['end_date_due'] = end_date

        if 'status' in request.GET:
            filter = request.GET['status']
            applied_filters['status'] = filter 

        if 'document_type' in request.GET:
            filter = request.GET['document_type']
            applied_filters['document_type'] = filter 

        if 'type' in request.GET:
            filter = request.GET['type']
            applied_filters['type'] = filter

        sales = models.Bills.objects.filter(
            enterprise_id = enterprise_id, 
            date_bill__gte = applied_filters['start_date'],
            date_bill__lt = applied_filters['end_date'] + timedelta(days=1),
            date_due__gte = applied_filters['start_date_due'],
            date_due__lt = applied_filters['end_date_due'] + timedelta(days=1),
            status__icontains = applied_filters['status'],
            type = applied_filters['document_type'],
        )

        # ******** EXACT FILTERS ********
        
        if 'client_id' in request.GET:
            filter = request.GET['client_id']
            applied_filters['client_id'] = filter 
            sales = sales.filter(third_party_id = applied_filters['client_id'])

        if 'seller_id' in request.GET:
            filter = request.GET['seller_id']
            applied_filters['seller_id'] = filter 
            sales = sales.filter(seller_id = applied_filters['seller_id'])

        # ******** END ********

        # ********* Report of accounts receivable ********

        if applied_filters['type'] == '0':

            report_name = 'Reporte de cartera - Cuentas por cobrar'

            for sale in sales:

                document_data = UtilsCtrl.getBillTypeCode(sale)
                days = 0

                total_amount = sale.total
                amount_paid = sale.total_pay
                balance = total_amount - amount_paid 

                if balance > 0:

                    seller = ''
                    if sale.seller:
                        seller = f'{sale.seller.name if sale.seller.name else None} {sale.seller.last_name if sale.seller.last_name else None}'

                    data = {
                        'date': UtilsCtrl.siimpleDateFormatter(sale.date_bill, 'date'),
                        'date_due': UtilsCtrl.siimpleDateFormatter(sale.date_due, 'date') if sale.date_due else '',
                        'days': days,
                        'document_type': document_data['billType'],
                        'document_code': document_data['billCode'],
                        'client_name': UtilsCtrl.getThirdName(third = sale.third_party),
                        'total_amount': UtilsCtrl.moneyFormatter(total_amount, count_decimals),
                        'amount_paid': UtilsCtrl.moneyFormatter(amount_paid, count_decimals),
                        'balance': UtilsCtrl.moneyFormatter(balance, count_decimals),
                        'seller_id': sale.seller.id if sale.seller else '',
                        'seller_name': seller,
                        'url': f'/billing/bill_sales/{sale.id}'
                    }

                    data_report.append(data)

                    data_totals['total_amount'] += total_amount
                    data_totals['amount_paid'] += amount_paid 
                    data_totals['balance'] += balance 

        # ******** END MODULE ********
        
        # ********* Report of accounts receivable -- group by seller ********
        
        if applied_filters['type'] == '1':

            report_name = 'Reporte de cartera - Cuentas por cobrar - vendedor'
            
            sellers = sales.values_list('seller', flat=True).distinct()

            for seller in sellers:

                seller_sales = sales.filter(seller_id = seller)
                data_seller_sales = []
                data_seller_totals = {
                    'total_amount': 0,
                    'amount_paid': 0,
                    'balance': 0,
                }

                seller = ''

                for sale in seller_sales:

                    document_data = UtilsCtrl.getBillTypeCode(sale)
                    days = 0

                    total_amount = sale.total
                    amount_paid = sale.total_pay
                    balance = total_amount - amount_paid 

                    if balance > 0:

                        if sale.seller:
                            seller = f'{sale.seller.name if sale.seller.name else None} {sale.seller.last_name if sale.seller.last_name else None}'

                        data = {
                            'date': UtilsCtrl.siimpleDateFormatter(sale.date_bill, 'date'),
                            'date_due': UtilsCtrl.siimpleDateFormatter(sale.date_due, 'date') if sale.date_due else '',
                            'days': days,
                            'document_type': document_data['billType'],
                            'document_code': document_data['billCode'],
                            'client_name': UtilsCtrl.getThirdName(third = sale.third_party),
                            'total_amount': UtilsCtrl.moneyFormatter(total_amount, count_decimals),
                            'amount_paid': UtilsCtrl.moneyFormatter(amount_paid, count_decimals),
                            'balance': UtilsCtrl.moneyFormatter(balance, count_decimals),
                            'seller_id': sale.seller.id if sale.seller else '',
                            'seller_name': seller,
                            'url': f'/billing/bill_sales/{sale.id}'
                        }

                        data_seller_sales.append(data)

                        data_seller_totals['total_amount'] += total_amount
                        data_seller_totals['amount_paid'] += amount_paid 
                        data_seller_totals['balance'] += balance

                data_totals['total_amount'] += data_seller_totals['total_amount']
                data_totals['amount_paid'] += data_seller_totals['amount_paid']
                data_totals['balance'] += data_seller_totals['balance']

                data_seller_totals['total_amount'] = UtilsCtrl.moneyFormatter(data_seller_totals['total_amount'], count_decimals)
                data_seller_totals['amount_paid'] = UtilsCtrl.moneyFormatter(data_seller_totals['amount_paid'], count_decimals)
                data_seller_totals['balance'] = UtilsCtrl.moneyFormatter(data_seller_totals['balance'], count_decimals)

                data_seller = {
                    'id': seller,
                    'name': seller,
                    'sales': data_seller_sales,
                    'totals': data_seller_totals
                }

                data_report.append(data_seller)

        # ******** END MODULE ********

        # ********* Report of accounts receivable -- group by client ********
        
        if applied_filters['type'] == '2':

            report_name = 'Reporte de cartera - Cuentas por cobrar - cliente'
            
            clients = sales.values_list('third_party', flat=True).distinct()

            for client in clients:

                client_sales = sales.filter(third_party_id = client)
                data_client_sales = []
                data_client_totals = {
                    'total_amount': 0,
                    'amount_paid': 0,
                    'balance': 0,
                }

                for sale in client_sales:

                    document_data = UtilsCtrl.getBillTypeCode(sale)
                    days = 0

                    total_amount = sale.total
                    amount_paid = sale.total_pay
                    balance = total_amount - amount_paid 

                    if balance > 0:

                        seller = ''
                        if sale.seller:
                            seller = f'{sale.seller.name if sale.seller.name else None} {sale.seller.last_name if sale.seller.last_name else None}'

                        data = {
                            'date': UtilsCtrl.siimpleDateFormatter(sale.date_bill, 'date'),
                            'date_due': UtilsCtrl.siimpleDateFormatter(sale.date_due, 'date') if sale.date_due else '',
                            'days': days,
                            'document_type': document_data['billType'],
                            'document_code': document_data['billCode'],
                            'client_name': UtilsCtrl.getThirdName(third = sale.third_party),
                            'total_amount': UtilsCtrl.moneyFormatter(total_amount, count_decimals),
                            'amount_paid': UtilsCtrl.moneyFormatter(amount_paid, count_decimals),
                            'balance': UtilsCtrl.moneyFormatter(balance, count_decimals),
                            'seller_id': sale.seller.id if sale.seller else '',
                            'seller_name': seller,
                            'url': f'/billing/bill_sales/{sale.id}'
                        }

                        data_client_sales.append(data)

                        data_client_totals['total_amount'] += total_amount
                        data_client_totals['amount_paid'] += amount_paid 
                        data_client_totals['balance'] += balance

                data_totals['total_amount'] += data_client_totals['total_amount']
                data_totals['amount_paid'] += data_client_totals['amount_paid']
                data_totals['balance'] += data_client_totals['balance']

                data_client_totals['total_amount'] = UtilsCtrl.moneyFormatter(data_client_totals['total_amount'], count_decimals)
                data_client_totals['amount_paid'] = UtilsCtrl.moneyFormatter(data_client_totals['amount_paid'], count_decimals)
                data_client_totals['balance'] = UtilsCtrl.moneyFormatter(data_client_totals['balance'], count_decimals)

                third = models.ThirdParties.objects.get(id = client)

                data_client = {
                    'id': client,
                    'name': UtilsCtrl.getThirdName(third),
                    'sales': data_client_sales,
                    'totals': data_client_totals
                }

                data_report.append(data_client)


        # ******** END MODULE ********

        # ********* PAGINATION *********

        page = 1
        per_page = 10

        if 'page' in request.GET:
            page = int(request.GET['page'])

        if 'per_page' in request.GET:
            per_page = int(request.GET['per_page'])
            applied_filters['per_page'] = per_page

        max_rank = page * per_page
        min_rank = max_rank - per_page

        count_rows = len(data_report)
        total_pages = int(count_rows / per_page)

        if total_pages < count_rows / per_page:
            total_pages += 1

        data_report = data_report[min_rank:max_rank]

        # ********* END *********

        data_totals['total_amount'] = UtilsCtrl.moneyFormatter(data_totals['total_amount'], count_decimals)
        data_totals['amount_paid'] = UtilsCtrl.moneyFormatter(data_totals['amount_paid'], count_decimals)
        data_totals['balance'] = UtilsCtrl.moneyFormatter(data_totals['balance'], count_decimals)

        return JsonResponse(
            {
                'name': report_name,
                'data': data_report,
                'data_totals':data_totals,
                'applied_filters': applied_filters
            },
            status = 200
        )

def purchasesAccountsPayableIndex(request):

    if request.method == 'GET':

        return render(request, '', {})

# REPORTE DE CARTERA  - CUENTAS POR PAGAR 
def purchasesAccountsPayable(request):

    if request.method == 'GET':
        
        enterprise_id = request.session['enterpriseId']
        count_decimals = UtilsCtrl.getCountDecimals(enterprise_id)
        report_name = ''
        data_report = []

        data_totals = {
            'total_amount': 0,
            'amount_paid': 0,
            'balance': 0,
        }

        today = date.today()
        start_date = date(today.year, today.month, 1) 
        
        # ******** FILTERS ********

        applied_filters = {
            'start_date':start_date,
            'end_date':today, 
            'start_date_due': datetime.strptime("2023-01-01", "%Y-%m-%d").date(), 
            'end_date_due': datetime.strptime("2050-01-01", "%Y-%m-%d").date(),
            'provider_id': '',
            'status': '',
            'document_type': 'BillInvoice',
            'per_page': 10,
            'page': 1,
            'type': '0',
        }

        if 'start_date' in request.GET:
            filter = request.GET['start_date']
            start_date_str = filter
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            applied_filters['start_date'] = start_date

        if 'end_date' in request.GET:
            filter = request.GET['end_date']
            end_date_str = filter
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            applied_filters['end_date'] = end_date 

        if 'start_date_due' in request.GET:
            filter = request.GET['start_date_due']
            start_date_str = filter
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            applied_filters['start_date_due'] = start_date 

        if 'end_date_due' in request.GET:
            filter = request.GET['end_date_due']
            end_date_str = filter
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            applied_filters['end_date_due'] = end_date

        if 'status' in request.GET:
            filter = request.GET['status']
            applied_filters['status'] = filter 

        if 'document_type' in request.GET:
            filter = request.GET['document_type']
            applied_filters['document_type'] = filter 

        if 'type' in request.GET:
            filter = request.GET['type']
            applied_filters['type'] = filter

        purchases = models.Bills.objects.filter(
            enterprise_id = enterprise_id, 
            date_bill__gte = applied_filters['start_date'],
            date_bill__lt = applied_filters['end_date'] + timedelta(days=1),
            date_due__gte = applied_filters['start_date_due'],
            date_due__lt = applied_filters['end_date_due'] + timedelta(days=1),
            status__icontains = applied_filters['status'],
            type = applied_filters['document_type'],
        )

        # ******** EXACT FILTERS ********
        
        if 'provider_id' in request.GET:
            filter = request.GET['provider_id']
            applied_filters['provider_id'] = filter 
            purchases = purchases.filter(third_party_id = applied_filters['provider_id'])

        # ******** END ********

        # ********* Report of accounts payable ********

        if applied_filters['type'] == '0':

            report_name = 'Reporte de cartera - Cuentas por pagar'

            for purchase in purchases:

                document_data = UtilsCtrl.getBillTypeCode(purchase)
                days = 0

                total_amount = purchase.total
                amount_paid = purchase.total_pay
                balance = total_amount - amount_paid 

                if balance > 0:

                    data = {
                        'date': UtilsCtrl.siimpleDateFormatter(purchase.date_bill, 'date'),
                        'date_due': UtilsCtrl.siimpleDateFormatter(purchase.date_due, 'date') if purchase.date_due else '',
                        'days': days,
                        'document_type': document_data['billType'],
                        'document_code': document_data['billCode'],
                        'client_name': UtilsCtrl.getThirdName(third = purchase.third_party),
                        'total_amount': UtilsCtrl.moneyFormatter(total_amount, count_decimals),
                        'amount_paid': UtilsCtrl.moneyFormatter(amount_paid, count_decimals),
                        'balance': UtilsCtrl.moneyFormatter(balance, count_decimals),
                        'seller_id': purchase.seller.id if purchase.seller else '',
                    }

                    data_report.append(data)

                    data_totals['total_amount'] += total_amount
                    data_totals['amount_paid'] += amount_paid 
                    data_totals['balance'] += balance 

        # ******** END MODULE ********
        
        # ********* Report of accounts payable -- group by provider ********
        
        if applied_filters['type'] == '1':

            report_name = 'Reporte de cartera - Cuentas por pagar - proveedor'
            
            providers = purchases.values_list('third_party', flat=True).distinct()

            for provider in providers:

                provider_purchases = purchases.filter(third_party_id = provider)
                data_provider_purchases = []
                data_provider_totals = {
                    'total_amount': 0,
                    'amount_paid': 0,
                    'balance': 0,
                }

                for purchase in provider_purchases:

                    document_data = UtilsCtrl.getBillTypeCode(purchase)
                    days = 0

                    total_amount = purchase.total
                    amount_paid = purchase.total_pay
                    balance = total_amount - amount_paid 

                    if balance > 0:

                        data = {
                            'date': UtilsCtrl.siimpleDateFormatter(purchase.date_bill, 'date'),
                            'date_due': UtilsCtrl.siimpleDateFormatter(purchase.date_due, 'date') if purchase.date_due else '',
                            'days': days,
                            'document_type': document_data['billType'],
                            'document_code': document_data['billCode'],
                            'provider_name': UtilsCtrl.getThirdName(third = purchase.third_party),
                            'total_amount': UtilsCtrl.moneyFormatter(total_amount, count_decimals),
                            'amount_paid': UtilsCtrl.moneyFormatter(amount_paid, count_decimals),
                            'balance': UtilsCtrl.moneyFormatter(balance, count_decimals),
                            'seller_id': purchase.seller.id if purchase.seller else '',
                        }

                        data_provider_purchases.append(data)

                        data_provider_totals['total_amount'] += total_amount
                        data_provider_totals['amount_paid'] += amount_paid 
                        data_provider_totals['balance'] += balance

                data_totals['total_amount'] += data_provider_totals['total_amount']
                data_totals['amount_paid'] += data_provider_totals['amount_paid']
                data_totals['balance'] += data_provider_totals['balance']

                data_provider_totals['total_amount'] = UtilsCtrl.moneyFormatter(data_provider_totals['total_amount'], count_decimals)
                data_provider_totals['amount_paid'] = UtilsCtrl.moneyFormatter(data_provider_totals['amount_paid'], count_decimals)
                data_provider_totals['balance'] = UtilsCtrl.moneyFormatter(data_provider_totals['balance'], count_decimals)

                third = models.ThirdParties.objects.get(id = provider)

                data_provider = {
                    'id': provider,
                    'name': UtilsCtrl.getThirdName(third),
                    'sales': data_provider_purchases,
                    'totals': data_provider_totals
                }

                data_report.append(data_provider)


        # ******** END MODULE ********

        # ********* PAGINATION *********

        page = 1
        per_page = 10

        if 'page' in request.GET:
            page = int(request.GET['page'])

        if 'per_page' in request.GET:
            per_page = int(request.GET['per_page'])
            applied_filters['per_page'] = per_page

        max_rank = page * per_page
        min_rank = max_rank - per_page

        count_rows = len(data_report)
        total_pages = int(count_rows / per_page)

        if total_pages < count_rows / per_page:
            total_pages += 1

        data_report = data_report[min_rank:max_rank]

        # ********* END *********

        data_totals['total_amount'] = UtilsCtrl.moneyFormatter(data_totals['total_amount'], count_decimals)
        data_totals['amount_paid'] = UtilsCtrl.moneyFormatter(data_totals['amount_paid'], count_decimals)
        data_totals['balance'] = UtilsCtrl.moneyFormatter(data_totals['balance'], count_decimals)

        return JsonResponse(
            {
                'name': report_name,
                'data': data_report,
                'data_totals':data_totals,
                'applied_filters': applied_filters
            },
            status = 200
        )


def inventoryReport(request):

    if request.method == 'GET':

        return JsonResponse(
            {
                'message': 'It Works !!!'
            },
            status = 200
        )
