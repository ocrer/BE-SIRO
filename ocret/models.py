from datetime import datetime, timezone
import uuid
from django.db import models
from django.conf import settings
from django.utils.deconstruct import deconstructible
import os
from django.utils.timezone import now
from django.db import transaction
from django.contrib.postgres.fields import ArrayField

# Create your models here.

class Departamentos(models.Model):
    id = models.AutoField(primary_key=True)
    departamento_name = models.CharField(max_length=255)
    code = models.CharField(max_length=255)

    class Meta:
        db_table = '"novo"."users_departamentos"'


class Municipios(models.Model):
    id = models.AutoField(primary_key=True)
    nombre_municipio = models.CharField(max_length=255)
    codigo = models.CharField(max_length=10)
    departamento_id = models.ForeignKey(Departamentos, on_delete=models.CASCADE, db_column='departamento_id')

    class Meta:
        db_table = '"novo"."users_municipios"'


class DocumentType(models.Model):
    id = models.AutoField(primary_key=True)
    document_type = models.CharField(max_length=255)

    class Meta:
        db_table = '"novo"."document_types"'


class DocumentForm(models.Model):
    id = models.AutoField(primary_key=True)
    document_form = models.CharField(max_length=255)

    class Meta:
        db_table = '"novo"."document_forms"'


class DocumentTypeForm(models.Model):    
    document_form_id = models.ForeignKey(DocumentForm, on_delete=models.CASCADE)
    document_type_id = models.ForeignKey(DocumentType, on_delete=models.CASCADE)

    class Meta:
        db_table = '"novo"."document_form_types"'


class FileStorageBlob(models.Model):
    id = models.UUIDField(primary_key=True)
    file_name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=255)
    file_length = models.DecimalField(max_digits=8, decimal_places=2)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    user_id = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING)

    class Meta:
        db_table = '"novo"."file_storage_blobs"'


class GenericFiles(models.Model):
    record_type = models.CharField(max_length=255)
    record_id  = models.IntegerField()
    file_storage_blob_id = models.ForeignKey(FileStorageBlob, on_delete=models.CASCADE)
    
    class Meta:
        db_table = '"novo"."generic_files"'


class EthnicGroup(models.Model):
    id = models.AutoField(primary_key=True)
    ethnic = models.CharField(max_length=255)

    class Meta:
        db_table = '"novo"."ethnic_groups"'


class Main_folio(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    correlative = models.CharField(max_length=255, unique=True, blank=True)
    status = models.CharField(blank=True)
    status_anterior = models.CharField(blank=True)
    user_id = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING, db_column="user_id", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    ethnic_id = models.ForeignKey('EthnicGroup', on_delete=models.DO_NOTHING, db_column="ethnic_id", blank=True)
    historial_status = models.JSONField(blank=True)
    sede_asignada = models.IntegerField(null=True, blank=True)

    class Meta:
        db_table = '"novo"."Main_folio"'

    def save(self, *args, **kwargs):
        if not self.correlative:
            today = datetime.now(timezone.utc).strftime('%Y%m%d')
            last_folio = Main_folio.objects.filter(created_at__date=datetime.now(timezone.utc).date()).order_by('created_at').last()
            if last_folio:
                last_correlative = int(last_folio.correlative[12:])  # Extract the numeric part
                new_correlative = last_correlative + 1
            else:
                new_correlative = 1
            self.correlative = f"{today}{self.user_id.id}{self.ethnic_id.id}{new_correlative:05d}"
        super(Main_folio, self).save(*args, **kwargs)

def get_file_path(instance, filename):
    
    ext = filename.split('.')[-1]
    filename = f"User_{instance.user.id}__Folio_{instance.folio.id}.{ext}"
    return os.path.join('uploads', f"{filename}")
    # return os.path.join('uploads', f"{filename}.{ext}")

class FileStorage(models.Model):
    file = models.FileField(upload_to=get_file_path)
    file_name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=255)
    file_length = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING)
    folio = models.ForeignKey('Main_folio', on_delete=models.CASCADE)
    file_path = models.CharField(max_length=1024, blank=False, null=False)
    id_foranea = models.IntegerField(null=True, blank=True)
    eliminado = models.BooleanField(default=False)

    class Meta:
        db_table = '"novo"."file_storage"'

