from django.contrib import admin
from .models import Enterprises, User, Modules, MembershipPlan, EnterpriseMembership, EnterpriseMembershipLog, RolPermissions, Rols, MovementType, PredAccount

class EnterprisesModel(admin.ModelAdmin):

    list_display = ( 
        'id', 
        'name', 
        'number_doc', 
        'business_name' 
    )

class UsersModel(admin.ModelAdmin):

    list_display = (
        'email', 
        'fullname', 
        'last_name', 
        'rol_name', 
        'enterprise_name'
    )

    def rol_name(self, obj):
        return obj.rol.name if obj.rol else ''

    def enterprise_name(self, obj):
        return obj.enterprise.name if obj.enterprise else ''

    def fullname(self, obj):
        return f'{obj.name} {obj.last_name if obj.last_name else ""}'

class ModulesModel(admin.ModelAdmin):

    list_display = ( 
        'name', 
        'parent_name', 
        'tree'
    )

    list_filter= ( 'parent', )

    def parent_name(self, obj):
        return f'{obj.parent.name if obj.parent else ""}'  

    def tree(self, obj):
        return f'{obj.parent.name if obj.parent else ""}{" >> " if obj.parent else ""}{obj.name}'  

class MembershipPlansModel(admin.ModelAdmin):

    list_display = (
        'id',
        'plan_name',
        'plan_price',
        'allowed_users',
        'active'
    )

class EnterpriseMembershipsModel(admin.ModelAdmin):

    list_display = (
        'enterprise', 
        'membership_plan', 
        'start_date', 
        'end_date', 
        'days_remaining', 
        'registered_users'
    )

    readonly_fields = ('end_date','days_remaining','registered_users', 'total_bills_count', 'total_bills_amount')

    list_filter = (
        'enterprise', 
        'membership_plan', 
        'start_date', 
        'end_date', 
        'days_remaining', 
        'registered_users'
    )

class EnterpriseMembershipLogsModel(admin.ModelAdmin):

    list_display = (
        'enterprise', 
        'membership_plan', 
        'start_date', 
        'end_date', 
        'payment_date', 
        'plan_price'
    )

    list_filter = (
        'enterprise', 
        'membership_plan', 
        'start_date', 
        'end_date', 
        'payment_date', 
        'plan_price'
    )

class RolPermissionsModel(admin.ModelAdmin):

    list_display = (
        'rol_id',
        'rol',
        'enterprise_id',
        'enterprise',
        'module',
        'on_access', 
        'on_create', 
        'on_edit', 
        'on_show', 
        'on_delete'
    )

    list_filter = ('rol__id','rol__enterprise_id')

    def enterprise(self, obj):
        enterprise = Enterprises.objects.get(id=obj.rol.enterprise_id)
        return enterprise

    def enterprise_id(self, obj):
        return obj.rol.enterprise_id

class RolsModels(admin.ModelAdmin):

    list_display = (
        'name',
        'is_admin',
        'enterprise'
    )

    def enterprise(self, obj):
        enterprise = Enterprises.objects.get(id=obj.enterprise_id)
        return enterprise

class MovementsTypeModels(admin.ModelAdmin):

    list_display = (
        'name',
        'sub_account',
        'aux_account',
    )

class PredAccountsModels(admin.ModelAdmin):

    list_display = (
        'sub_account', 
        'aux_account', 
        'movement_type', 
        'enterprise', 
    )

admin.site.register(Enterprises, EnterprisesModel)
admin.site.register(User , UsersModel)
admin.site.register(Modules, ModulesModel)
admin.site.register(MembershipPlan, MembershipPlansModel)
admin.site.register(EnterpriseMembership, EnterpriseMembershipsModel)
admin.site.register(EnterpriseMembershipLog, EnterpriseMembershipLogsModel)
admin.site.register(RolPermissions, RolPermissionsModel)
admin.site.register(Rols, RolsModels)
admin.site.register(MovementType, MovementsTypeModels)
admin.site.register(PredAccount, PredAccountsModels)
