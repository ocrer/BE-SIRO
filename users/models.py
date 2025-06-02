from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import Group

import os
from uuid import uuid4
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.contrib.auth import get_user_model
import uuid

class DireccionUser(models.Model):
    direccion_id = models.IntegerField(primary_key=True)
    descripcion = models.CharField(max_length=200)
    

class DepartamentoUser(models.Model):
    direccion = models.OneToOneField(
        DireccionUser,
        on_delete=models.DO_NOTHING,  # Esto se corresponde con "ON DELETE NO ACTION"
        primary_key=True,
        db_column='direccion_id'
    )
    departamento = models.CharField(max_length=255)

              
class CustomUserManager(BaseUserManager):
    def create_user(self, email, password, **extra_fields):
        
        if not email and not extra_fields.get('dpi') and not extra_fields.get('passport') and not extra_fields.get('nit'):
            raise ValueError('Email, DPI, Passport, or NIT must be set')
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        """
        Create and save a SuperUser with the given email and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))
        
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(_('Correo electrónico'), unique=True,blank=True, null=True)    
    dpi = models.CharField(_('DPI o CUI'), max_length=15, unique=True, null=True, blank=True)
    nit = models.CharField(_('NIT'), max_length=15, unique=True, null=True, blank=True)
    passport = models.CharField(_('Pasaporte'), max_length=15, unique=True, null=True, blank=True)    
    groups = models.ManyToManyField(Group, related_name="custom_users")
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    objects = CustomUserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    def __str__(self):
        return self.email if self.email else (self.dpi if self.dpi else (self.passport if self.passport else self.nit))


class EmailVerification(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    verification_code = models.CharField(max_length=6)
    code_generation_time = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)
    
    class Meta:
        db_table = '"Novo"."email_verification"'
        managed = False


# changes start here

class Direccion(models.Model):
    nombre = models.CharField()

    def __str__(self):
        return self.nombre


class Renglon(models.Model):
    nombre = models.CharField()
    codigo = models.CharField(blank=True, null=True)

    def __str__(self):
        return self.nombre

class UserProfile(models.Model):
    primer_nombre = models.CharField(_('Primer Nombre'))
    segundo_nombre = models.CharField(_('Segundo Nombre'),blank=True, null=True)
    otros_nombres = models.CharField(_('Otros Nombres'), blank=True, null=True)
    primer_apellido = models.CharField(_('Primer Apellido'),)
    segundo_apellido = models.CharField(_('Segundo Apellido'),blank=True, null=True)
    apellido_casada = models.CharField(_('Apellido Casada'),blank=True, null=True)
    nit = models.CharField(_('Nit'), blank=True, null=True, unique=True)
    user_id = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile', db_column='user_id')


class InternalUser(CustomUser):
    direccion = models.ForeignKey(DireccionUser, on_delete=models.SET_NULL, null=True, verbose_name=_('Dirección/Departamento'))
    renglon = models.ForeignKey(Renglon, on_delete=models.SET_NULL, null=True, verbose_name=_('Renglón'))


class ExternalUserType1(models.Model):
    id = models.AutoField(primary_key=True)
    customuser = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='externaluser1_id', null=True)
    primer_nombre = models.CharField(_('Primer Nombre'), blank=True, null=True)
    segundo_nombre = models.CharField(_('Segundo Nombre'),blank=True, null=True)
    otros_nombres = models.CharField(_('Otros Nombres'), blank=True, null=True)
    primer_apellido = models.CharField(_('Primer Apellido'), blank=True, null=True)
    segundo_apellido = models.CharField(_('Segundo Apellido'),blank=True, null=True)
    apellido_casada = models.CharField(_('Apellido Casada'),blank=True, null=True)
    nacionalidad = models.CharField(_('Nacionalidad'), blank=True, null=True)
    nit = models.CharField(_('Nit'), blank=True, null=True, unique=True)
    # para extranjeros only
    pasaporte = models.CharField(_('Pasaporte'), blank=True, null=True, unique=True)
    pais_residencia = models.CharField(_('Pais Residencia'), blank=True, null=True)
    # para extranjeros only
    # correo_electronico = models.EmailField(_('Correo'), blank=True, null=True)
    numero_telefono = models.CharField(_('Número de teléfono'), blank=True, null=True)



class ExternalUserType2(models.Model):
    id = models.AutoField(primary_key=True)
    customuser = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='externaluser2_id', null=True)
    nombre_sociedad = models.CharField(_('Nombre de la sociedad'), blank=True, null=True)
    nombre_comercial = models.CharField(_('Nombre comercial'), blank=True, null=True)
    nit_sociedad = models.CharField(_('Nit de la sociedad'), blank=True, null=True)
    primer_nombre_representante = models.CharField(_('Primer Nombre del Representante'), blank=True, null=True)
    segundo_nombre_representante = models.CharField(_('Segundo Nombre del Representante'),blank=True, null=True)
    otros_nombres_representante = models.CharField(_('Otros Nombres del Representante'), blank=True, null=True)
    primer_apellido_representante = models.CharField(_('Primer Apellido del Representante'), blank=True, null=True)
    segundo_apellido_representante = models.CharField(_('Segundo Apellido del Representante'),blank=True, null=True)
    apellido_casada_representante = models.CharField(_('Apellido Casada del Representante'),blank=True, null=True)
    nacionalidad_representante = models.CharField(_('Nacionalidad del Representante'), blank=True, null=True)
    dpi_representante = models.CharField(_('DPI del Representante'), blank=True, null=True)
    nit_representante = models.CharField(_('Nit del Representante'), blank=True, null=True)
    # para extranjeros only
    pasaporte_representante = models.CharField(_('Pasaporte del Representante'), blank=True, null=True)
    pais_residencia_representante = models.CharField(_('Pais Residencia del Representante'), blank=True, null=True)
    # para extranjeros only
    correo_electronico_representante = models.EmailField(_('Correo del Representante'), blank=True, null=True)
    numero_telefono_representante = models.CharField(_('Número de teléré del Representante'), blank=True, null=True)
    representante_legal = models.BooleanField(default=False)


def document_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid4()}.{ext}"

    return os.path.join('media/documentos/', filename)

class Document(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField()
    file = models.FileField(upload_to=document_path)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    aprobada = models.CharField(max_length=255, null=True, blank=True)
    valido = models.CharField(max_length=1, default='P')

    def __str__(self):
        return f"{self.user.email} - {self.document_type}"


class AccountType(models.Model):
    TIPO_CUENTA_CHOICES = [
        ('PI', 'Persona Individual'),
        ('PJ', 'Persona Juridica'),
        ('IN', 'Usuario Interno'),
    ]
    STATUS_CHOICES = [
        ('A', 'Active'),
        ('P', 'Pending'),
        ('D', 'Deactivated'),
    ]

    tipo_cuenta = models.CharField(max_length=255, choices=TIPO_CUENTA_CHOICES, blank=True, null=True)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='P')
    customUser = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column='customUser_id_id',
        related_name='account_statuses'
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_accounts'
    )
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='deactivated_accounts'
    )
    deactivation_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = '"novo"."users_accounttype"'



class ViewUsuariosInternos(models.Model):
    customuser_id = models.BigIntegerField(primary_key = True)
    email = models.EmailField()
    dpi = models.CharField(max_length=255, )
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    nombre_completo = models.CharField(null = True, blank = True)
    primer_nombre = models.CharField(max_length=255)
    segundo_nombre = models.CharField(max_length=255, null=True, blank=True)
    otros_nombres = models.CharField(max_length=255, null=True, blank=True)
    primer_apellido = models.CharField(max_length=255)
    segundo_apellido = models.CharField(max_length=255, null=True, blank=True)
    apellido_casada = models.CharField(max_length=255, null=True, blank=True)
    nit = models.CharField(max_length=255, blank=True, null=True, unique=True)
    direccion_id = models.BigIntegerField(null=True, blank=True)
    nombre_direccion = models.CharField(max_length=255, null=True, blank=True)
    renglon_id = models.BigIntegerField(null=True, blank=True)
    nombre_renglon = models.CharField(max_length=255, null=True, blank=True)
    codigo_renglon = models.CharField(max_length=255, null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=255)
    cuenta_status = models.CharField(max_length=1)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    approved_by_id = models.BigIntegerField(null=True, blank=True)
    customUser_id_id = models.BigIntegerField()
    deactivated_by_id = models.BigIntegerField(null=True, blank=True)
    estado_descripcion = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'view_usuarios_internos'


def default_expires_at():
    return timezone.now() + timezone.timedelta(days=1)

class PasswordResetToken(models.Model):
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE)
    token = models.UUIDField(default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(default=default_expires_at)

    def is_expired(self):
        return timezone.now() >= self.expires_at

class Departamentos(models.Model):
    departamento_name = models.TextField()
    code = models.CharField(max_length=10, blank=True)

    class Meta:
        managed = False
        db_table = '"novo"."users_departamentos"'

    def __str__(self):
        return f"{self.departamento_name} ({self.code})"

class Municipios(models.Model):
    nombre_municipio = models.CharField(max_length=255)
    departamento = models.ForeignKey(Departamentos, on_delete=models.CASCADE, related_name='municipios')
    codigo = models.CharField(max_length=2)

    class Meta:
        managed = False
        db_table = '"novo"."users_municipios"'

    def __str__(self):
        return f"{self.nombre_municipio} - {self.departamento.departamento_name}"


class Zonas(models.Model):
    code = models.CharField(max_length=10)

    def __str__(self):
        return self.code
      
class ViewUsuariosInternosEliminados(models.Model):
    customuser_id = models.BigIntegerField(primary_key = True)
    email = models.EmailField()
    dpi = models.CharField(max_length=255, )
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    nombre_completo = models.CharField(null = True, blank = True)
    primer_nombre = models.CharField(max_length=255)
    segundo_nombre = models.CharField(max_length=255, null=True, blank=True)
    otros_nombres = models.CharField(max_length=255, null=True, blank=True)
    primer_apellido = models.CharField(max_length=255)
    segundo_apellido = models.CharField(max_length=255, null=True, blank=True)
    apellido_casada = models.CharField(max_length=255, null=True, blank=True)
    nit = models.CharField(max_length=255, blank=True, null=True, unique=True)
    direccion_id = models.BigIntegerField(null=True, blank=True)
    nombre_direccion = models.CharField(max_length=255, null=True, blank=True)
    renglon_id = models.BigIntegerField(null=True, blank=True)
    nombre_renglon = models.CharField(max_length=255, null=True, blank=True)
    codigo_renglon = models.CharField(max_length=255, null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=255)
    cuenta_status = models.CharField(max_length=1)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    approved_by_id = models.BigIntegerField(null=True, blank=True)
    customUser_id_id = models.BigIntegerField()
    deactivated_by_id = models.BigIntegerField(null=True, blank=True)
    estado_descripcion = models.CharField(max_length=255, null=True, blank=True)
    
    class Meta:
        managed = False
        db_table = 'view_usuarios_internos_eliminados'
        
class ViewUsuariosExternosEliminados(models.Model):
    customuser_id = models.BigIntegerField(primary_key=True)
    email = models.EmailField()
    dpi = models.CharField(max_length=255)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    primer_nombre = models.CharField(max_length=255, null=True, blank=True)
    segundo_nombre = models.CharField(max_length=255, null=True, blank=True)
    otros_nombres = models.CharField(max_length=255, null=True, blank=True)
    primer_apellido = models.CharField(max_length=255, null=True, blank=True)
    segundo_apellido = models.CharField(max_length=255, null=True, blank=True)
    apellido_casada = models.CharField(max_length=255, null=True, blank=True)
    nit = models.CharField(max_length=255, null=True, blank=True)
    nacionalidad = models.CharField(max_length=255, null=True, blank=True)
    fecha_vencimiento_dpi = models.DateField(null=True, blank=True)
    numero_telefono = models.CharField(max_length=255, null=True, blank=True)
    direccion1 = models.CharField(max_length=255, null=True, blank=True)
    zona1 = models.CharField(max_length=255, null=True, blank=True)
    municipio1 = models.CharField(max_length=255, null=True, blank=True)
    departamento1 = models.CharField(max_length=255, null=True, blank=True)
    direccion_notificaciones1 = models.CharField(max_length=255, null=True, blank=True)
    colegio1 = models.CharField(max_length=255, null=True, blank=True)
    profesion1 = models.CharField(max_length=255, null=True, blank=True)
    numero_colegiado1 = models.IntegerField(null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=255)
    cuenta_status = models.CharField(max_length=1)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    approved_by_id = models.BigIntegerField(null=True, blank=True)
    deactivated_by_id = models.BigIntegerField(null=True, blank=True)
    documento = models.CharField(max_length=1)
    estado_descripcion = models.CharField(max_length=255)
    nombre_completo = models.CharField(null = True, blank = True)
    
    class Meta:
        managed = False
        db_table = 'view_usuarios_externos_eliminados'


class ExternalUsersActive(models.Model):
    ext_user_type1_id = models.IntegerField(primary_key=True)
    primer_nombre = models.CharField(max_length=255, blank=True, null=True)
    segundo_nombre = models.CharField(max_length=255, blank=True, null=True)
    otros_nombres = models.CharField(max_length=255, blank=True, null=True)
    primer_apellido = models.CharField(max_length=255, blank=True, null=True)
    segundo_apellido = models.CharField(max_length=255, blank=True, null=True)
    apellido_casada = models.CharField(max_length=255, blank=True, null=True)
    nacionalidad = models.CharField(max_length=255, blank=True, null=True)
    ext_user_nit = models.CharField(max_length=255, blank=True, null=True)
    pasaporte = models.CharField(max_length=255, blank=True, null=True)
    pais_residencia = models.CharField(max_length=255, blank=True, null=True)
    numero_telefono = models.CharField(max_length=255, blank=True, null=True)
    user_id = models.IntegerField()
    email = models.EmailField(blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    user_nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    tipo_cuenta = models.CharField(max_length=50)
    status = models.CharField(max_length=1)
    approved_by_id = models.IntegerField(null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivated_by_id = models.IntegerField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = '"novo"."view_ext_user_active"'



class ExternalUsersPending(models.Model):
    ext_user_type1_id = models.IntegerField(primary_key=True)
    primer_nombre = models.CharField(max_length=255, blank=True, null=True)
    segundo_nombre = models.CharField(max_length=255, blank=True, null=True)
    otros_nombres = models.CharField(max_length=255, blank=True, null=True)
    primer_apellido = models.CharField(max_length=255, blank=True, null=True)
    segundo_apellido = models.CharField(max_length=255, blank=True, null=True)
    apellido_casada = models.CharField(max_length=255, blank=True, null=True)
    nacionalidad = models.CharField(max_length=255, blank=True, null=True)
    ext_user_nit = models.CharField(max_length=255, blank=True, null=True)
    pasaporte = models.CharField(max_length=255, blank=True, null=True)
    pais_residencia = models.CharField(max_length=255, blank=True, null=True)
    numero_telefono = models.CharField(max_length=255, blank=True, null=True)
    user_id = models.IntegerField()
    email = models.EmailField(blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    user_nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    tipo_cuenta = models.CharField(max_length=50)
    status = models.CharField(max_length=1)
    approved_by_id = models.IntegerField(null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivated_by_id = models.IntegerField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = '"novo"."view_ext_user_pending"'


class ExternalUsersDeactivated(models.Model):
    ext_user_type1_id = models.IntegerField(primary_key=True)
    primer_nombre = models.CharField(max_length=255, blank=True, null=True)
    segundo_nombre = models.CharField(max_length=255, blank=True, null=True)
    otros_nombres = models.CharField(max_length=255, blank=True, null=True)
    primer_apellido = models.CharField(max_length=255, blank=True, null=True)
    segundo_apellido = models.CharField(max_length=255, blank=True, null=True)
    apellido_casada = models.CharField(max_length=255, blank=True, null=True)
    nacionalidad = models.CharField(max_length=255, blank=True, null=True)
    ext_user_nit = models.CharField(max_length=255, blank=True, null=True)
    pasaporte = models.CharField(max_length=255, blank=True, null=True)
    pais_residencia = models.CharField(max_length=255, blank=True, null=True)
    numero_telefono = models.CharField(max_length=255, blank=True, null=True)
    user_id = models.IntegerField()
    email = models.EmailField(blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    user_nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    tipo_cuenta = models.CharField(max_length=50)
    status = models.CharField(max_length=1)
    approved_by_id = models.IntegerField(null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivated_by_id = models.IntegerField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = '"novo"."view_ext_user_deactivated"'


class ExternalUsersView(models.Model):
    ext_user_type1_id = models.IntegerField(primary_key=True)
    primer_nombre = models.CharField(max_length=255, blank=True, null=True)
    segundo_nombre = models.CharField(max_length=255, blank=True, null=True)
    otros_nombres = models.CharField(max_length=255, blank=True, null=True)
    primer_apellido = models.CharField(max_length=255, blank=True, null=True)
    segundo_apellido = models.CharField(max_length=255, blank=True, null=True)
    apellido_casada = models.CharField(max_length=255, blank=True, null=True)
    nacionalidad = models.CharField(max_length=255, blank=True, null=True)
    ext_user_nit = models.CharField(max_length=255, blank=True, null=True)
    pasaporte = models.CharField(max_length=255, blank=True, null=True)
    pais_residencia = models.CharField(max_length=255, blank=True, null=True)
    numero_telefono = models.CharField(max_length=255, blank=True, null=True)
    user_id = models.IntegerField()
    email = models.EmailField(blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    user_nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    tipo_cuenta = models.CharField(max_length=50)
    status = models.CharField(max_length=1)
    approved_by_id = models.IntegerField(null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivated_by_id = models.IntegerField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = '"novo"."view_ext_user_activeandpending"'


class ExternalUserType2Active(models.Model):
    ext_user_type2_id = models.IntegerField(primary_key=True)
    nombre_sociedad = models.CharField(max_length=255, blank=True, null=True)
    nombre_comercial = models.CharField(max_length=255, blank=True, null=True)
    nit_sociedad = models.CharField(max_length=255, blank=True, null=True)
    primer_nombre_representante = models.CharField(max_length=255, blank=True, null=True)
    segundo_nombre_representante = models.CharField(max_length=255, blank=True, null=True)
    otros_nombres_representante = models.CharField(max_length=255, blank=True, null=True)
    primer_apellido_representante = models.CharField(max_length=255, blank=True, null=True)
    segundo_apellido_representante = models.CharField(max_length=255, blank=True, null=True)
    apellido_casada_representante = models.CharField(max_length=255, blank=True, null=True)
    nacionalidad_representante = models.CharField(max_length=255, blank=True, null=True)
    dpi_representante = models.CharField(max_length=255, blank=True, null=True)
    nit_representante = models.CharField(max_length=255, blank=True, null=True)
    pasaporte_representante = models.CharField(max_length=255, blank=True, null=True)
    pais_residencia_representante = models.CharField(max_length=255, blank=True, null=True)
    correo_electronico_representante = models.EmailField(blank=True, null=True)
    numero_telefono_representante = models.CharField(max_length=255, blank=True, null=True)
    representante_legal = models.BooleanField(default=False)
    user_id = models.IntegerField()
    email = models.EmailField(blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    user_nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    date_joined = models.DateTimeField(null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=1, blank=True, null=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    approved_by_id = models.IntegerField(null=True, blank=True)
    deactivated_by_id = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = '"novo"."view_ext_user2_active"'


class ExternalUserType2Pending(models.Model):
    ext_user_type2_id = models.IntegerField(primary_key=True)
    nombre_sociedad = models.CharField(max_length=255, blank=True, null=True)
    nombre_comercial = models.CharField(max_length=255, blank=True, null=True)
    nit_sociedad = models.CharField(max_length=255, blank=True, null=True)
    primer_nombre_representante = models.CharField(max_length=255, blank=True, null=True)
    segundo_nombre_representante = models.CharField(max_length=255, blank=True, null=True)
    otros_nombres_representante = models.CharField(max_length=255, blank=True, null=True)
    primer_apellido_representante = models.CharField(max_length=255, blank=True, null=True)
    segundo_apellido_representante = models.CharField(max_length=255, blank=True, null=True)
    apellido_casada_representante = models.CharField(max_length=255, blank=True, null=True)
    nacionalidad_representante = models.CharField(max_length=255, blank=True, null=True)
    dpi_representante = models.CharField(max_length=255, blank=True, null=True)
    nit_representante = models.CharField(max_length=255, blank=True, null=True)
    pasaporte_representante = models.CharField(max_length=255, blank=True, null=True)
    pais_residencia_representante = models.CharField(max_length=255, blank=True, null=True)
    correo_electronico_representante = models.EmailField(blank=True, null=True)
    numero_telefono_representante = models.CharField(max_length=255, blank=True, null=True)
    representante_legal = models.BooleanField(default=False)
    user_id = models.IntegerField()
    email = models.EmailField(blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    user_nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    date_joined = models.DateTimeField(null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=1, blank=True, null=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    approved_by_id = models.IntegerField(null=True, blank=True)
    deactivated_by_id = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = '"novo"."view_ext_user2_pending"'


class ExternalUserType2Deactivated(models.Model):
    ext_user_type2_id = models.IntegerField(primary_key=True)
    nombre_sociedad = models.CharField(max_length=255, blank=True, null=True)
    nombre_comercial = models.CharField(max_length=255, blank=True, null=True)
    nit_sociedad = models.CharField(max_length=255, blank=True, null=True)
    primer_nombre_representante = models.CharField(max_length=255, blank=True, null=True)
    segundo_nombre_representante = models.CharField(max_length=255, blank=True, null=True)
    otros_nombres_representante = models.CharField(max_length=255, blank=True, null=True)
    primer_apellido_representante = models.CharField(max_length=255, blank=True, null=True)
    segundo_apellido_representante = models.CharField(max_length=255, blank=True, null=True)
    apellido_casada_representante = models.CharField(max_length=255, blank=True, null=True)
    nacionalidad_representante = models.CharField(max_length=255, blank=True, null=True)
    dpi_representante = models.CharField(max_length=255, blank=True, null=True)
    nit_representante = models.CharField(max_length=255, blank=True, null=True)
    pasaporte_representante = models.CharField(max_length=255, blank=True, null=True)
    pais_residencia_representante = models.CharField(max_length=255, blank=True, null=True)
    correo_electronico_representante = models.EmailField(blank=True, null=True)
    numero_telefono_representante = models.CharField(max_length=255, blank=True, null=True)
    representante_legal = models.BooleanField(default=False)
    user_id = models.IntegerField()
    email = models.EmailField(blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    user_nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    date_joined = models.DateTimeField(null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=1, blank=True, null=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    approved_by_id = models.IntegerField(null=True, blank=True)
    deactivated_by_id = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = '"novo"."view_ext_user2_deactivated"'


class ExternalUsersType2View(models.Model):
    ext_user_type2_id = models.IntegerField(primary_key=True)
    nombre_sociedad = models.CharField(max_length=255, blank=True, null=True)
    nombre_comercial = models.CharField(max_length=255, blank=True, null=True)
    nit_sociedad = models.CharField(max_length=255, blank=True, null=True)
    primer_nombre_representante = models.CharField(max_length=255, blank=True, null=True)
    segundo_nombre_representante = models.CharField(max_length=255, blank=True, null=True)
    otros_nombres_representante = models.CharField(max_length=255, blank=True, null=True)
    primer_apellido_representante = models.CharField(max_length=255, blank=True, null=True)
    segundo_apellido_representante = models.CharField(max_length=255, blank=True, null=True)
    apellido_casada_representante = models.CharField(max_length=255, blank=True, null=True)
    nacionalidad_representante = models.CharField(max_length=255, blank=True, null=True)
    dpi_representante = models.CharField(max_length=255, blank=True, null=True)
    nit_representante = models.CharField(max_length=255, blank=True, null=True)
    pasaporte_representante = models.CharField(max_length=255, blank=True, null=True)
    pais_residencia_representante = models.CharField(max_length=255, blank=True, null=True)
    correo_electronico_representante = models.EmailField(blank=True, null=True)
    numero_telefono_representante = models.CharField(max_length=255, blank=True, null=True)
    representante_legal = models.BooleanField(default=False)
    user_id = models.IntegerField()
    email = models.EmailField(blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    user_nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    date_joined = models.DateTimeField(null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=1, blank=True, null=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    approved_by_id = models.IntegerField(null=True, blank=True)
    deactivated_by_id = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = '"novo"."view_ext_user2_activeandpending"'


class InternalUsers(models.Model):
    id = models.BigIntegerField(primary_key=True)
    last_login = models.DateTimeField(null=True, blank=True)
    is_superuser = models.BooleanField()
    email = models.EmailField(max_length=254, blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    renglon_id = models.BigIntegerField(null=True, blank=True)
    direccion_id = models.IntegerField(null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=1, blank=True, null=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    primer_nombre = models.CharField(max_length=100)
    segundo_nombre = models.CharField(max_length=100, blank=True, null=True)
    otros_nombres = models.CharField(max_length=100, blank=True, null=True)
    primer_apellido = models.CharField(max_length=100)
    segundo_apellido = models.CharField(max_length=100, blank=True, null=True)
    apellido_casada = models.CharField(max_length=100, blank=True, null=True)
    Groups = models.CharField(max_length=255, blank=True, null=True)  # Use CharField to store comma-separated group IDs

    class Meta:
        managed = False
        db_table = '"novo"."view_int_usr"'


class InternalUsersActive(models.Model):
    id = models.BigIntegerField(primary_key=True)
    last_login = models.DateTimeField(null=True, blank=True)
    is_superuser = models.BooleanField()
    email = models.EmailField(max_length=254, blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    renglon_id = models.BigIntegerField(null=True, blank=True)
    direccion_id = models.IntegerField(null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=1, blank=True, null=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    primer_nombre = models.CharField(max_length=100)
    segundo_nombre = models.CharField(max_length=100, blank=True, null=True)
    otros_nombres = models.CharField(max_length=100, blank=True, null=True)
    primer_apellido = models.CharField(max_length=100)
    segundo_apellido = models.CharField(max_length=100, blank=True, null=True)
    apellido_casada = models.CharField(max_length=100, blank=True, null=True)
    Groups = models.CharField(max_length=255, blank=True, null=True)  # Use CharField to store comma-separated group IDs

    class Meta:
        managed = False
        db_table = '"novo"."view_int_usr_active"'


class InternalUsersPending(models.Model):
    id = models.BigIntegerField(primary_key=True)
    last_login = models.DateTimeField(null=True, blank=True)
    is_superuser = models.BooleanField()
    email = models.EmailField(max_length=254, blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    renglon_id = models.BigIntegerField(null=True, blank=True)
    direccion_id = models.IntegerField(null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=1, blank=True, null=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    primer_nombre = models.CharField(max_length=100)
    segundo_nombre = models.CharField(max_length=100, blank=True, null=True)
    otros_nombres = models.CharField(max_length=100, blank=True, null=True)
    primer_apellido = models.CharField(max_length=100)
    segundo_apellido = models.CharField(max_length=100, blank=True, null=True)
    apellido_casada = models.CharField(max_length=100, blank=True, null=True)
    Groups = models.CharField(max_length=255, blank=True, null=True)  # Use CharField to store comma-separated group IDs

    class Meta:
        managed = False
        db_table = '"novo"."view_int_usr_pending"'


class InternalUsersDeactivated(models.Model):
    id = models.BigIntegerField(primary_key=True)
    last_login = models.DateTimeField(null=True, blank=True)
    is_superuser = models.BooleanField()
    email = models.EmailField(max_length=254, blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    renglon_id = models.BigIntegerField(null=True, blank=True)
    direccion_id = models.IntegerField(null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=1, blank=True, null=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    primer_nombre = models.CharField(max_length=100)
    segundo_nombre = models.CharField(max_length=100, blank=True, null=True)
    otros_nombres = models.CharField(max_length=100, blank=True, null=True)
    primer_apellido = models.CharField(max_length=100)
    segundo_apellido = models.CharField(max_length=100, blank=True, null=True)
    apellido_casada = models.CharField(max_length=100, blank=True, null=True)
    Groups = models.CharField(max_length=255, blank=True, null=True)  # Use CharField to store comma-separated group IDs

    class Meta:
        managed = False
        db_table = '"novo"."view_int_usr_deactivated"'


class InternalUsersActiveAndPending(models.Model):
    id = models.BigIntegerField(primary_key=True)
    last_login = models.DateTimeField(null=True, blank=True)
    is_superuser = models.BooleanField()
    email = models.EmailField(max_length=254, blank=True, null=True)
    dpi = models.CharField(max_length=15, blank=True, null=True)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=15, blank=True, null=True)
    renglon_id = models.BigIntegerField(null=True, blank=True)
    direccion_id = models.IntegerField(null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=1, blank=True, null=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    primer_nombre = models.CharField(max_length=100)
    segundo_nombre = models.CharField(max_length=100, blank=True, null=True)
    otros_nombres = models.CharField(max_length=100, blank=True, null=True)
    primer_apellido = models.CharField(max_length=100)
    segundo_apellido = models.CharField(max_length=100, blank=True, null=True)
    apellido_casada = models.CharField(max_length=100, blank=True, null=True)
    Groups = models.CharField(max_length=255, blank=True, null=True)  # Use CharField to store comma-separated group IDs

    class Meta:
        managed = False
        db_table = '"novo"."view_int_usr_activeandpending"'


class UserGroup(models.Model):
    user_id = models.BigIntegerField(primary_key=True)
    group_id = models.IntegerField()
    group_name = models.CharField(max_length=150)

    class Meta:
        managed = False
        db_table = '"novo"."view_user_groups"'
        verbose_name = 'User Group View'
        verbose_name_plural = 'User Group Views'

    def __str__(self):
        return f'{self.user_email} - {self.group_name}'
    
# changes end here