# class FileStorage(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     file_name = models.CharField(max_length=255)
#     content_type = models.CharField(max_length=255)
#     file_length = models.DecimalField(max_digits=8, decimal_places=2)
#     file_url = models.URLField(max_length=1024)  # URL to the file in blob storage
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING)
#     folio = models.ForeignKey(Main_folio, on_delete=models.CASCADE)

#     class Meta:
#         db_table = '"novo"."file_storage"'


# class RefactoredSolicitant(models.Model):
#     id = models.AutoField(primary_key=True)
#     solicitant_type = models.IntegerField()
#     first_name = models.CharField(max_length=255)
#     last_name = models.CharField(max_length=255)
#     birth_country = models.CharField(max_length=100, null=True, blank=True)
#     nacionality = models.CharField(max_length=100, null=True, blank=True)
#     nit = models.CharField(max_length=50)
#     date_of_birth = models.DateField()
#     department_of_birth = models.ForeignKey(Departamentos, on_delete=models.DO_NOTHING)
#     municipality_of_birth = models.ForeignKey(Municipios, on_delete=models.DO_NOTHING)
#     telephone = models.CharField(max_length=80)
#     gender = models.CharField(max_length=10)
#     email = models.EmailField()

#     folio = models.ForeignKey(Main_folio, on_delete=models.CASCADE)

#     class Meta:
#         db_table = '"novo"."solicitantes"'

class RefactoredSolicitant(models.Model):
    id = models.AutoField(primary_key=True)
    solicitant_type = models.IntegerField()
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    birth_country = models.CharField(max_length=100, null=True, blank=True)
    nationality = models.CharField(max_length=100, null=True, blank=True)
    dpi = models.CharField(max_length=50, null=True, blank=True)
    passport = models.CharField(max_length=50, null=True, blank=True)
    nit = models.CharField(max_length=50)
    date_of_birth = models.DateField()
    telephone = models.CharField(max_length=80)
    gender = models.CharField(max_length=10)
    email = models.EmailField(max_length=254)
    department_of_birth_id = models.ForeignKey(Departamentos, on_delete=models.DO_NOTHING, db_column="department_of_birth_id")
    folio_id = models.ForeignKey('Main_folio', on_delete=models.CASCADE, db_column='folio_id', blank=True)
    municipality_of_birth_id = models.ForeignKey(Municipios, on_delete=models.DO_NOTHING, db_column="municipality_of_birth_id")

    class Meta:
        db_table = '"novo"."solicitantes"'


class AddressSolicitant(models.Model):
    id = models.AutoField(primary_key=True)
    solicitant = models.ForeignKey(RefactoredSolicitant, on_delete=models.DO_NOTHING, db_column='solicitant', blank=True)
    avenue = models.CharField(max_length=255, null=True, blank=True)
    no_apto = models.CharField(max_length=250, null=True, blank=True)
    zone = models.IntegerField( null=True, blank=True)
    colonia = models.CharField(max_length=255, null=True, blank=True)
    finca = models.CharField(max_length=255, null=True, blank=True)
    department_residence = models.ForeignKey(Departamentos, on_delete=models.DO_NOTHING, db_column='department_residence', blank=True)
    residence_municipality = models.ForeignKey(Municipios, on_delete=models.DO_NOTHING, db_column='residence_municipality', blank=True)

    class Meta:
        db_table = '"novo"."solicitant_address"'


class Rate(models.Model):
    id = models.AutoField(primary_key=True)
    type_rate = models.IntegerField()
    rate = models.CharField(max_length=255)
    limit_rate = models.CharField(max_length=255)

    class Meta:
        db_table = '"novo"."rates"'


class RateAmount(models.Model):
    id = models.AutoField(primary_key=True)
    date_rate = models.DateTimeField(auto_now_add=True)
    address = models.ForeignKey(AddressSolicitant, on_delete=models.CASCADE, null=True, blank=True)
    rate_amount = models.ForeignKey(Rate, on_delete=models.DO_NOTHING, null=True, blank=True)
    amount = models.DecimalField(null=True, blank=True, max_digits=10, decimal_places=2)
    folio = models.ForeignKey(Main_folio, on_delete=models.CASCADE, null=True, blank=True)
    eliminado = models.BooleanField(default=False)

    class Meta:
        db_table = '"novo"."rate_amounts"'


