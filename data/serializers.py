from dataclasses import fields
from pyexpat import model
from rest_framework import serializers
from data import models

class UsersSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.User
        fields = '__all__'

class EnterprisesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Enterprises
        fields = '__all__'

class ServicesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Services
        fields = '__all__'

class ConfigsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Configs
        fields = '__all__'

class TaxesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Taxes
        fields = '__all__'

class FamiliesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Families
        fields = '__all__'

class UnitsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Units
        fields = '__all__'

class SectionsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Sections
        fields = '__all__'

class ThirdPartiesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.ThirdParties
        fields = '__all__'

class RegimenSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Regimen
        fields = '__all__'

class ListPricesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.ListPrices
        fields = '__all__'

class PayFormatsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.PayFormats
        fields = '__all__'

class RolsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Rols
        fields = '__all__'

class BillsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Bills
        fields = '__all__'

class ResolutionsCodesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.ResolutionsCodes
        fields = '__all__'

class ResolutionsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Resolutions
        fields = '__all__'

class ConfigResolutionsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.ConfigResolutions
        fields = '__all__'
    
class ConsecutivesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Consecutives
        fields = '__all__'

class ListPriceValuesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.ListPriceValues
        fields = '__all__'

class ServiceBillsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.ServiceBills
        fields = '__all__'

class PayFormatsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.PayFormats
        fields = '__all__'

class RetentionsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Retentions
        fields = '__all__'

class RetentionBillsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.RetentionBills
        fields = '__all__'

class PrefixBillSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.PrefixBill
        fields = '__all__'

class GroupsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Groups
        fields = '__all__'

class AccountsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Accounts
        fields = '__all__'

class SubAccountsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.SubAccounts
        fields = '__all__'

class ThirdAccountsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.ThirdAccounts
        fields = '__all__'

class AccountMovementsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.AccountMovements
        fields = '__all__'

class StocksSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Stocks
        fields = '__all__'

class StockMovementsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.stockMovements
        fields = '__all__'

class CitiesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Cities
        fields = '__all__'

class DepartmentsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Departments
        fields = '__all__'

class PaymentsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Payments
        fields = '__all__'

class ModulesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.Modules
        fields = '__all__'

class RolPermissionsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.RolPermissions
        fields = '__all__'

class EmpleoyeeSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.empleoyee
        fields = '__all__'

class PayrollSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.payroll
        fields = '__all__'

class WarehousesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.WareHouses
        fields = '__all__'

class CashRegistersSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.CashRegisters
        fields = '__all__'

class CashRegisterCashersSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.CashRegisterCashers
        fields = '__all__'

class ReceivedInvoicesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.ReceivedInvoices
        fields = '__all__'

class PredAccountSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.PredAccount
        fields = '__all__'

class MovementTypesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.MovementType
        fields = '__all__'

class AccountProductGroupSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.AccountsProductGroup
        fields = '__all__'

class CashRegisterReconciliationSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.CashRegisterReconciliation
        fields = '__all__'

class TaxLiabilitiesSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.TaxLiabilities
        fields = '__all__'

class TaxObligationsSerializer(serializers.ModelSerializer):

    class Meta:
        model = models.TaxObligations
        fields = '__all__'
