from rest_framework import serializers
from .models import AsignacionDireccion, Convenios, Archivos, Direcciones, Estados, TiposEstado, Seguimientos, Asignaciones
from .models import Usuario, Solicitud, Servicio, CoberturaServicio, TiposDocumento, Documento

class ArchivosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Archivos
        fields = '__all__'

#devuelve todas las columnas excepto el blob, acelera consultas
class ArchivosLightSerializer(serializers.ModelSerializer):
    class Meta:
        model = Archivos
        fields = ['id_archivo', 'tipo', 'id_foranea', 'eliminado', 'nombre', 'content_type']#no incluye blob

class ConveniosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Convenios
        fields = '__all__'

class EstadosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Estados
        fields = '__all__'

class TiposEstadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TiposEstado
        fields = '__all__'

class SeguimientosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seguimientos
        fields = '__all__'
        ref_name = "Sit_Seguimientos"

class AsignacionesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asignaciones
        fields = '__all__'

class AsignacionDireccionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AsignacionDireccion
        fields = '__all__'

class DireccionesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Direcciones
        fields = '__all__'

class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = '__all__'

class SolicitudSerializer(serializers.ModelSerializer):
    class Meta:
        model = Solicitud
        fields = '__all__'

class ServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Servicio
        fields = '__all__'

class CoberturaServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoberturaServicio
        fields = '__all__'

class TiposDocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TiposDocumento
        fields = '__all__'

class DocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Documento
        fields = '__all__'

class SolicitudJoinSerializer(serializers.Serializer):
    id_solicitud = serializers.IntegerField()
    tipo_persona = serializers.IntegerField()
    tipo_solicitud = serializers.IntegerField()
    id_usuario = serializers.IntegerField()
    nombre_encargado = serializers.CharField(max_length=255)
    puesto_encargado = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    telefono_fijo = serializers.IntegerField()
    telefono_movil = serializers.IntegerField()
    fecha = serializers.DateTimeField()
    estado = serializers.DictField(allow_null = True, required = False)
    seguimientos = serializers.ListField(allow_null = True, required = False)
    servicios = serializers.ListField(allow_null = True, required = False)
    documentos = serializers.ListField(allow_null = True, required = False)