class PersonalReference(models.Model):
    id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=255, blank=True)
    telephone = models.CharField(max_length=40, blank=True)
    folio = models.ForeignKey(Main_folio, on_delete=models.CASCADE, blank=True)
    eliminado = models.BooleanField(default=False)

    # QA Siro 16. 
    TYPE_CHOICES = [
        ('F', 'Family'),
        ('P', 'Personal'),
    ]
    type = models.CharField(max_length=1, choices=TYPE_CHOICES, blank=False)

    class Meta:
        db_table = '"novo"."personal_references"'
        managed = False

class TiposStatus(models.Model):
    id = models.CharField(max_length=255, primary_key=True)
    visible_departamento = models.IntegerField()
    visible_rol = models.IntegerField()
    status_siguiente = models.CharField(max_length=255)
    descripcion = models.CharField(max_length=300, null=True, blank=True)
    es_status_abierto = models.BooleanField(default=False)
    es_estado_fin = models.BooleanField(default=False)
    status_alternativo = models.CharField(max_length=255, null=True, blank=True)
    descripcion_decision = models.CharField(max_length=300, null=True, blank=True)

    class Meta:
        db_table = '"novo"."tipos_status"'
        managed = False

class UserDepartamentos(models.Model):
    direccion_id = models.IntegerField(primary_key=True)
    descripcion = models.CharField(max_length=200)

    class Meta:
        db_table = '"novo"."users_direccionuser"'
        managed = False

class AuthGroup(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=150, unique=True)

    class Meta:
        db_table = '"novo"."auth_group"'
        managed = False

class Seguimientos(models.Model):
    id = models.AutoField(primary_key=True)
    folio_id = models.UUIDField()
    id_usuario = models.IntegerField()
    asunto = models.CharField(max_length=150)
    contenido = models.CharField(max_length=1000, null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    fecha_editado = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = '"novo"."seguimientos"'
        managed = False

class Observaciones(models.Model):
    id = models.AutoField(primary_key=True)
    folio_id = models.UUIDField(null=True, blank=True)
    id_usuario = models.IntegerField(null=True, blank=True)
    contenido = models.CharField(max_length=1000, null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = '"novo"."observaciones"'
        managed = False

# para banca
class CuentaBancaria(models.Model):
    id_cuenta_bancaria = models.AutoField(primary_key=True)
    id_solicitante = models.IntegerField(null=True, blank=True)
    id_solicitud = models.ForeignKey(Main_folio, on_delete=models.CASCADE , db_column="id_folio")
    fecha_creacion = models.DateField(auto_now_add=True)
    correlativo = models.CharField(max_length=50, blank=True, null=True)
    anio = models.IntegerField(blank=True, null=True)
    correlativo_anio = models.IntegerField(blank=True, null=True)
    estado = models.CharField(max_length=50)
    saldo_actual = models.DecimalField(max_digits=10, decimal_places=2)

    def process_payment(self, payment_amount, description):
        with transaction.atomic():
            # Assuming we fetch the last entry directly
            last_entry = HistorialDeuda.objects.filter(cuenta_bancaria=self).latest('fecha')
            new_balance = last_entry.saldo_actual - payment_amount

            # Create a new payment entry
            payment = Pago.objects.create(
                cuenta_bancaria=self,
                monto=-payment_amount,  # Negative because it reduces the debt
                fecha_pago=timezone.now().date()
            )

            # Update the debt history
            HistorialDeuda.objects.create(
                cuenta_bancaria=self,
                fecha=timezone.now().date(),
                saldo_inicial=last_entry.saldo_actual,
                saldo_actual=new_balance,
                descripcion=description
            )

            # Then update the account balance
            self.saldo_actual = new_balance
            self.save()    
    class Meta:
        db_table = '"novo"."cuentas_bancarias"'
        managed = True


class Pago(models.Model):
    id_pago = models.AutoField(primary_key=True)
    cuenta_bancaria = models.ForeignKey(CuentaBancaria, on_delete=models.CASCADE, db_column="id_cuenta_bancaria")
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_pago = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=50, default='Pendiente')
    aprobado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True , db_column="aprobado_por")
    aprobado_fecha = models.DateTimeField(null=True, blank=True)
    id_tipo_pago = models.IntegerField()
    id_usuario_creado = models.IntegerField()

    class Meta:
        db_table = '"novo"."pagos"'
        managed = True

