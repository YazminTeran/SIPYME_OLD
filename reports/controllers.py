from data import models
from accounts.controllers import AccountsCtrl
from utils.controllers import UtilsCtrl

class ReportsCtrl:

    def getIncomeStatementReportData(enterpriseId,filters):
        
        accountsListData = []
        balanceType = 'sales'

        # ***** Ingresos Operacionales Account ******

        accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = 41,accountCodeExcludeBalance = True, accountsListData = accountsListData, typeAccount = 'group', filters = filters, balanceType = balanceType)

        # ***** Costo Mercancia Vendida Account *****

        accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = 6135,accountCodeExcludeBalance = False, accountsListData = accountsListData, typeAccount = 'account', filters = filters, balanceType = balanceType)

        # ****** Utilidad Bruta en Ventas Account *****

        balance = 0

        for account in accountsListData:

            accountsRequired = {
                '4135',
                '4175',
                '6135',
            }

            if(account['code'] in accountsRequired):
                balance += float(account['balance']) if account['balance'] != '' else 0

        accountsListData.append({
            'id': '',
            'name': 'Utilidad Bruta en Ventas',
            'code': '',
            'type': 'group',
            'balance': balance,  
        })

        # ****** Gastos Operacionales Account' ******

        accountsListData.append({
            'id': '',
            'name': 'Gastos Operacionales',
            'code': '',
            'type': 'group',
            'balance': '',  
        })

        # ****** Gastos Operacionales de Admon Account *****

        accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = 51,accountCodeExcludeBalance = False, accountsListData = accountsListData, typeAccount = 'group', filters = filters, balanceType = balanceType)

        # ****** Gastos Operacionales de Ventas ******

        accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = 52,accountCodeExcludeBalance = False, accountsListData = accountsListData, typeAccount = 'group', filters = filters, balanceType = balanceType)

        # ****** Resultado Operacional ******

        balance = 0

        for account in accountsListData:

            accountsRequired = {
                '51',
                '52'
            }

            if(account['code'] in accountsRequired or account['name'] == 'Utilidad Bruta en Ventas'):
                balance += float(account['balance']) if account['balance'] != '' else 0

        accountsListData.append({
            'id': '',
            'name': 'Resultado Operacional',
            'code': '',
            'type': 'group',
            'balance': balance,  
        })

        # ****** Ingresos No Operacionales Account ******

        accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = 42,accountCodeExcludeBalance = False, accountsListData = accountsListData, typeAccount = 'group', filters = filters, balanceType = balanceType)
    
        # ****** Gastos No Operacionales Account ******

        accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = 53,accountCodeExcludeBalance = False, accountsListData = accountsListData, typeAccount = 'group', filters = filters, balanceType = balanceType)

        # ****** Utilidad Antes de Impuestos ******

        balance = 0

        for account in accountsListData:

            if(account['code'] == '42' or account['code'] == '53' or account['name'] == 'Resultado Operacional'):
                balance += float(account['balance']) if account['balance'] != '' else 0

        accountsListData.append({
            'id': '',
            'name': 'Utilidad Antes de Impuestos',
            'code': '',
            'type': 'group',
            'balance': balance,  
        })

        # ****** Impuesto Sobre las Ventas ******

        accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = 2408,accountCodeExcludeBalance = False, accountsListData = accountsListData, typeAccount = 'account', filters = filters, balanceType = balanceType)

        # ****** Utilidad del Ejercicio ******

        balance = 0

        for account in accountsListData:

            if(account['code'] == '2408' or account['name'] == 'Utilidad Antes de Impuestos'):
                balance += float(account['balance']) if account['balance'] != '' else 0
    
        accountsListData.append({
            'id': '',
            'name': 'Utilidad del ejercicio',
            'code': '',
            'type': 'group',
            'balance': balance,
        })

        countDecimals = models.Configs.objects.filter(type_config = 1, enterprise_id = enterpriseId).first()

        accountsTemp = []

        for account in accountsListData:
            account['balance'] = UtilsCtrl.moneyFormatter(account['balance'],int(countDecimals.value)) if account['balance'] != '' else ''
            accountsTemp.append(account)
    
        accountsListData = accountsTemp

        return accountsListData

    def getAccountReportData(enterpriseId,accountId,accountCodeExcludeBalance,accountsListData,typeAccount,filters,balanceType):

        if typeAccount == 'group':

            group = models.Groups.objects.filter(enterprise_id = enterpriseId, full_code = accountId).first()
            balanceGroup = AccountsCtrl.getAccountBalance(accountType = 'group', accountId = group.id, filters = filters, balanceType = balanceType)
            accounts = models.Accounts.objects.filter(group_id = group.id)

            dataToList = {
                'id': group.id,
                'name': group.name,
                'code': group.full_code,
                'type': 'group',
                'balance': balanceGroup if accountCodeExcludeBalance == False else '',  
                'hiddenBalance': balanceGroup if accountCodeExcludeBalance == True else '',  
            } 

            accountsListData.append(dataToList)

            for account in accounts:

                balanceAccount = AccountsCtrl.getAccountBalance(accountType = 'account', accountId = account.id,filters = filters, balanceType = balanceType)

                dataToList = {
                    'id': account.id,
                    'name': account.name,
                    'code': account.full_code,
                    'type': 'account',
                    'balance': balanceAccount
                } 

                accountsListData.append(dataToList)
        
        if typeAccount == 'account':

            account = models.Accounts.objects.filter(full_code = accountId, enterprise_id = enterpriseId).first()

            balanceAccount = AccountsCtrl.getAccountBalance(accountType = 'account', accountId = account.id, filters = filters, balanceType = balanceType)

            dataToList = {
                'id': account.id,
                'name': account.name,
                'code': account.full_code,
                'type': 'account',
                'balance': balanceAccount
            } 

            accountsListData.append(dataToList)

        if typeAccount == 'subAccount':

            subAccount = models.SubAccounts.objects.filter(full_code = accountId, enterprise_id = enterpriseId).first()

            balanceAccount = AccountsCtrl.getAccountBalance(accountType = 'subAccount', accountId = subAccount.id, filters = filters, balanceType = balanceType)

            dataToList = {
                'id': subAccount.id,
                'name': subAccount.name,
                'code': subAccount.full_code,
                'type': 'subAccount',
                'balance': balanceAccount
            } 

            accountsListData.append(dataToList)

        if typeAccount == 'onlyGroup':

            group = models.Groups.objects.filter(enterprise_id = enterpriseId, full_code = accountId).first()
            balanceGroup = AccountsCtrl.getAccountBalance(accountType = 'group', accountId = group.id, filters = filters, balanceType = balanceType)

            dataToList = {
                'id': group.id,
                'name': group.name,
                'code': group.full_code,
                'type': 'group',
                'balance': balanceGroup if accountCodeExcludeBalance == False else '',  
                'hiddenBalance': balanceGroup if accountCodeExcludeBalance == True else '',  
            } 

            accountsListData.append(dataToList)
        
        if typeAccount == 'onlyClass':

            pucClass = models.PucClasses.objects.filter(enterprise_id = enterpriseId, code = accountId).first()
            balanceClass = AccountsCtrl.getAccountBalance(accountType = 'class', accountId = pucClass.id, filters = filters, balanceType = balanceType)

            dataToList = {
                'id': pucClass.id,
                'name': pucClass.name,
                'code': pucClass.code,
                'type': 'class',
                'balance': balanceClass if accountCodeExcludeBalance == False else '',  
                'hiddenBalance': balanceClass if accountCodeExcludeBalance == True else '',  
            } 

            accountsListData.append(dataToList)

        return accountsListData

    def getBalanceSheetReportData(enterpriseId,filters):
        
        accountsListData = []
        balanceType = 'balance'

        # ***** Activos ******

        accountsListData.append({
            'id': '',
            'name': 'Activos',
            'code': '',
            'type': 'group',
            'balance': '',  
        })

        # ***** Activo Corriente ******

        accountsListData.append({
            'id': '',
            'name': 'Activo Corriente',
            'code': '',
            'type': 'group',
            'balance': '',  
        })

        # ***** Disponible ******

        accountsListData.append({
            'id': '',
            'name': 'Disponible',
            'code': '',
            'type': 'group',
            'balance': '',  
        })

        # ***** Activo Accounts ******

        accountsList = {
            '110510',
            '110505',
        }

        for account in accountsList:

            accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = account,accountCodeExcludeBalance = False, accountsListData = accountsListData, typeAccount = 'subAccount', filters = filters, balanceType = balanceType)
        
        accountsList = {
            '1110',#Bancos
            '1305',#Clientes
            '1435',#Mcias No
        }

        for account in accountsList:

            accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = account,accountCodeExcludeBalance = False, accountsListData = accountsListData, typeAccount = 'account', filters = filters, balanceType = balanceType)

        # ****** Total Activo Corriente ******

        balance = 0

        for account in accountsListData:

            accountsRequired = {
                '110510',
                '110505',
                '1110',#Bancos
                '1305',#Clientes
                '1435',#Mcias No
            }

            if account['code'] in accountsRequired:
                balance += account['balance']
        
        accountsListData.append({
            'id': '',
            'name': 'Total Activo Corriente',
            'code': '',
            'type': 'group',
            'balance': balance,  
        })   

        # ****** Activo no corriente ******

        accountsListData.append({
            'id': '',
            'name': 'Activo no Corriente',
            'code': '',
            'type': 'group',
            'balance': '',  
        })   

        # ****** Propiedad, planta y equipo ******

        accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = '15',accountCodeExcludeBalance = True, accountsListData = accountsListData, typeAccount = 'group', filters = filters, balanceType = balanceType)

        # ****** Total activo no corriente ******

        balance = 0

        for account in accountsListData:

            if account['code'] == '15':
                balance += account['hiddenBalance']
        
        accountsListData.append({
            'id': '',
            'name': 'Total Activo no Corriente',
            'code': '',
            'type': 'group',
            'balance': balance,  
        })

        # ****** Total Activo ******

        balance = 0

        for account in accountsListData:

            if account['name'] == 'Total Activo Corriente' or account['name'] == 'Total Activo no Corriente':
                balance += account['balance']
        
        accountsListData.append({
            'id': '',
            'name': 'Total Activo',
            'code': '',
            'type': 'group',
            'balance': balance,  
        })

        # ****** Pasivo ******

        accountsListData.append({
            'id': '',
            'name': 'Pasivo',
            'code': '',
            'type': 'group',
            'balance': '',  
        })

        # ****** Pasivo Corriente ******

        accountsListData.append({
            'id': '',
            'name': 'Pasivo Corriente',
            'code': '',
            'type': 'group',
            'balance': 0,  
        })

        # ****** Proveedores ******

        accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = '22',accountCodeExcludeBalance = False, accountsListData = accountsListData, typeAccount = 'onlyGroup', filters = filters, balanceType = balanceType)

        # ****** Update pasivo corriente ******

        balance = 0

        for account in accountsListData:
            
            accountsRequired = {
                '22',
            }

            if account['code'] in accountsRequired:
                balance += account['balance']
        
        for account in accountsListData:

            if account['name'] == 'Pasivo Corriente':
                account.update({'balance': balance})
        
        # ****** Obligaciones Laborales ******

        accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = '25',accountCodeExcludeBalance = False, accountsListData = accountsListData, typeAccount = 'group', filters = filters, balanceType = balanceType)

        # ****** Pasivo no Corriente ******

        accountsListData.append({
            'id': '',
            'name': 'Pasivo no Corriente',
            'code': '',
            'type': 'group',
            'balance': 0,  
        })

        # ****** Total Pasivo ******

        balance = 0

        for account in accountsListData:

            accountsRequired = {
                'Pasivo Corriente',
                'Pasivo no Corriente'
            }

            if account['code'] == '25' or account['name'] in accountsRequired:
                balance += account['balance']

        accountsListData.append({
            'id': '',
            'name': 'Total Pasivo',
            'code': '',
            'type': 'group',
            'balance': balance,  
        })

        # ****** Patrimonio ******
        
        accountsListData.append({
            'id': '',
            'name': 'Patrimonio',
            'code': '',
            'type': 'group',
            'balance': 0,  
        })

        # ****** Capital Subscrito y pagado *****

        accountsListData = ReportsCtrl.getAccountReportData(enterpriseId = enterpriseId,accountId = '3105',accountCodeExcludeBalance = False, accountsListData = accountsListData, typeAccount = 'account', filters = filters, balanceType = balanceType)

        # ****** Superavit de capital ******

        accountsListData.append({
            'id': '',
            'name': 'Superavit de Capital',
            'code': '',
            'type': 'group',
            'balance': '',  
        })

        # ****** Valorizaciones ******

        accountsListData.append({
            'id': '',
            'name': 'Valorizaciones',
            'code': '',
            'type': 'group',
            'balance': '',  
        })

        # ****** Total Pasivo + Patrimonio ******

        balance = 0

        for account in accountsListData:

            accountsRequired = {
                'Total Pasivo',
                'Patrimonio'
            }

            if account['name'] in accountsRequired:
                balance += account['balance']
        
        accountsListData.append({
            'id': '',
            'name': 'Total Pasivo + Patrimonio',
            'code': '',
            'type': 'group',
            'balance': balance,  
        })

        # ****** Values Formating ******

        countDecimals = models.Configs.objects.filter(type_config = 1, enterprise_id = enterpriseId).first()

        accountsTemp = []

        for account in accountsListData:
            account['balance'] = UtilsCtrl.moneyFormatter(account['balance'],int(countDecimals.value)) if account['balance'] != '' else ''
            accountsTemp.append(account)
    
        accountsListData = accountsTemp

        return accountsListData
    
    def getClientProviderReportData(enterpriseId, filters):

        bills = models.Bills.objects.filter(enterprise_id =enterpriseId, type = 'BillSale' ) | models.Bills.objects.filter(enterprise_id =enterpriseId, type = 'BIllInvoice')
        bills.order_by('date_due')

        # ****** Filters ******

        billsTemp = models.Bills()

        if filters['start_date'] != '':
            start_date = filters['start_date'] 
            bills = bills.filter(created_at__gte = start_date)

        if filters['end_date'] != '':
            end_date = filters['end_date'] 
            bills = bills.filter(created_at__lte = end_date)

        if filters['start_date_due'] != '':
            start_date_due = filters['start_date_due'] 
            bills = bills.filter(date_due__gte = start_date_due)

        if filters['end_date_due'] != '':
            end_date_due = filters['end_date_due'] 
            bills = bills.filter(date_due__lte = end_date_due)

        if filters['third'] != '':
            third = filters['third'] 
            bills = bills.filter(third_party_id = third)

        billsListData = []

        for bill in bills:

            billInfo = UtilsCtrl.getBillTypeCode(bill = bill)

            balance = bill.total - bill.total_pay

            billData = {
                'date_bill': bill.date_bill,
                'date_due': bill.date_due,
                'document': bill.third_party.number_doc,
                'third':UtilsCtrl.getThirdName(bill.third_party),
                'code':billInfo['billCode'],
                'total':bill.total,
                'balance': balance,
                'status': UtilsCtrl.statusTranslate(bill.status) 
            }

            billsListData.append(billData)

        # ****** Values Formating ******

        countDecimals = models.Configs.objects.filter(type_config = 1, enterprise_id = enterpriseId).first()

        billsTemp = []

        for bill in billsListData:
            bill['balance'] = UtilsCtrl.moneyFormatter(bill['balance'],int(countDecimals.value))
            bill['total'] = UtilsCtrl.moneyFormatter(bill['total'],int(countDecimals.value))
            bill['date_bill'] = UtilsCtrl.siimpleDateFormatter(bill['date_bill'], 'date')
            bill['date_due'] = UtilsCtrl.siimpleDateFormatter(bill['date_due'], 'date')
            billsTemp.append(bill)
    
        billsListData = billsTemp 

        return billsListData 
