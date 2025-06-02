from rest_framework import serializers
#from .models import AsignacionDireccion, City, Convenios, Archivos, Direcciones, Estados, State, TiposEstado, Seguimientos, Asignaciones
#from .models import Usuario, Solicitud, Servicio, CoberturaServicio, TiposDocumento, Documento
from .models import *


""" class ArchivosSerializer(serializers.ModelSerializer):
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
 """
class DepartamentosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Departamentos
        fields = '__all__'

class MunicipiosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Municipios
        fields = '__all__'

class EthnicSerializer(serializers.ModelSerializer):
    class Meta:
        model = EthnicGroup
        fields = '__all__'

class RateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rate
        fields = '__all__'

class DocumentFormSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentForm
        fields = ['id', 'document_form']

# class SolicitantSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Solicitant
#         fields = '__all__'
        
# class FolioSerializer(serializers.ModelSerializer):
#     document_form = DocumentFormSerializer()
#     ethnic = EthnicSerializer()
#     #user = ExternalUserSerializer()

#     class Meta:
#         model = Folio
#         fields = '__all__'


class Main_folioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Main_folio
        fields = '__all__'

class FileStorageSerializer(serializers.ModelSerializer):
    class Meta:
        model = FileStorage
        fields = '__all__'
    
    def create(self, validated_data):
        file_instance = FileStorage.objects.create(**validated_data)
        
        file_instance.file_name = file_instance.file.name
        file_instance.file_length = file_instance.file.size / (1024 * 1024)
        file_instance.file_path = file_instance.file.path
        file_instance.save()
        return file_instance

class RateAmountSerializer(serializers.ModelSerializer):
    class Meta:
        model = RateAmount
        fields = '__all__'

class PersonalReferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = PersonalReference
        fields = '__all__'

class AddressSolicitantSerializer(serializers.ModelSerializer):
    class Meta:
        model = AddressSolicitant
        fields = '__all__'

class DireccionInmuebleSerializer(serializers.ModelSerializer):
    class Meta:
        model = DireccionInmueble
        fields = '__all__'

class RefactoredSolicitantSerializer(serializers.ModelSerializer):
    class Meta:
        model = RefactoredSolicitant
        fields = '__all__'

class DocumentTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentType
        fields = '__all__'

class TiposStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = TiposStatus
        fields = '__all__'

class UserDepartamentosSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserDepartamentos
        fields = '__all__'

class AuthGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuthGroup
        fields = '__all__'

class SeguimientosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seguimientos
        fields = '__all__'
        ref_name = "Ocret_Seguimientos"

class ObservacionesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Observaciones
        fields = '__all__'

# banca starts
class CuentaBancariaSerializer(serializers.ModelSerializer):
    class Meta:
        model = CuentaBancaria
        fields = '__all__'

class PagoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pago
        fields = '__all__'

class HistorialPagoSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistorialPago
        fields = '__all__'

class TipoDetallePagoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoDetallePago
        fields = '__all__'

class DetallePagoSerializer(serializers.ModelSerializer):
    class Meta:
        model = DetallePago
        fields = '__all__'

class HistorialDeudaSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistorialDeuda
        fields = '__all__'
    

# banca ends
class FolioRolUsuarioAsignadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = FolioRolUsuarioAsignado
        fields = '__all__'

class VistaFolioTipoStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = VistaFolioTipoStatus
        fields = '__all__'

class VistaIntUserGroupsSerializer(serializers.ModelSerializer):
    class Meta:
        model = VistaIntUserGroups
        fields = '__all__'

class VistaUserGroupsSerializer(serializers.ModelSerializer):
    class Meta:
        model = VistaUserGroups
        fields = '__all__'

class ViewAllUsersSerializer(serializers.ModelSerializer):
    class Meta:
        model = ViewAllUsers
        fields = '__all__'
    
# serializers.py

class CesionDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = CesionDetail
        fields = '__all__'

# QA Siro 2.
class ProrrogaDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProrrogaDetail
        fields = '__all__'    

class SucesionDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = SucesionDetail
        fields = '__all__'     

class HerederoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Heredero
        fields = '__all__' 

class FolioTipoTramiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = FolioTipoTramite
        fields = '__all__'

class FolioWithTipoSerializer(serializers.ModelSerializer):
    class Meta:
        model = FolioWithTipo
        fields = '__all__'

class VistaFolioExtendedSerializer(serializers.ModelSerializer):
    class Meta:
        model = VistaFolioExtended
        fields = '__all__'