class HistorialPago(models.Model):
    id_historial_pago = models.AutoField(primary_key=True)
    cuenta_bancaria = models.ForeignKey(CuentaBancaria, on_delete=models.CASCADE , db_column="id_cuenta_bancaria")
    pago = models.ForeignKey(Pago, on_delete=models.CASCADE , db_column="id_pago")
    fecha_transaccion = models.DateField()
    estado = models.CharField(max_length=50)

    class Meta:
        db_table = '"novo"."historial_pagos"'
        managed = True

class TipoDetallePago(models.Model):
    id_tipo_detalle_pago = models.AutoField(primary_key=True)
    descripcion = models.CharField(max_length=255)
    tipo_movimiento = models.IntegerField(blank=True)

    class Meta:
        db_table = '"novo"."tipos_detalle_pago"'
        managed = True

class DetallePago(models.Model):
    id_detalle_pago = models.AutoField(primary_key=True)
    pago = models.ForeignKey(Pago, on_delete=models.CASCADE , db_column="id_pago")
    tipo_detalle_pago = models.ForeignKey(TipoDetallePago, on_delete=models.CASCADE , db_column="id_tipo_detalle_pago")
    monto_detalle = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = '"novo"."detalles_pagos"'
        managed = True

class HistorialDeuda(models.Model):
    id_historial_deuda = models.AutoField(primary_key=True)
    cuenta_bancaria = models.ForeignKey(CuentaBancaria, on_delete=models.CASCADE , db_column="id_cuenta_bancaria")
    fecha = models.DateField(auto_now_add=True)
    saldo_inicial = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    saldo_actual = models.DecimalField(max_digits=10, decimal_places=2)
    descripcion = models.CharField(max_length=255, blank=True, null=True)
    id_pago = models.IntegerField(blank=True)

    class Meta:
        db_table = '"novo"."historial_deudas"'
        managed = True

class PaymentDocument(models.Model):
    pago = models.ForeignKey(Pago, related_name='documents', on_delete=models.CASCADE)
    document = models.FileField(upload_to='payment_documents/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = '"novo"."banca_constancia_pago"'


# para banca ends
class FolioRolUsuarioAsignado(models.Model):
    id = models.AutoField(primary_key=True)
    folio_id = models.UUIDField()
    usuario_id = models.BigIntegerField()
    rol_id = models.IntegerField()
    direccion_id = models.IntegerField()
    id_usuario_asigno = models.IntegerField()
    fecha_asignado = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = '"novo"."folio_rol_usuario_asignado"'

class VistaFolioTipoStatus(models.Model):
    id = models.UUIDField(primary_key=True)
    correlative = models.CharField(max_length=255)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    ethnic_id = models.IntegerField()
    user_id = models.BigIntegerField()
    status = models.CharField(max_length=255)
    status_anterior = models.CharField(max_length=255)
    historial_status = models.JSONField()
    visible_departamento = models.IntegerField()
    visible_rol = models.IntegerField()
    es_status_abierto = models.BooleanField()
    sede_asignada = models.IntegerField(null=True, blank=True)
    usuarios_asignados = ArrayField(models.BigIntegerField(), blank=True, null=True)

    class Meta:
        managed = False
        db_table = '"novo"."vista_folio_tipo_status"'

class VistaIntUserGroups(models.Model):
    id = models.BigAutoField(primary_key=True)
    last_login = models.DateTimeField(null=True, blank=True)
    is_superuser = models.BooleanField()
    email = models.EmailField(max_length=254)
    dpi = models.CharField(max_length=13, blank=True, null=True)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=20, blank=True, null=True)
    renglon_id = models.IntegerField()
    direccion_id = models.IntegerField()
    tipo_cuenta = models.CharField()
    status = models.CharField(max_length=1)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    primer_nombre = models.CharField(null=True)
    segundo_nombre = models.CharField(null=True, blank=True)
    otros_nombres = models.CharField(null=True, blank=True)
    primer_apellido = models.CharField(null=True)
    segundo_apellido = models.CharField(null=True, blank=True)
    apellido_casada = models.CharField(null=True, blank=True)
    group_ids = ArrayField(models.IntegerField(), blank=True, null=True)

    class Meta:
        managed = False
        db_table = '"novo"."vista_int_user_groups"'

