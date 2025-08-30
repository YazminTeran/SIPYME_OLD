from data import models

class AccountsCtrl:

    def getAccountBalance(accountType,accountId,filters,balanceType):

        if accountType == 'class':
            accountMovements = models.AccountMovements.objects.filter(puc_class_id = accountId)

        if accountType == 'group':
            accountMovements = models.AccountMovements.objects.filter(puc_group_id = accountId)
        
        if accountType == 'account':
            accountMovements = models.AccountMovements.objects.filter(puc_account_id = accountId)

        if accountType == 'subAccount':
            accountMovements = models.AccountMovements.objects.filter(puc_sub_account_id = accountId)

        if accountType == 'auxAccount':
            accountMovements = models.AccountMovements.objects.filter(puc_third_account_id = accountId)

        if filters['start_date'] != '':
            start_date = filters['start_date'] 
            accountMovements = accountMovements.filter(created_at__gte = start_date)

        if filters['end_date'] != '':
            end_date = filters['end_date'] 
            accountMovements = accountMovements.filter(created_at__lte = end_date)
        
        debit = 0
        credit = 0
        balance = 0

        for accountMovement in accountMovements:
            debit += accountMovement.value_debit
            credit += accountMovement.value_credit
        
        if balanceType == 'sales':
            balance = credit - debit

        if balanceType == 'balance':
            balance = debit - credit 

        return balance


