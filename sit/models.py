import uuid
from django.db import models
from django.utils.deconstruct import deconstructible

# Create your models here.
class Archivos(models.Model):
    id_archivo = models.AutoField(primary_key=True)
    archivo = models.BinaryField(null=True, blank=True)
    tipo = models.SmallIntegerField(null=True, blank=True)
    id_foranea = models.IntegerField(null=True, blank=True)
    eliminado = models.BooleanField(default=False, blank=True)
    nombre = models.CharField(max_length=80, null=True, blank=True)
    content_type = models.CharField(max_length=20, null=True, blank=True)

    class Meta:
        db_table = '"SICON"."archivos"'

class Convenios(models.Model):
    id_convenio = models.AutoField(primary_key=True)
    fecha_suscripcion = models.DateTimeField(null=True, blank=True)
    no_convenio = models.CharField(max_length=80, blank=True)
    partes = models.CharField(null=True, blank=True)
    objeto = models.CharField(null=True, blank=True)
    plazo = models.CharField(max_length=80, null=True, blank=True)
    fecha_vencimiento = models.DateTimeField(null=True, blank=True)
    comentarios = models.CharField( null=True, blank=True)
    eliminado = models.BooleanField(default=False, blank = True)

    class Meta:
        db_table = '"SICON"."convenios"'

class Estados(models.Model):
    id_estado = models.AutoField(primary_key=True)
    tipo = models.SmallIntegerField(blank=True)
    fecha = models.DateTimeField(blank=True)
    actual = models.BooleanField(default=True, blank=True)
    id_solicitud = models.IntegerField(null=True, blank=True)
    id_usuario = models.IntegerField(null=True, blank=True)

    class Meta:
        db_table = '"SICON"."estados"'

class TiposEstado(models.Model):
    id_tipo = models.SmallIntegerField(primary_key=True)
    nombre = models.CharField(max_length=50)
    nombre_devolucion = models.CharField(max_length=50)

    class Meta:
        db_table = '"SICON"."tipos_estado"'

class Asignaciones(models.Model):
    id_asignacion = models.AutoField(primary_key=True)
    id_convenio = models.IntegerField(blank=True)
    id_usuario = models.IntegerField(null=True, blank=True)
    no_oficio = models.CharField(max_length=30, blank=True)
    notas = models.CharField(null=True, blank=True)
    fecha = models.DateTimeField(null=True, blank=True)
    

    class Meta:
        db_table = '"SICON"."asignaciones"'

class AsignacionDireccion(models.Model):
    id = models.AutoField(primary_key=True)
    id_convenio = models.IntegerField(blank=True, null=True)
    id_direccion = models.SmallIntegerField(blank=True, null=True)
    activa = models.BooleanField(blank=True, null=True)
    fecha_actualizacion = models.DateTimeField(blank=True, null=True)
    fecha_asignacion = models.DateTimeField(blank=True, null=True)
    indicaciones = models.CharField(null=True, blank=True)

    class Meta:
        db_table = '"SICON"."asignaciones_direccion"'

class Seguimientos(models.Model):
    id_seguimiento = models.AutoField(primary_key=True)
    id_solicitud = models.IntegerField(blank=True)
    id_usuario = models.IntegerField(blank=True)
    titulo = models.CharField(max_length=150, null=True, blank=True)
    fecha = models.DateTimeField(null=True, blank=True)
    tipo = models.IntegerField(blank=True)
    descripcion = models.CharField(max_length=300, null=True, blank=True)

    class Meta:
        db_table = '"SICON"."seguimientos"'

class Direcciones(models.Model):
    direccion_id = models.IntegerField(primary_key=True)
    descripcion = models.CharField(max_length=150)
    restrictiva = models.CharField(max_length=1)

    class Meta:
        db_table = '"public"."direccion"'
        
from django.db import models

class Usuario(models.Model):
    id_usuario = models.AutoField(primary_key=True)
    denominacion = models.CharField(max_length=255)
    nombre_representante = models.CharField(max_length=255, null=True, blank=True)
    dpi = models.BigIntegerField(null=True, blank=True)
    nit = models.BigIntegerField(null=True, blank=True)
    direccion = models.CharField(max_length=255, null=True, blank=True)
    email = models.EmailField()
    telefono_fijo = models.BigIntegerField(null=True, blank=True)
    telefono_movil = models.BigIntegerField(null=True, blank=True)

    class Meta:
        db_table = '"SICON"."usuario"'

class Solicitud(models.Model):
    id_solicitud = models.AutoField(primary_key=True)
    tipo_persona = models.IntegerField()
    tipo_solicitud = models.IntegerField(blank=True, null=True)
    id_usuario = models.IntegerField(blank=True, null=True)
    nombre_encargado = models.CharField(max_length=255)
    puesto_encargado = models.CharField(max_length=255)
    email = models.EmailField()
    telefono_fijo = models.BigIntegerField(null=True, blank=True)
    telefono_movil = models.BigIntegerField(null=True, blank=True)
    fecha = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = '"SICON"."solicitud"'

class CoberturaServicio(models.Model):
    id_cobertura = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=255)

    class Meta:
        db_table = '"SICON"."coberturaservicio"'

class Servicio(models.Model):
    id_servicio = models.AutoField(primary_key=True)
    id_solicitud = models.ForeignKey('Solicitud', on_delete=models.CASCADE, db_column='id_solicitud')
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField()
    id_cobertura = models.ForeignKey('CoberturaServicio', on_delete=models.CASCADE, db_column='id_cobertura')

    class Meta:
        db_table = '"SICON"."servicio"'

class TiposDocumento(models.Model):
    id_tipo = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=255)

    class Meta:
        db_table = '"SICON"."tiposdocumento"'

@deconstructible
class PathAndRename(object):
    def __init__(self, sub_path):
        self.path = sub_path

    def __call__(self, instance, filename):
        ext = filename.split('.')[-1]
        # set filename as random string
        filename = '{}.{}'.format(uuid.uuid4(), ext)
        # return the whole path to the file
        return '{}/{}'.format(self.path, filename)

path_and_rename = PathAndRename("documentos")

class Documento(models.Model):
    id_documento = models.AutoField(primary_key=True)
    id_solicitud = models.ForeignKey('Solicitud', on_delete=models.CASCADE, db_column='id_solicitud')
    id_tipo = models.ForeignKey('TiposDocumento', on_delete=models.CASCADE, db_column='id_tipo')
    ruta = models.FileField(upload_to=path_and_rename)
    content_type = models.CharField(max_length=255)

    class Meta:
        db_table = '"SICON"."documento"'