class VistaUserGroups(models.Model):
    id = models.BigAutoField(primary_key=True)
    email = models.EmailField(max_length=254)
    is_active = models.BooleanField()
    is_staff = models.BooleanField()
    dpi = models.CharField(max_length=13, blank=True, null=True)
    nit = models.CharField(max_length=15, blank=True, null=True)
    passport = models.CharField(max_length=20, blank=True, null=True)
    renglon_id = models.IntegerField()
    direccion_id = models.IntegerField()
    group_ids = ArrayField(models.IntegerField(), blank=True, null=True)

    class Meta:
        managed = False
        db_table = '"novo"."vista_user_groups"'

class ViewAllUsers(models.Model):
    id = models.BigAutoField(primary_key=True)
    last_login = models.DateTimeField(null=True, blank=True)
    is_superuser = models.BooleanField(null=True, blank=True)
    email = models.CharField(max_length=255)
    dpi = models.CharField(max_length=255, null=True, blank=True)
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    nit = models.CharField(max_length=255, null=True, blank=True)
    passport = models.CharField(max_length=255, null=True, blank=True)
    renglon_id = models.BigIntegerField(null=True, blank=True)
    direccion_id = models.IntegerField(null=True, blank=True)
    tipo_cuenta = models.CharField(max_length=255)
    status = models.CharField(max_length=255)
    approval_date = models.DateTimeField(null=True, blank=True)
    deactivation_date = models.DateTimeField(null=True, blank=True)
    primer_nombre = models.CharField(max_length=255)
    segundo_nombre = models.CharField(max_length=255, null=True, blank=True)
    otros_nombres = models.CharField(max_length=255, null=True, blank=True)
    primer_apellido = models.CharField(max_length=255)
    segundo_apellido = models.CharField(max_length=255, null=True, blank=True)
    apellido_casada = models.CharField(max_length=255, null=True, blank=True)
    group_ids = ArrayField(models.IntegerField(), blank=True, null=True)
    user_type = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = '"novo"."view_all_users"'

# models.py

class CesionDetail(models.Model):
    folio = models.ForeignKey(Main_folio, on_delete=models.CASCADE)  # Link to the existing folio
    escritura_publica_no = models.CharField(max_length=255)
    colegiado_no = models.CharField(max_length=255)
    notario = models.CharField(max_length=255)
    fecha = models.DateField()
    contrato_vencimiento = models.CharField(max_length=255)
    exp_anterior_no = models.CharField(max_length=255)
    arrendamiento_compraventa = models.BooleanField()  # True if "Con mejoras", False otherwise
    direccion = models.TextField()  # Store the address as a large text field
    zona = models.CharField(max_length=50)
    departamento = models.ForeignKey(Departamentos, on_delete=models.DO_NOTHING)
    municipio = models.ForeignKey(Municipios, on_delete=models.DO_NOTHING)
    area_total = models.DecimalField(max_digits=10, decimal_places=2)  # Store area in square meters
    finca_parcela = models.CharField(max_length=255)

    derechos_otorgados = models.CharField(max_length=255, null=True, blank=True)
    no_apto = models.CharField(max_length=255, null=True, blank=True)
    colonia = models.CharField(max_length=255, null=True, blank=True)
    
    class Meta:
        db_table = '"novo"."cesion_details"'

class FolioTipoTramite(models.Model):
    folio = models.OneToOneField(Main_folio, on_delete=models.CASCADE, primary_key=True)
    tipo_tramite = models.CharField(max_length=100)

    class Meta:
        db_table = '"novo"."folio_tipo_tramite"'


