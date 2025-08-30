from django.db import models
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.utils import timezone
from memberships.controllers import MembershipsCtrl
import datetime
from django.core.exceptions import ValidationError


class Accounts(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    code = models.CharField(max_length=255, blank=True, null=True)
    group_id = models.IntegerField(blank=True, null=True)
    full_code = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    enterprise_id = models.IntegerField(blank=True, null=True)

    class Meta:
        db_table = 'accounts'

    def __str__(self):
        return self.name

class ArInternalMetadata(models.Model):
    key = models.CharField(primary_key=True, max_length=255)
    value = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ar_internal_metadata'

class Countries(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'countries'

    def __str__(self):
        return self.name

class Departments(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    country = models.ForeignKey(Countries, on_delete=models.CASCADE, null=True)
    capital = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'departments'

    def __str__(self):
        return self.name

class Cities(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    department = models.ForeignKey(Departments, on_delete=models.CASCADE, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cities'

    def __str__(self):
        return self.name


class Enterprises(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True, verbose_name='Nombre')
    type_doc = models.CharField(max_length=255, blank=True, null=True)
    number_doc = models.CharField(max_length=255, blank=True, null=True, verbose_name='Documento')
    div_doc = models.CharField(max_length=1, blank=True, null=True)
    business_name = models.CharField(max_length=255, blank=True, null=True)
    regiman_id = models.IntegerField(blank=True, null=True)
    sector = models.IntegerField(blank=True, null=True)
    tradename = models.CharField(max_length=255, blank=True, null=True)
    representative_first_name = models.CharField(max_length=255, blank=True, null=True)
    representative_second_name = models.CharField(max_length=255, blank=True, null=True)
    representative_first_surname = models.CharField(max_length=255, blank=True, null=True)
    representative_second_surname = models.CharField(max_length=255, blank=True, null=True)
    representative_type_doc = models.CharField(max_length=255, blank=True, null=True)
    representative_number_doc = models.CharField(max_length=255, blank=True, null=True)
    address_enterprise = models.CharField(max_length=255, blank=True, null=True)
    city_id = models.CharField(max_length=255, blank=True, null=True)
    email_enterprise = models.CharField(max_length=255, blank=True, null=True)
    phone_1 = models.CharField(max_length=255, blank=True, null=True)
    phone_2 = models.CharField(max_length=255, blank=True, null=True)
    cellphone = models.CharField(max_length=255, blank=True, null=True)
    webpage = models.CharField(max_length=255, blank=True, null=True)
    twitter = models.CharField(max_length=255, blank=True, null=True)
    facebook = models.CharField(max_length=255, blank=True, null=True)
    logo_document = models.CharField(max_length=255, blank=True, null=True)
    logo_pos = models.CharField(max_length=255, blank=True, null=True)
    logo_red_social = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'enterprises'
        verbose_name = 'Empresa'

    def __str__(self):
        return self.name

class Regimen(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    enterprise = models.ForeignKey(Enterprises ,on_delete = models.CASCADE, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'regimen'

    def __str__(self):
        return self.name

class ListPrices(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    margin = models.FloatField(blank=True, null=True)
    predetermined = models.IntegerField(blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'list_prices'

    def __str__(self):
        return self.name

class Rols(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    is_admin = models.IntegerField(blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'rols'
        verbose_name = 'rol'
        verbose_name_plural = 'roles'

    def __str__(self):
        return str(self.name)

class CustomUserManager(BaseUserManager):
    """custom user manager class"""
    use_in_migration = True

    def _create_user(self, email, password, **extra_fields):
        """
        Creates and saves a User with the given email and password.
        """
        if not email:
            raise ValueError('The given email must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self._create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    """ Custom user model class"""
    email = models.EmailField(unique=True, default='')
    name = models.CharField(max_length=50, blank=False)
    last_name = models.CharField(max_length=255, blank=True, null=True)
    rol = models.ForeignKey(Rols, on_delete=models.CASCADE, blank=True, null=True)
    enterprise = models.ForeignKey(Enterprises, on_delete=models.CASCADE, blank=True, null=True)
    reset_password = models.CharField(max_length=16,default=None,blank=True,null=True)
    is_superadmin = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)
    jwt = models.CharField(max_length=254,default=None,blank=True,null=True)
    jwt_updated_at = models.DateTimeField(default=None,blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']
    objects = CustomUserManager()

    def clean(self):

        # ****** Control de registro de usuarios por membresia *******
        if not self.id:
            allowedUsers = len(User.objects.filter(enterprise_id = self.enterprise_id).exclude(name='Vendedor', last_name='General'))
            enterpriseMembership = EnterpriseMembership.objects.filter(enterprise_id = self.enterprise_id).first()
            if enterpriseMembership and allowedUsers >= enterpriseMembership.membership_plan.allowed_users:
                raise ValidationError('Se ha alcanzado el limite de usuarios para el plan actual de la empresa')

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    def __str__(self):
        return self.email

class PayFormats(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    is_admin = models.IntegerField(blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    number_day = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'pay_formats'

    def __str__(self):
        return self.name

class TaxLiabilities(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tax_liabilities'

    def __str__(self):
        return self.name

class TaxObligations(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tax_obligations'

    def __str__(self):
        return self.name

class ThirdParties(models.Model):
    id = models.BigAutoField(primary_key=True)
    first_name = models.CharField(max_length=255, blank=True, null=True)
    last_name = models.CharField(max_length=255, blank=True, null=True)
    type_doc = models.IntegerField(blank=True, null=True)
    number_doc = models.CharField(max_length=255, blank=True, null=True)
    verification_digit = models.CharField(max_length=4, blank=True, null=True, default='')
    phone_1 = models.CharField(max_length=255, blank=True, null=True)
    phone_2 = models.CharField(max_length=255, blank=True, null=True)
    cellphone = models.CharField(max_length=255, blank=True, null=True)
    city = models.ForeignKey(Cities, on_delete = models.CASCADE, blank=True, null=True)
    email = models.CharField(max_length=255, blank=True, null=True)
    business_name = models.CharField(max_length=255, blank=True, null=True)
    trade_name = models.CharField(max_length=255, blank=True, null=True, default='')
    regimen = models.ForeignKey(Regimen, on_delete = models.CASCADE, blank=True, null=True)
    list_price = models.ForeignKey(ListPrices, on_delete = models.CASCADE, blank=True, null=True)
    observation = models.TextField(blank=True, null=True)
    seller = models.ForeignKey(User, on_delete = models.CASCADE, blank=True, null=True)
    pay_format = models.ForeignKey(PayFormats, on_delete = models.CASCADE, blank=True, null=True)
    credit_coupe = models.FloatField(blank=True, null=True)
    webpage = models.CharField(max_length=255, blank=True, null=True)
    twitter = models.CharField(max_length=255, blank=True, null=True)
    facebook = models.CharField(max_length=255, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    enterprise = models.ForeignKey(Enterprises, on_delete = models.CASCADE, blank=True, null=True)
    name_2 = models.CharField(max_length=255, blank=True, null=True)
    last_2 = models.CharField(max_length=255, blank=True, null=True)
    retention_agent_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    type = models.CharField(max_length=255, blank=True, null=True)
    is_available = models.BooleanField(default=True)
    legal_status = models.IntegerField(blank=True, null=True, default=1)
    tax_liability = models.ForeignKey(TaxLiabilities, on_delete = models.CASCADE, blank=True, null=True)
    tax_obligations = models.ManyToManyField(TaxObligations)

    class Meta:
        db_table = 'third_parties'

    def __str__(self):
        return f'{self.first_name} {self.last_name if self.last_name else ""}'

class Resolutions(models.Model):
    id = models.BigAutoField(primary_key=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    required = models.IntegerField(blank=True, null=True)
    number_resolutions = models.CharField(max_length=255, blank=True, null=True)
    date = models.DateField(blank=True, null=True)
    date_expiration = models.DateField(blank=True, null=True)
    state = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    predefined = models.BooleanField(default=False, blank=False, null=False)

    class Meta:
        db_table = 'resolutions'

    def __str__(self):
        return self.number_resolutions


class ResolutionsCodes(models.Model):
    id = models.BigAutoField(primary_key=True)
    resolution = models.ForeignKey(Resolutions, on_delete=models.CASCADE, blank=True, null=True)
    prefix = models.CharField(max_length=255, blank=True, null=True)
    number_start = models.CharField(max_length=255, blank=True, null=True)
    number_end = models.CharField(max_length=255, blank=True, null=True)
    current_number = models.IntegerField(blank=True, null=True)
    required_ei = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    predefined = models.BooleanField(default=False, blank=False, null=False)

    class Meta:
        db_table = 'resolutions_codes'

class WareHouses(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length = 100,null = False)
    desc = models.TextField(null = True, blank=True)
    enterprise = models.ForeignKey(Enterprises, on_delete=models.CASCADE, blank=True, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'warehouses'

    def __str__(self):
        return self.name

class Bills(models.Model):
    id = models.BigAutoField(primary_key=True)
    code = models.CharField(max_length=255, blank=True, null=True)
    email = models.CharField(max_length=255, blank=True, null=True)
    code_auto = models.IntegerField(blank=True, null=True)
    third_party = models.ForeignKey(ThirdParties, on_delete=models.CASCADE, blank=True, null=True)
    status = models.CharField(max_length=255, blank=True, null=True)
    seller = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    message = models.TextField(blank=True, null=True)
    observation = models.TextField(blank=True, null=True)
    services = models.TextField(blank=True, null=True)
    date_bill = models.DateTimeField(blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    list_default_client = models.IntegerField(blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    type_bill_id = models.IntegerField(blank=True, null=True)
    prefix = models.ForeignKey(ResolutionsCodes, on_delete=models.CASCADE, blank=True, null=True)
    pay_format_id = models.IntegerField(blank=True, null=True)
    date_due = models.DateField(blank=True, null=True)
    provider_id = models.IntegerField(blank=True, null=True)
    state = models.IntegerField(blank=True, null=True)
    bill_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    type = models.CharField(max_length=255, blank=True, null=True)
    total = models.FloatField(blank=True, null=True)
    subtotal = models.FloatField(blank=True, null=True)
    discount = models.FloatField(blank=True, null=True)
    total_pay = models.FloatField(blank=True, null=True)
    taxable_base = models.FloatField(blank=True, null=True)
    concept_id = models.IntegerField(blank=True, null=True)
    warehouse = models.ForeignKey(WareHouses, on_delete=models.CASCADE, blank=True, null=True)
    is_electronic_invoice = models.BooleanField(default=False)
    status_ei = models.CharField(max_length=255, blank=True, null=True)
    uuid_ei = models.CharField(max_length=255, blank=True, null=True)
    attached_document = models.TextField(default='')
    url_invoice_attached = models.CharField(max_length=255, blank=True, null=True)

    def clean(self):

        prin('********* Hallo Clean *********')

        # ****** Control de registro de documentosdocumentos por membresia *******
        if not self.id:
            countBills = len(Bills.objects.filter(enterprise_id = self.enterprise_id))
            enterpriseMembership = EnterpriseMembership.objects.filter(enterprise_id = self.enterprise_id).first()
            print(f'{countBills} vs {enterpriseMembership.membership_plan.max_bills_count}')
            if enterpriseMembership and countBills >= enterpriseMembership.membership_plan.max_bills_count:
                raise ValidationError('Se ha alcanzado el limite de documentos para el plan actual de la empresa')

    class Meta:
        db_table = 'bills'

class ConfigResolutions(models.Model):
    id = models.BigAutoField(primary_key=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    required = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'config_resolutions'


class Configs(models.Model):
    id = models.BigAutoField(primary_key=True)
    name_config = models.CharField(max_length=255, blank=True, null=True)
    value = models.CharField(max_length=255, blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    type_config = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'configs'

    def __str__(self):
        return self.name_config


class Consecutives(models.Model):
    id = models.BigAutoField(primary_key=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    type_bill = models.IntegerField(blank=True, null=True)
    current_number = models.IntegerField(blank=True, null=True)
    prefix = models.CharField(max_length=255, blank=True, null=True)
    required_prefix = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'consecutives'

    def __str__(self):
        return self.prefix


class Contacts(models.Model):
    id = models.BigAutoField(primary_key=True)
    third_party_id = models.IntegerField(blank=True, null=True)
    first_name = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=255, blank=True, null=True)
    cellphone = models.CharField(max_length=255, blank=True, null=True)
    email = models.CharField(max_length=255, blank=True, null=True)
    twitter = models.CharField(max_length=255, blank=True, null=True)
    facebook = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'contacts'

class Sections(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    is_admin = models.IntegerField(blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sections'

    def __str__(self):
        return self.name

class Families(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    section = models.ForeignKey(Sections, on_delete=models.CASCADE, blank=True, null=True)
    is_admin = models.IntegerField(blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'families'

    def __str__(self):
        return self.name


class FileBills(models.Model):
    id = models.BigAutoField(primary_key=True)
    bill_id = models.IntegerField(blank=True, null=True)
    file_attachment = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'file_bills'


class FileImports(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    file_attachment = models.CharField(max_length=255, blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'file_imports'


class FileServices(models.Model):
    id = models.BigAutoField(primary_key=True)
    service_id = models.IntegerField(blank=True, null=True)
    file_attachment = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'file_services'

class Groups(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    code = models.CharField(max_length=255, blank=True, null=True)
    puc_class_id = models.IntegerField(blank=True, null=True)
    full_code = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    enterprise_id = models.IntegerField(blank=True, null=True)

    class Meta:
        db_table = 'groups'

class ListPriceMovements(models.Model):
    id = models.BigAutoField(primary_key=True)
    service_movement_id = models.IntegerField(blank=True, null=True)
    list_price_value_id = models.IntegerField(blank=True, null=True)
    margin = models.FloatField(blank=True, null=True)
    predetermined = models.IntegerField(blank=True, null=True)
    price_sold = models.FloatField(blank=True, null=True)
    price_sold_tax = models.FloatField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'list_price_movements'

class Permissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    subject_class = models.CharField(max_length=255, blank=True, null=True)
    action = models.CharField(max_length=255, blank=True, null=True)
    name_model = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'permissions'
        verbose_name = 'Permiso'

class PermissionsRols(models.Model):
    id = models.BigAutoField(primary_key=True)
    permission_id = models.IntegerField(blank=True, null=True)
    rol_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'permissions_rols'


class Providers(models.Model):
    id = models.BigAutoField(primary_key=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    first_name = models.CharField(max_length=255, blank=True, null=True)
    last_name = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=255, blank=True, null=True)
    cellphone = models.CharField(max_length=255, blank=True, null=True)
    state = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'providers'


class PucClasses(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    code = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    enterprise_id = models.IntegerField(blank=True, null=True)

    class Meta:
        db_table = 'puc_classes'

class Retentions(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    percentage = models.FloatField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    retention_type = models.IntegerField(blank=True, null=True)
    is_admin = models.IntegerField(blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    short_name = models.CharField(max_length=255, blank=True, null=True,default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'retentions'

    def __str__(self):
        return self.name

class RetentionBills(models.Model):
    id = models.BigAutoField(primary_key=True)
    retention = models.ForeignKey(Retentions, on_delete=models.CASCADE, blank=True, null=True)
    bill = models.ForeignKey(Bills, on_delete=models.CASCADE, blank=True, null=True,related_name='bill_retention')
    bill_reference = models.ForeignKey(Bills, on_delete=models.CASCADE, blank=True, null=True,related_name='bill_retention_reference')
    retention_type = models.IntegerField(blank=True, null=True)
    percentaje = models.FloatField(blank=True, null=True)
    value = models.FloatField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'retention_bills'

class SchemaMigrations(models.Model):
    version = models.CharField(primary_key=True, max_length=255)

    class Meta:
        db_table = 'schema_migrations'

class Services(models.Model):
    id = models.BigAutoField(primary_key=True)
    code = models.CharField(max_length=255, blank=True, null=True)
    code_auto = models.IntegerField(blank=True, null=True)
    barcode = models.CharField(max_length=255, blank=True, null=True)
    reference = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    unit_id = models.IntegerField(blank=True, null=True)
    is_service = models.IntegerField(blank=True, null=True)
    section_id = models.IntegerField(blank=True, null=True)
    family_id = models.IntegerField(blank=True, null=True)
    cost_price = models.FloatField(blank=True, null=True)
    tax_ico = models.FloatField(blank=True, null=True)
    tax_ibua = models.FloatField(blank=True, null=True)
    tax_icui = models.FloatField(blank=True, null=True)
    average_price = models.FloatField(blank=True, null=True)
    serial = models.IntegerField(blank=True, null=True)
    color = models.IntegerField(blank=True, null=True)
    size = models.IntegerField(blank=True, null=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    tax_id = models.IntegerField(blank=True, null=True)
    price_tax = models.FloatField(blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    provider_id = models.IntegerField(blank=True, null=True)
    status = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'services'

class ListPriceValues(models.Model):
    id = models.BigAutoField(primary_key=True)
    service = models.ForeignKey(Services, on_delete=models.CASCADE, blank=True, null=True)
    list_price = models.ForeignKey(ListPrices, on_delete=models.CASCADE, blank=True, null=True)
    margin = models.FloatField(blank=True, null=True)
    predetermined = models.IntegerField(blank=True, null=True)
    price_sold = models.FloatField(blank=True, null=True)
    price_sold_tax = models.FloatField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'list_price_values'

class ServiceBills(models.Model):
    id = models.BigAutoField(primary_key=True)
    bill = models.ForeignKey(Bills, on_delete=models.CASCADE, blank=True, null=True)
    service = models.ForeignKey(Services, on_delete=models.CASCADE, blank=True, null=True)
    code = models.CharField(max_length=255, blank=True, null=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    tax_id = models.IntegerField(blank=True, null=True)
    tax_name = models.CharField(max_length=255, blank=True, null=True)
    percentage = models.FloatField(blank=True, null=True)
    discount = models.FloatField(blank=True, null=True)
    count = models.FloatField(blank=True, null=True)
    cost_price = models.FloatField(blank=True, null=True)
    barcode = models.CharField(max_length=255, blank=True, null=True)
    row_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    cost_price_tax = models.FloatField(blank=True, null=True)
    total = models.FloatField(blank=True, null=True)
    sub_total = models.FloatField(blank=True, null=True)
    cost_price_with_discount = models.FloatField(blank=True, null=True)
    last_average_price = models.FloatField(blank=True, null=True)
    last_stock = models.IntegerField(blank=True, null=True)
    average_price = models.FloatField(blank=True, null=True)

    class Meta:
        db_table = 'service_bills'

class Stocks(models.Model):
    id = models.BigAutoField(primary_key=True)
    service = models.ForeignKey(Services, on_delete=models.CASCADE, blank=True, null=True)
    count = models.IntegerField(blank=True, null=True)
    warehouse = models.ForeignKey(WareHouses, on_delete=models.CASCADE, blank=True, null=True)
    enterprise = models.ForeignKey(Enterprises, on_delete=models.CASCADE, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'stocks'

class stockMovements(models.Model):
    id = models.BigAutoField(primary_key=True)
    stock = models.ForeignKey(Stocks, on_delete=models.CASCADE, blank=True, null=True)
    enter = models.IntegerField(blank=True, null=True)
    comes_out = models.IntegerField(blank=True, null=True)
    balance = models.IntegerField(blank=True, null=True)
    bill = models.ForeignKey(Bills, on_delete=models.CASCADE, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'stock_movements'

class ServiceStockMovements(models.Model):
    id = models.BigAutoField(primary_key=True)
    service = models.ForeignKey(Services, on_delete=models.CASCADE, blank=True, null=True)
    enter = models.IntegerField(blank=True, null=True)
    comes_out = models.IntegerField(blank=True, null=True)
    balance = models.IntegerField(blank=True, null=True)
    bill = models.ForeignKey(Bills, on_delete=models.CASCADE, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'service_stock_movements'

class SubAccounts(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    code = models.CharField(max_length=255, blank=True, null=True)
    account_id = models.IntegerField(blank=True, null=True)
    full_code = models.CharField(max_length=255, blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_code

    class Meta:
        db_table = 'sub_accounts'


class TaxRelations(models.Model):
    id = models.BigAutoField(primary_key=True)
    tax_id = models.IntegerField(blank=True, null=True)
    tax_id_simple = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tax_relations'


class Taxes(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    percentage = models.FloatField(blank=True, null=True)
    type_tax = models.IntegerField(blank=True, null=True)
    is_admin = models.IntegerField(blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'taxes'

    def __str__(self):
        return self.name


class TempServices(models.Model):
    id = models.BigAutoField(primary_key=True)
    code = models.CharField(max_length=255, blank=True, null=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    barcode = models.CharField(max_length=255, blank=True, null=True)
    reference = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    unit = models.CharField(max_length=255, blank=True, null=True)
    is_service = models.IntegerField(blank=True, null=True)
    section = models.CharField(max_length=255, blank=True, null=True)
    family = models.CharField(max_length=255, blank=True, null=True)
    cost_price = models.FloatField(blank=True, null=True)
    serial = models.IntegerField(blank=True, null=True)
    color = models.IntegerField(blank=True, null=True)
    size = models.IntegerField(blank=True, null=True)
    tax = models.CharField(max_length=255, blank=True, null=True)
    warning = models.TextField(blank=True, null=True)
    status = models.IntegerField(blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'temp_services'

class TypeMovements(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    cod_type_movement = models.CharField(max_length=255, blank=True, null=True)
    inventory_affect = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'type_movements'


class Units(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    is_admin = models.IntegerField(blank=True, null=True)
    enterprise_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'units'

    def __str__(self):
        return self.name

class PrefixBill(models.Model):
    id = models.BigAutoField(primary_key=True)
    bill = models.ForeignKey(Bills, on_delete=models.CASCADE, blank=True, null=True)
    type = models.CharField(max_length=255, blank=True, null=True)
    prefix = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'prefix_bill'

class ThirdAccounts(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    code = models.CharField(max_length=255, blank=True, null=True)
    sub_account = models.ForeignKey(SubAccounts, on_delete=models.CASCADE, blank=True, null=True)
    full_code = models.CharField(max_length=255, blank=True, null=True)
    initial_balance = models.FloatField(null = False)
    enterprise = models.ForeignKey(Enterprises, on_delete=models.CASCADE, blank=True, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    counter_code = models.CharField(max_length=255, blank=True, null=True)
    available = models.BooleanField(null=False, default=True)

    def __str__(self):
        return self.full_code

    class Meta:
        db_table = 'third_accounts'

class AccountMovements(models.Model):
    id = models.BigAutoField(primary_key=True)
    puc_class = models.ForeignKey(PucClasses, on_delete=models.CASCADE, blank=True, null=True)
    puc_group = models.ForeignKey(Groups, on_delete=models.CASCADE, blank=True, null=True)
    puc_account = models.ForeignKey(Accounts, on_delete=models.CASCADE, blank=True, null=True)
    puc_sub_account = models.ForeignKey(SubAccounts, on_delete=models.CASCADE, blank=True, null=True)
    puc_third_account= models.ForeignKey(ThirdAccounts, on_delete=models.CASCADE, blank=True, null=True)
    value_debit = models.FloatField(null = False)
    value_credit = models.FloatField(null = False)
    enterprise = models.ForeignKey(Enterprises, on_delete=models.CASCADE, blank=True, null=False)
    bill = models.ForeignKey(Bills, blank=True, null=True, on_delete=models.CASCADE)
    concept = models.CharField(max_length = 250,null = True, default='', blank=True)
    state = models.CharField(max_length = 50,null = True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    third = models.ForeignKey(ThirdParties, on_delete=models.CASCADE, blank=True, null=True)

    class Meta:
        db_table = 'account_movements'

class Payments(models.Model):
    id = models.BigAutoField(primary_key=True)
    method_id = models.IntegerField(blank=True, null=True)
    transaction_number = models.BigIntegerField(blank=True, null=True)
    account = models.CharField(max_length = 50,null = True)
    ammount = models.FloatField(null=True, blank=True)
    bill = models.ForeignKey(Bills, on_delete=models.CASCADE, blank=True, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payments'

class Modules(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length = 100)
    code = models.CharField(max_length = 100)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True)
    on_access = models.BooleanField()
    on_create = models.BooleanField()
    on_edit = models.BooleanField()
    on_show = models.BooleanField()
    on_delete = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'modules'
        verbose_name = 'Modulo'

    def __str__(self):
        return f'{self.parent.name if self.parent else ""} {"||" if self.parent else ""} {self.name}'

class RolPermissions(models.Model):
    id = models.BigAutoField(primary_key=True)
    module = models.ForeignKey(Modules, on_delete=models.CASCADE, null=False)
    rol = models.ForeignKey(Rols, on_delete=models.CASCADE, null=True)
    on_access = models.BooleanField()
    on_create = models.BooleanField()
    on_edit = models.BooleanField()
    on_show = models.BooleanField()
    on_delete = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.module.name

class empleoyee(models.Model):
    type_eid = models.IntegerField(blank=True, null=True)
    eid = models.CharField(primary_key = True, max_length = 15, unique = True)
    name1 = models.CharField(max_length = 150)
    name2 = models.CharField(max_length = 150)
    last_name_1 = models.CharField(max_length = 150)
    last_name_2 = models.CharField(max_length = 150)
    email = models.CharField(max_length=255, blank=True, null=True)
    type_contract = models.CharField(max_length = 3)
    contract_term = models.CharField(max_length = 3)
    contract_date = models.DateField(auto_now = False)
    base_salary_type = models.CharField(max_length = 3)
    salary = models.DecimalField(default = 0.00, max_digits = 20, decimal_places = 2)
    enterprise_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'empleoyee'

class payroll(models.Model):
    id = models.BigAutoField(primary_key=True)
    enterprise_id = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return self.names

    class Meta:
        db_table = 'payroll'

class BillPayments(models.Model):
    id = models.BigAutoField(primary_key=True)
    payment_bill = models.ForeignKey(Bills, on_delete=models.CASCADE, null=False, related_name='payment_bill')
    bill = models.ForeignKey(Bills, on_delete=models.CASCADE, null=False, related_name='bill')
    value = models.FloatField(default=0.0)
    pending = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'bill_payments'

class CashRegisters(models.Model):
    id = models.BigAutoField(primary_key=True)
    code = models.IntegerField(blank=True, null=True)
    name = models.CharField(max_length = 250)
    mac_address = models.CharField(max_length = 250)
    warehouse = models.ForeignKey(WareHouses, on_delete=models.CASCADE, null=False)
    enterprise = models.ForeignKey(Enterprises, on_delete=models.CASCADE, null=False)
    third_account = models.ForeignKey(ThirdAccounts, on_delete=models.CASCADE, null=True)
    resolution_code = models.ForeignKey(ResolutionsCodes, on_delete=models.CASCADE, null=True)
    status = models.CharField(max_length = 250)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cash_registers'

class CashRegisterCashers(models.Model):
    id = models.BigAutoField(primary_key=True)
    cash_register = models.ForeignKey(CashRegisters, on_delete=models.CASCADE, null=False)
    casher = models.ForeignKey(User, on_delete=models.CASCADE, null=False)
    status = models.CharField(max_length = 250)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cash_register_cashers'

class CashRegisterSessions(models.Model):
    id = models.BigAutoField(primary_key=True)
    cash_register = models.ForeignKey(CashRegisters, on_delete=models.CASCADE, null=False)
    init_amount = models.FloatField(null=True)
    amount_left = models.FloatField(null=True)
    init_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    casher = models.ForeignKey(User, on_delete=models.CASCADE, null=True, default=None)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cash_register_sessions'

class CashRegisterBills(models.Model):
    id = models.BigAutoField(primary_key=True)
    cash_register = models.ForeignKey(CashRegisters, on_delete=models.CASCADE, null=False)
    cash_register_session = models.ForeignKey(CashRegisterSessions, on_delete=models.CASCADE, null=True, default= None)
    casher = models.ForeignKey(User, on_delete=models.CASCADE, null=False)
    bill = models.ForeignKey(Bills, on_delete=models.CASCADE, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cash_register_bills'

class CashRegisterStatusLog(models.Model):
    id = models.BigAutoField(primary_key=True)
    cash_register = models.ForeignKey(CashRegisters, on_delete=models.CASCADE, null=False)
    cash_register_session = models.ForeignKey(CashRegisterSessions, on_delete=models.CASCADE, null=True, default= None)
    casher = models.ForeignKey(User, on_delete=models.CASCADE, null=False)
    status = models.CharField(max_length = 250)
    last_satatus = models.CharField(max_length = 250)
    init_amount = models.FloatField(null=True)
    final_amount = models.FloatField(null=True)
    amount_left = models.FloatField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    init_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'cash_register_status'

class CashRegisterReconciliation(models.Model):
    id = models.BigAutoField(primary_key=True)
    cash_register_session = models.ForeignKey(CashRegisterSessions, on_delete=models.CASCADE, null=True, default=None)
    enterprise = models.ForeignKey(Enterprises, on_delete=models.CASCADE, null=True, default=None)
    sales_count = models.IntegerField(default=0, null=True, blank=True)
    line_details_count = models.IntegerField(default=0, null=True, blank=True)
    init_bill = models.ForeignKey(Bills, on_delete=models.CASCADE, null=False, related_name='init_bill')
    last_bill = models.ForeignKey(Bills, on_delete=models.CASCADE, null=False, related_name='last_bill')
    products_count = models.IntegerField(default=0, null=True, blank=True)
    units_count = models.IntegerField(default=0, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cash_register_reconciliations'

class CashRegisterMovement(models.Model):
    id = models.BigAutoField(primary_key=True)
    source_cash_register_session = models.ForeignKey(CashRegisterSessions, on_delete=models.CASCADE, null=True, default=None, related_name='source_cash_register_session')
    destination_cash_register_session = models.ForeignKey(CashRegisterSessions, on_delete=models.CASCADE, null=True, default=None, related_name='destination_cash_register_session')
    amount = models.FloatField(default=0, blank=True, null=True)
    details = models.CharField(default='', blank=True, null=True, max_length=250)
    enterprise = models.ForeignKey(Enterprises, on_delete=models.CASCADE, null=True, default=None)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cash_register_movements'

class ReceivedInvoices(models.Model):
    id = models.BigAutoField(primary_key=True)
    company = models.CharField(max_length = 250)
    company_id = models.CharField(max_length = 250)
    client = models.CharField(max_length = 250)
    client_id = models.CharField(max_length = 250)
    code = models.CharField(max_length = 250)
    uuid = models.CharField(max_length = 250)
    date = models.DateTimeField(null=True, blank=True)
    file_name = models.CharField(max_length = 250, null=True, blank=True)
    file_encode = models.TextField(null=True, blank=True)
    status_ei = models.CharField(max_length = 250)
    document_type = models.CharField(max_length = 250)
    enterprise = models.ForeignKey(Enterprises, on_delete=models.CASCADE, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'received_invoices'

# Agregar una tabla para llevar un registro de trazabilidad, montar la recuperación de contraseña

class MembershipPlan(models.Model):
    id = models.BigAutoField(primary_key=True)
    plan_name = models.CharField(max_length=100, verbose_name="Nombre")
    plan_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio", default=0)
    modules = models.ManyToManyField(Modules, verbose_name="Módulos", null=True, blank=True)
    allowed_users = models.IntegerField(verbose_name="Usuarios Permitidos", default=1)
    active = models.BooleanField(verbose_name="Activa", default=True)
    duration = models.IntegerField(verbose_name="Duración (días)", default=30)
    max_bills_amount = models.DecimalField(max_digits=20, decimal_places=2, verbose_name="Cantidad facturada", default=999999999)
    max_bills_count = models.IntegerField(verbose_name="Cantidad de documentos", default=9999)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs) :
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'membership_plans'
        verbose_name = 'Membresia'

    def __str__(self):
        return self.plan_name

class EnterpriseMembership(models.Model):
    id = models.BigAutoField(primary_key=True)
    membership_plan = models.ForeignKey(MembershipPlan,on_delete = models.CASCADE, null=True)
    enterprise = models.ForeignKey(Enterprises ,on_delete = models.CASCADE, null=True)
    start_date = models.DateField(verbose_name="Fecha Inicio")
    end_date = models.DateField(verbose_name="Fecha Fin")
    days_remaining = models.IntegerField(verbose_name="Dias Restantes")
    registered_users = models.IntegerField(verbose_name="Usuarios Registrados", default=0)
    total_bills_amount = models.DecimalField(max_digits=20, decimal_places=2, verbose_name="Cantidad facturada", default=0)
    total_bills_count = models.IntegerField(verbose_name="Cantidad de documentos", default=0)
    active = models.BooleanField(verbose_name="Activa")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.end_date = self.start_date + datetime.timedelta(days=self.membership_plan.duration)
        self.days_remaining = (self.end_date - timezone.now().date()).days
        self.registered_users = len(User.objects.filter(enterprise_id = self.enterprise_id).exclude(name='Vendedor', last_name='General'))
        lastEnterpriseMembership = EnterpriseMembership.objects.filter(enterprise_id = self.enterprise_id).order_by('-id').first()
        if lastEnterpriseMembership:
            EnterpriseMembershipLog.objects.create(
                membership_plan = lastEnterpriseMembership.membership_plan,
                enterprise = lastEnterpriseMembership.enterprise,
                start_date = lastEnterpriseMembership.start_date,
                end_date = lastEnterpriseMembership.end_date,
                payment_date = lastEnterpriseMembership.start_date,
                plan_price = lastEnterpriseMembership.membership_plan.plan_price
            )
            lastEnterpriseMembership.delete()
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'enterprise_membership'
        verbose_name = 'Membresia Empresa'

    def __str__(self):
        return self.enterprise.name

class EnterpriseMembershipLog(models.Model):
    id = models.BigAutoField(primary_key=True)
    membership_plan = models.ForeignKey(MembershipPlan,on_delete = models.CASCADE, null=True)
    enterprise = models.ForeignKey(Enterprises ,on_delete = models.CASCADE, null=True)
    start_date = models.DateField(verbose_name="Fecha Inicio")
    end_date = models.DateField(verbose_name="Fecha Fin")
    payment_date = models.DateField(verbose_name="Fecha Pago")
    plan_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio")
    total_bills_amount = models.DecimalField(max_digits=20, decimal_places=2, verbose_name="Cantidad facturada", default=0)
    total_bills_count = models.IntegerField(verbose_name="Cantidad de documentos", default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'enterprise_membership_log'
        verbose_name = 'Historial Membresia'

class MovementType(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(null=True, max_length = 200, verbose_name = 'Nombre')
    description = models.TextField(null=True, default='', verbose_name = 'Descripción', blank= True)
    sub_account = models.CharField(null=True, max_length = 10, verbose_name = 'Sub Cuenta')
    aux_account = models.CharField(null=True, max_length = 10, verbose_name = 'Cuenta Auxiliar', blank= True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'movement_type'
        verbose_name = 'Tipo de Movimiento'
        verbose_name_plural = 'Tipos de Movimientos'

class PredAccount(models.Model):
    id = models.BigAutoField(primary_key=True)
    sub_account = models.ForeignKey(SubAccounts,on_delete = models.CASCADE, null=True)
    aux_account = models.ForeignKey(ThirdAccounts ,on_delete = models.CASCADE, null=True)
    movement_type = models.ForeignKey(MovementType,on_delete = models.CASCADE, null=True)
    enterprise = models.ForeignKey(Enterprises ,on_delete = models.CASCADE, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'pred_account'
        verbose_name = ' Cuenta Predeterminada'
        verbose_name_plural = ' Cuentas Predeterminadas'

class AccountsProductGroup(models.Model):
    id = models.BigAutoField(primary_key=True)
    pred_account = models.ManyToManyField(PredAccount)
    service = models.ManyToManyField(Services)
    name = models.CharField(null=False, max_length = 250, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'accounts_product_group'
