from django.db.models.signals import post_save, m2m_changed, pre_save
from django.dispatch import receiver
from data import models
from django.core.exceptions import ValidationError

@receiver(m2m_changed, sender=models.MembershipPlan.modules.through)
def updateMembershipModulePermissions(sender, instance, action, pk_set, **kwargs):

    if action=='post_add':
        newModules = models.Modules.objects.filter(id__in=pk_set)
        enterprisesMembershipList = models.EnterpriseMembership.objects.filter(membership_plan = instance.id) 
        for enterpriseMembership in enterprisesMembershipList:
            rolsEnterprise = models.Rols.objects.filter(enterprise_id = enterpriseMembership.enterprise_id)

            for rol in rolsEnterprise:
                for module in newModules:
                    rolPermission = models.RolPermissions.objects.filter(rol_id = rol.id, module_id=module.id).first()
                    if rolPermission == None:
                        if rol.name == 'admin':
                            models.RolPermissions.objects.create(
                                module_id = module.id,
                                rol_id = rol.id,
                                on_access = True,
                                on_create = True,
                                on_edit = True,
                                on_show = True,
                                on_delete = True 
                            )
                        else:
                            models.RolPermissions.objects.create(
                                module_id = module.id,
                                rol_id = rol.id,
                                on_access = False,
                                on_create = False,
                                on_edit = False,
                                on_show = False,
                                on_delete = False
                            )

    if action=='post_remove':
        removedModules = models.Modules.objects.filter(id__in=pk_set)
        enterprisesMembershipList = models.EnterpriseMembership.objects.filter(membership_plan = instance.id) 
        for enterpriseMembership in enterprisesMembershipList:
            rolsEnterprise = models.Rols.objects.filter(enterprise_id = enterpriseMembership.enterprise_id)

            for rol in rolsEnterprise:
                for module in removedModules:
                    rolPermission = models.RolPermissions.objects.filter(rol_id = rol.id, module_id=module.id).first()
                    if rolPermission:
                        rolPermission.delete()

@receiver(post_save, sender=models.User)
def usersSaveControl(sender, instance, **kwargs):

    allowedUsers = models.User.objects.filter(enterprise_id = instance.enterprise_id).exclude(name='Vendedor', last_name='General')
    enterpriseMembership = models.EnterpriseMembership.objects.filter(enterprise_id = instance.enterprise_id).first()

    if enterpriseMembership:
        enterpriseMembership.registered_users = len(allowedUsers)
        enterpriseMembership.save()

@receiver(pre_save, sender=models.Bills)
def billSavePreControl(sender, instance, **kwargs):

    if not instance.id:

        # ****** Control de registro de documentos por membresia *******
        enterpriseMembership = models.EnterpriseMembership.objects.filter(enterprise_id = instance.enterprise_id).first()
        countBills = enterpriseMembership.total_bills_count

        if enterpriseMembership and countBills >= enterpriseMembership.membership_plan.max_bills_count:
            raise ValidationError('Se ha alcanzado el limite de documentos para el plan actual de la empresa')
        
        if enterpriseMembership:

            if instance.type == 'BillSale':
                totalBillsAmount = float(enterpriseMembership.total_bills_amount) + instance.total

                if totalBillsAmount > enterpriseMembership.membership_plan.max_bills_amount:
                    raise ValidationError('Se ha alcanzado el limite de facturación para el plan actual de la empresa')


@receiver(post_save, sender=models.Bills)
def billSavePostControl(sender, instance, **kwargs):

    enterpriseMembership = models.EnterpriseMembership.objects.filter(enterprise_id = instance.enterprise_id).first()
    countBills = enterpriseMembership.total_bills_count

    if enterpriseMembership:
        enterpriseMembership.total_bills_count = countBills + 1 

        if instance.type == 'BillSale':
            enterpriseMembership.total_bills_amount = float(enterpriseMembership.total_bills_amount) + instance.total

        enterpriseMembership.save()