# QA Siro 2.
class ProrrogaDetail(models.Model):
    folio = models.ForeignKey(Main_folio, on_delete=models.CASCADE)  # Link to the existing folio
    escritura_publica_no = models.CharField(max_length=255)
    colegiado_no = models.CharField(max_length=255)
    notario = models.CharField(max_length=255)
    fecha = models.DateField()
    direccion = models.CharField(max_length=255)
    no_apto = models.CharField(max_length=255, null=True, blank=True)
    zona = models.CharField(max_length=50)
    colonia = models.CharField(max_length=255, null=True, blank=True)
    departamento = models.ForeignKey(Departamentos, on_delete=models.DO_NOTHING)
    municipio = models.ForeignKey(Municipios, on_delete=models.DO_NOTHING)
    finca_parcela = models.CharField(max_length=255, null=True, blank=True)
    fecha_vencimiento = models.DateField()
    dias_para_vencimiento = models.IntegerField(null=True, blank=True)

    class Meta:
        db_table = '"novo"."prorroga_details"'


class SucesionDetail(models.Model):
    folio = models.ForeignKey(Main_folio, on_delete=models.CASCADE)
    fecha = models.DateField()  # DateField for dates
    emitido_por = models.CharField(max_length=255)  # CharField with a max length of 255 characters
    colegiado_no = models.CharField(max_length=255)  # CharField for the colegiado number
    notario = models.BooleanField()  # BooleanField for notary
    juez = models.BooleanField()     # BooleanField for judge
    organo_jurisdiccional = models.CharField(max_length=255, blank=True, null=True)  # Optional field
    heredero_anterior = models.CharField(max_length=255)  # CharField for previous heir's name
    class Meta:
        db_table = '"novo"."sucesion_details"'  # This sets the table name in the database

class Heredero(models.Model):
    folio = models.ForeignKey(Main_folio, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=255)  # CharField for previous heir's name
    class Meta:
        db_table = '"novo"."heredero"'  # This sets the table name in the database


class DireccionInmueble(models.Model):
    avenue = models.CharField(max_length=255, blank=True, null=True)
    no_apto = models.CharField(max_length=250, blank=True, null=True)
    zone = models.IntegerField(blank=True, null=True)
    colonia = models.CharField(max_length=255, blank=True, null=True)
    finca = models.CharField(max_length=255, blank=True, null=True)
    department_residence = models.ForeignKey(Departamentos, on_delete=models.DO_NOTHING, db_column='department_residence', blank=True)
    residence_municipality = models.ForeignKey(Municipios, on_delete=models.DO_NOTHING, db_column='residence_municipality', blank=True)
    folio = models.ForeignKey(Main_folio, on_delete=models.CASCADE)

    class Meta:
        db_table = '"novo"."direccion_inmueble"'

    def __str__(self):
        return f"Direccion {self.id} - Folio {self.folio_id}"
    

class FolioWithTipo(models.Model):
    folio_id = models.UUIDField(primary_key=True)  # UUID type for the folio ID
    correlative = models.CharField(max_length=255)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    status = models.CharField(max_length=50, null=True, blank=True)
    status_anterior = models.CharField(max_length=50, null=True, blank=True)
    historial_status = models.JSONField(null=True, blank=True)  # For JSONB data
    sede_asignada = models.IntegerField(null=True, blank=True)
    tipo_tramite = models.CharField(max_length=50)

    class Meta:
        managed = False  # This tells Django not to try to create or modify the view
        db_table = '"novo"."vw_folios_with_tipo"'  # Name of the view in the DB


class VistaFolioExtended(models.Model):
    id = models.UUIDField(primary_key=True)
    correlative = models.CharField(max_length=255)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    ethnic_id = models.IntegerField()
    user_id = models.BigIntegerField()
    status = models.CharField(max_length=255)
    status_anterior = models.CharField(max_length=255)
    historial_status = models.JSONField()
    sede_asignada = models.IntegerField(null=True, blank=True)
    visible_departamento = models.IntegerField()
    visible_rol = models.IntegerField()
    es_status_abierto = models.BooleanField()
    usuarios_asignados = ArrayField(models.BigIntegerField(), blank=True, null=True)
    tipo_tramite = models.CharField(max_length=255)  # New field

    class Meta:
        managed = False
        db_table = '"novo"."vista_folio_extended"'


# QA Siro 2. ends