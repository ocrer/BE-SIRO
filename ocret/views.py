import datetime
import statistics
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.models import User
from django.db.models.functions import Cast

from rest_framework.decorators import api_view, parser_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser

# Create your views here.
from rest_framework import generics, viewsets
from rest_framework.views import APIView
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import *
from .serializers import *
from rest_framework.permissions import AllowAny
from rest_framework.decorators import permission_classes
from rest_framework import status

import uuid
from .models import FileStorage
import boto3
from PyPDF2 import PdfMerger

from django.db import transaction

from rest_framework.decorators import action

# Imports
from django.http import FileResponse, Http404
from django.conf import settings
from mimetypes import guess_type
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Main_folio, RefactoredSolicitant, RateAmount, PersonalReference, AddressSolicitant, FileStorage, EthnicGroup, Rate
from .serializers import Main_folioSerializer, RefactoredSolicitantSerializer, RateAmountSerializer, PersonalReferenceSerializer, AddressSolicitantSerializer, FileStorageSerializer, EthnicSerializer, RateSerializer
from rest_framework.exceptions import ValidationError, NotFound
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile

class Main_folioViewSet(viewsets.ModelViewSet):
    queryset = Main_folio.objects.all()
    serializer_class = Main_folioSerializer
    

class RefactoredSolicitantViewSet(viewsets.ModelViewSet):
    queryset = RefactoredSolicitant.objects.all()
    serializer_class = RefactoredSolicitantSerializer
    
class RateViewSet(viewsets.ModelViewSet):
    queryset = Rate.objects.all()
    serializer_class = RateSerializer

class RateAmountViewSet(viewsets.ModelViewSet):
    queryset = RateAmount.objects.all()
    serializer_class = RateAmountSerializer
    

class PersonalReferenceViewSet(viewsets.ModelViewSet):
    queryset = PersonalReference.objects.all()
    serializer_class = PersonalReferenceSerializer

    def create(self, request, *args, **kwargs):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)

            self.perform_create(serializer)

            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except ValidationError as e:
            return Response({
                "error": "Error de validación.",
                "details": e.detail
            }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({
                "error": "Ocurrió un error inesperado.",
                "details": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def update(self, request, *args, **kwargs):
        pk = self.kwargs.get('pk')

        try:
            instance = self.get_queryset().get(pk=pk)
        except PersonalReference.DoesNotExist:
            raise NotFound("La referencia personal no fue encontrada.")

        # Solo actualiza campos presentes en request.data
        for field, value in request.data.items():
            if hasattr(instance, field):
                setattr(instance, field, value)

        try:
            instance.save()
            serializer = self.get_serializer(instance)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

class AddressSolicitantViewSet(viewsets.ModelViewSet):
    queryset = AddressSolicitant.objects.all()
    serializer_class = AddressSolicitantSerializer
    

class EthnicGroupViewSet(viewsets.ModelViewSet):
    queryset = EthnicGroup.objects.all()
    serializer_class = EthnicSerializer

class DepartamentosViewSet(viewsets.ModelViewSet):
    queryset = Departamentos.objects.all()
    serializer_class = DepartamentosSerializer

class MunicipiosViewSet(viewsets.ModelViewSet):
    queryset = Municipios.objects.all()
    serializer_class = MunicipiosSerializer

class DocumentTypeViewSet(viewsets.ModelViewSet):
    queryset = DocumentType.objects.all()
    serializer_class = DocumentTypeSerializer

class TiposStatusViewSet(viewsets.ModelViewSet):
    queryset = TiposStatus.objects.all()
    serializer_class = TiposStatusSerializer

class UserDepartamentosViewSet(viewsets.ModelViewSet):
    queryset = UserDepartamentos.objects.all()
    serializer_class = UserDepartamentosSerializer

class AuthGroupViewSet(viewsets.ModelViewSet):
    queryset = AuthGroup.objects.all()
    serializer_class = AuthGroupSerializer

class SeguimientosViewSet(viewsets.ModelViewSet):
    queryset = Seguimientos.objects.all()
    serializer_class = SeguimientosSerializer

class ObservacionesViewSet(viewsets.ModelViewSet):
    queryset = Observaciones.objects.all()
    serializer_class = ObservacionesSerializer

class VistaFolioTipoStatusViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = VistaFolioTipoStatus.objects.all()
    serializer_class = VistaFolioTipoStatusSerializer

class FolioRolUsuarioAsignadoViewSet(viewsets.ModelViewSet):
    queryset = FolioRolUsuarioAsignado.objects.all()
    serializer_class = FolioRolUsuarioAsignadoSerializer

class VistaIntUserGroupsViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = VistaIntUserGroups.objects.all()
    serializer_class = VistaIntUserGroupsSerializer

class ViewAllUsersViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ViewAllUsers.objects.all()
    serializer_class = ViewAllUsersSerializer

s3 = boto3.client('s3')
bucket_name = 'folio_bucket'


class FileStorageViewSet(viewsets.ModelViewSet):
    queryset = FileStorage.objects.all()
    serializer_class = FileStorageSerializer
    parser_classes = [MultiPartParser, FormParser]

    @action(detail=False, methods=['post'])
    def upload(self, request):
        user_id = request.data.get('user_id')
        folio_id = request.data.get('folio_id')
        id_foranea = request.data.get('id_foranea')
        file = request.FILES['file']
        
        user = get_object_or_404(User, id=user_id)
        folio = get_object_or_404(Main_folio, id=folio_id)        
        
        file_storage = FileStorage(
            file=file,
            file_name=file.name,
            content_type=file.content_type,
            file_length=file.size / (1024 * 1024),
            user=user,
            folio=folio,
            id_foranea=id_foranea
        )
        file_storage.save()
        
        return JsonResponse({'id': file_storage.id, 'file_name': file_storage.file.name, 'file_url': file_storage.file.url}, status=201)
    
def generar_consolidado_pdf(request, user_id, folio_id): 
    # Obtener los archivos PDF del usuario filtrando también por folio_id
    print(f"Buscando archivos PDF para el usuario con ID: {user_id} y folio ID: {folio_id}")
    archivos_pdf = FileStorage.objects.filter(user=user_id, folio=folio_id, eliminado=False)

    # Mostrar la consulta que se está ejecutando
    print(f"Consulta ejecutada: {archivos_pdf.query}")

    # Verificar si hay archivos encontrados
    if not archivos_pdf.exists():
        print("No se encontraron archivos PDF para el usuario.")
        return HttpResponse("No hay archivos PDF para consolidar", status=404)
    
    print(f"Se encontraron {archivos_pdf.count()} archivos PDF para el usuario con ese folio.")

    # Crear un objeto PdfMerger para combinar los PDFs
    merger = PdfMerger()

    # Agregar todos los archivos PDF al objeto PdfMerger
    for archivo in archivos_pdf:
        file_path = archivo.file.path
        print(f"Agregando archivo al consolidado: {file_path}")
        with open(file_path, 'rb') as pdf_file:
            merger.append(pdf_file)

    # Guardar el PDF consolidado en memoria
    consolidated_filename = f"consolidado_folio_{folio_id}.pdf"
    consolidated_path = os.path.join(settings.MEDIA_ROOT, consolidated_filename)
    
    print(f"Guardando el archivo consolidado en: {consolidated_path}")
    
    with open(consolidated_path, 'wb') as output_pdf:
        merger.write(output_pdf)

    # Enviar el archivo PDF consolidado como respuesta
    with open(consolidated_path, 'rb') as pdf_file:
        response = HttpResponse(pdf_file.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename={consolidated_filename}'
        print(f"Archivo consolidado enviado: {consolidated_filename}")
        return response


def serve_file(request, file_path):
    full_path = os.path.normpath(os.path.join(settings.MEDIA_ROOT, file_path))
    if not full_path.startswith(settings.MEDIA_ROOT):
        raise Http404('File not found')

    if not os.path.exists(full_path):
        raise Http404('File does not exist')

    content_type, _ = guess_type(full_path)
    content_type = content_type or 'application/octet-stream'

    return FileResponse(open(full_path, 'rb'), content_type=content_type, as_attachment=True, filename=os.path.basename(full_path))

class EliminarDocumentoView(APIView):
    def get(self, request, pk):
        file_storage = get_object_or_404(FileStorage, pk=pk)
        file_storage.eliminado = True
        file_storage.save()
        return JsonResponse({'success': True, 'eliminado': file_storage.eliminado})

class FiltroFolio(APIView):
    def get(self, request):
        departamento = request.GET.get('d')
        rol = request.GET.get('r')
        if departamento is None or rol is None:
            return Response({'status': 'No se recibió rol o departamento.'}, 400)
        
        queryset = VistaFolioTipoStatus.objects.filter(visible_departamento=int(departamento),visible_rol=int(rol))
        folios = Main_folioSerializer(queryset, many=True).data
        
        for folio in folios:
            status_query = TiposStatus.objects.filter(pk=folio['status']).first()
            status = TiposStatusSerializer(status_query)
            folio['status_detalle'] = status.data

            solicitante_query = RefactoredSolicitant.objects.filter(folio_id=folio['id']).first()
            solicitante = RefactoredSolicitantSerializer(solicitante_query)
            folio['solicitante'] = solicitante.data
            """
            etnia_query = EthnicGroup.objects.filter(id=folio['ethnic_id']).first()
            etnia = EthnicSerializer(etnia_query)
            folio['etnia'] = etnia.data['ethnic']

            referencias_query = PersonalReference.objects.filter(folio_id=folio['id'])
            referencias = PersonalReferenceSerializer(referencias_query, many=True)
            folio['referencias'] = referencias.data

            observaciones_query = Observaciones.objects.filter(folio_id=folio['id'])
            observaciones = ObservacionesSerializer(observaciones_query, many=True)
            folio['observaciones'] = observaciones.data

            seguimientos_query = Seguimientos.objects.filter(folio_id=folio['id'])
            seguimientos = SeguimientosSerializer(seguimientos_query, many=True)
            folio['seguimientos'] = seguimientos.data

            files_query = FileStorage.objects.filter(folio_id=folio['id'])
            files = FileStorageSerializer(files_query, many=True)
            folio['files'] = files.data"""

            rate_amounts_query = RateAmount.objects.filter(folio_id=folio['id'])
            rate_amounts = RateAmountSerializer(rate_amounts_query, many=True)
            folio['rates'] = rate_amounts.data

            if len(folio['rates']) > 0:
                rate_amount = folio['rates'][0]
                residencia_query = AddressSolicitant.objects.filter(id=rate_amount['address']).first()
                residencia = AddressSolicitantSerializer(residencia_query).data
                folio['residencia'] = residencia
                rate_amount['residencia'] = residencia

                departamento_query = Departamentos.objects.filter(id=residencia['department_residence']).first()
                departamento = DepartamentosSerializer(departamento_query)
                folio['departamento'] = departamento.data['departamento_name']
                rate_amount['residencia']['departamento'] = departamento.data['departamento_name']
                """
                municipio_query = Municipios.objects.filter(id=residencia['residence_municipality']).first()
                municipio = MunicipiosSerializer(municipio_query)
                rate_amount['residencia']['municipio'] = municipio.data['municipio']

                rate_query = Rate.objects.filter(id=rate_amount['rate_amount']).first()
                rate = RateSerializer(rate_query)
                rate_amount['rate'] = rate.data
                """


        return Response(folios)
    
# class GetSolicitudesAsignadas(APIView):
#     def get(self, request):
#         id_usuario = request.GET.get('u')
#         usuario_query = VistaUserGroups.objects.filter(id=id_usuario).first()
#         usuario = VistaUserGroupsSerializer(usuario_query).data

#         if 10 in usuario['group_ids'] or usuario.get('direccion_id') is None:#si es externo
#             #obtener las solicitudes creadas por usuario
#             solicitudes_query = VistaFolioTipoStatus.objects.filter(user_id=usuario['id']).order_by('-created_at')
            
#         elif (6 in usuario['group_ids'] and usuario.get('direccion_id') == 2) or 1 in usuario['group_ids'] or 2 in usuario['group_ids'] or 3 in usuario['group_ids'] or usuario.get('direccion_id') == 5:#si puede ver todo (padre, director, admin, tecnico secre general)
#             #obtener todas las solicitudes
#             solicitudes_query = VistaFolioTipoStatus.objects.all().order_by('-created_at')
            
#         else:
#             #obtener las solicitudes asignadas al usuario
#             solicitudes_query = VistaFolioTipoStatus.objects.filter(usuarios_asignados__contains=[usuario['id']])
        
#         solicitudes = VistaFolioTipoStatusSerializer(solicitudes_query, many=True).data

#         for solicitud in solicitudes:
#             status_query = TiposStatus.objects.filter(pk=solicitud['status']).first()
#             status = TiposStatusSerializer(status_query)
#             solicitud['status_detalle'] = status.data

#             solicitante_query = RefactoredSolicitant.objects.filter(folio_id=solicitud['id']).first()
#             solicitante = RefactoredSolicitantSerializer(solicitante_query)
#             solicitud['solicitante'] = solicitante.data

#             rate_amounts_query = RateAmount.objects.filter(folio_id=solicitud['id'])
#             rate_amounts = RateAmountSerializer(rate_amounts_query, many=True)
#             solicitud['rates'] = rate_amounts.data

#             if len(solicitud['rates']) > 0:
#                 rate_amount = solicitud['rates'][0]
#                 residencia_query = AddressSolicitant.objects.filter(id=rate_amount['address']).first()
#                 residencia = AddressSolicitantSerializer(residencia_query).data
#                 solicitud['residencia'] = residencia
#                 rate_amount['residencia'] = residencia

#                 departamento_query = Departamentos.objects.filter(id=residencia['department_residence']).first()
#                 departamento = DepartamentosSerializer(departamento_query)
#                 solicitud['departamento'] = departamento.data['departamento_name']
#                 rate_amount['residencia']['departamento'] = departamento.data['departamento_name']
            
            

#         return Response({'solicitudes':solicitudes, 'groups': usuario['group_ids'], 'direccion_id': usuario.get('direccion_id')})

class GetSolicitudesAsignadas(APIView):
    def get(self, request):
        id_usuario = request.GET.get('u')
        usuario_query = VistaUserGroups.objects.filter(id=id_usuario).first()
        usuario = VistaUserGroupsSerializer(usuario_query).data

        if 10 in usuario['group_ids'] or usuario.get('direccion_id') is None:
            solicitudes_query = VistaFolioTipoStatus.objects.filter(user_id=usuario['id']).order_by('-created_at')
        elif (6 in usuario['group_ids'] and usuario.get('direccion_id') == 2) or 1 in usuario['group_ids'] or 2 in usuario['group_ids'] or 3 in usuario['group_ids'] or usuario.get('direccion_id') == 5:
            solicitudes_query = VistaFolioTipoStatus.objects.all().order_by('-created_at')
        else:
            solicitudes_query = VistaFolioTipoStatus.objects.filter(usuarios_asignados__contains=[usuario['id']])

        solicitudes = VistaFolioTipoStatusSerializer(solicitudes_query, many=True).data

        # Add related data such as `status`, `solicitante`, `rates`, and `residencia`
        for solicitud in solicitudes:
            status_query = TiposStatus.objects.filter(pk=solicitud['status']).first()
            status = TiposStatusSerializer(status_query)
            solicitud['status_detalle'] = status.data

            solicitante_query = RefactoredSolicitant.objects.filter(folio_id=solicitud['id']).first()
            solicitante = RefactoredSolicitantSerializer(solicitante_query)
            solicitud['solicitante'] = solicitante.data

            rate_amounts_query = RateAmount.objects.filter(folio_id=solicitud['id'])
            rate_amounts = RateAmountSerializer(rate_amounts_query, many=True)
            solicitud['rates'] = rate_amounts.data

            # Assuming `tipo_tramite` exists in `VistaFolioTipoStatus`
            solicitud['tipo_tramite'] = solicitud.get('tipo_tramite', None)

            if len(solicitud['rates']) > 0:
                rate_amount = solicitud['rates'][0]
                residencia_query = AddressSolicitant.objects.filter(id=rate_amount['address']).first()
                residencia = AddressSolicitantSerializer(residencia_query).data
                solicitud['residencia'] = residencia
                rate_amount['residencia'] = residencia

                departamento_query = Departamentos.objects.filter(id=residencia['department_residence']).first()
                departamento = DepartamentosSerializer(departamento_query)
                solicitud['departamento'] = departamento.data['departamento_name']
                rate_amount['residencia']['departamento'] = departamento.data['departamento_name']

        return Response({
            'solicitudes': solicitudes,
            'groups': usuario['group_ids'],
            'direccion_id': usuario.get('direccion_id')
        })


    
class FolioDetalle(APIView):
    def get(self, request):
        id = request.GET.get('id')
        
        try:
            queryset = VistaFolioTipoStatus.objects.filter(id=id).first()
            print(f"Query de folio con id {id}: {queryset}")
            folio = VistaFolioTipoStatusSerializer(queryset).data
            print(f"Serialized folio: {folio}")
        except Exception as e:
            return Response({'error': f'Error al cargar folio: {str(e)}'}, status=500)
        
        try:
            status_query = TiposStatus.objects.filter(pk=folio['status']).first()
            print(f"Query status: {status_query}")
            status = TiposStatusSerializer(status_query)
            print(f"Serialized status: {status.data}")
            folio['status_detalle'] = status.data
        except Exception as e:
            return Response({'error': f'Error al cargar el estado del folio: {str(e)}'}, status=500)
        
        try:
            etnia_query = EthnicGroup.objects.filter(id=folio['ethnic_id']).first()
            print(f"Query etnia: {etnia_query}")
            etnia = EthnicSerializer(etnia_query)
            print(f"Serialized etnia: {etnia.data}")
            folio['etnia'] = etnia.data['ethnic']
        except Exception as e:
            return Response({'error': f'Error al cargar la etnia: {str(e)}'}, status=500)

        try:
            solicitante_query = RefactoredSolicitant.objects.filter(folio_id=folio['id']).first()
            print(f"Query solicitante: {solicitante_query}")
            solicitante = RefactoredSolicitantSerializer(solicitante_query).data
            print(f"Serialized solicitante: {solicitante}")
            folio['solicitante'] = solicitante
        except Exception as e:
            return Response({'error': f'Error al cargar el solicitante: {str(e)}'}, status=500)
        
        try:
            solicitante_address_query = AddressSolicitant.objects.filter(solicitant=solicitante.get('id')).first()
            print(f"Query dirección solicitante: {solicitante_address_query}")
            solicitante_address = AddressSolicitantSerializer(solicitante_address_query).data
            print(f"Serialized address del solicitante: {solicitante_address}")
            folio['solicitante_address'] = solicitante_address
        except Exception as e:
            return Response({'error': f'Error al cargar la dirección del solicitante: {str(e)}'}, status=500)
        
        try:
            solicitantes_ex_query = RefactoredSolicitant.objects.filter(folio_id=folio['id'], solicitant_type__gte=2)
            print(f"Query solicitantes externos: {solicitantes_ex_query}")
            solicitantes_ex = RefactoredSolicitantSerializer(solicitantes_ex_query, many=True).data
            print(f"Serialized solicitantes_ex: {solicitantes_ex}")
            folio['solicitantes'] = solicitantes_ex

            # Procesa cada solicitante externo
            for solicitante_ex in folio['solicitantes']:
                print(f"Solicitante externo ID: {solicitante_ex['id']}")
                solicitante_ex_address_query = AddressSolicitant.objects.filter(solicitant=solicitante_ex['id']).first()
                print(f"Query de dirección del solicitante externo {solicitante_ex['id']}: {solicitante_ex_address_query}")
                if solicitante_ex_address_query:
                    solicitante_ex_address = AddressSolicitantSerializer(solicitante_ex_address_query).data
                    print(f"Serialized address del solicitante externo {solicitante_ex['id']}: {solicitante_ex_address}")
                    solicitante_ex['address'] = solicitante_ex_address
                else:
                    print(f"No se encontró dirección para el solicitante externo {solicitante_ex['id']}")
        except Exception as e:
            return Response({'error': f'Error al cargar solicitantes externos: {str(e)}'}, status=500)
                
        try:
            # Fetch all solicitants related to the given folio_id
            solicitants_query = RefactoredSolicitant.objects.filter(folio_id=folio['id'])
            print(f"Query solicitants: {solicitants_query}")

            solicitants_bucket = RefactoredSolicitantSerializer(solicitants_query, many=True).data
            print(f"Serialized solicitants_bucket: {solicitants_bucket}")

            folio['solicitants_bucket'] = solicitants_bucket

            # Process each solicitant and get their address
            for solicitant in folio['solicitants_bucket']:
                print(f"Solicitant ID: {solicitant['id']}")

                # Query for the address of the current solicitant
                solicitant_address_query = AddressSolicitant.objects.filter(solicitant=solicitant['id']).first()
                print(f"Query de dirección del solicitant {solicitant['id']}: {solicitant_address_query}")

                if solicitant_address_query:
                    solicitant_address = AddressSolicitantSerializer(solicitant_address_query).data
                    print(f"Serialized address del solicitant {solicitant['id']}: {solicitant_address}")
                    solicitant['address'] = solicitant_address
                else:
                    print(f"No se encontró dirección para el solicitant {solicitant['id']}")
        except Exception as e:
            return Response({'error': f'Error al cargar solicitants: {str(e)}'}, status=500)

        try:
            referencias_query = PersonalReference.objects.filter(folio_id=folio['id'], eliminado=False)
            referencias = PersonalReferenceSerializer(referencias_query, many=True)
            folio['referencias'] = referencias.data
        except Exception as e:
            return Response({'error': f'Error al cargar las referencias personales: {str(e)}'}, status=500)
        
        try:
            observaciones_query = Observaciones.objects.filter(folio_id=folio['id'])
            observaciones = ObservacionesSerializer(observaciones_query, many=True)
            folio['observaciones'] = observaciones.data
        except Exception as e:
            return Response({'error': f'Error al cargar las observaciones: {str(e)}'}, status=500)

        try:
            seguimientos_query = Seguimientos.objects.filter(folio_id=folio['id'])
            seguimientos = SeguimientosSerializer(seguimientos_query, many=True)
            folio['seguimientos'] = seguimientos.data

            for seguimiento in folio['seguimientos']:
                file_seguimiento_query = FileStorage.objects.filter(content_type='13', id_foranea=seguimiento['id'], eliminado=False)
                files_seguimiento = FileStorageSerializer(file_seguimiento_query, many=True).data
                seguimiento['documentos'] = files_seguimiento
        except Exception as e:
            return Response({'error': f'Error al cargar los seguimientos: {str(e)}'}, status=500)

        try:
            files_query = FileStorage.objects.annotate(
                content_type_int=Cast('content_type', output_field=models.IntegerField())
            ).filter(
                folio_id=folio['id'], 
                content_type_int__lte=12,
                eliminado=False
            )
            files = FileStorageSerializer(files_query, many=True)
            folio['files'] = files.data
        except Exception as e:
            return Response({'error': f'Error al cargar los archivos: {str(e)}'}, status=500)

        try:
            rate_amounts_query = RateAmount.objects.filter(folio_id=folio['id'], eliminado=False)
            rate_amounts = RateAmountSerializer(rate_amounts_query, many=True)
            folio['rates'] = rate_amounts.data

            for rate_amount in folio['rates']:
                residencia_query = AddressSolicitant.objects.filter(id=rate_amount['address']).first()
                residencia = AddressSolicitantSerializer(residencia_query).data
                rate_amount['residencia'] = residencia

                departamento_query = Departamentos.objects.filter(id=residencia['department_residence']).first()
                departamento = DepartamentosSerializer(departamento_query)
                rate_amount['residencia']['departamento_name'] = departamento.data['departamento_name']

                municipio_query = Municipios.objects.filter(id=residencia['residence_municipality']).first()
                municipio = MunicipiosSerializer(municipio_query)
                rate_amount['residencia']['municipio'] = municipio.data['nombre_municipio']

                rate_query = Rate.objects.filter(id=rate_amount['rate_amount']).first()
                rate = RateSerializer(rate_query)
                rate_amount['rate'] = rate.data
        except Exception as e:
            return Response({'error': f'Error al cargar las tarifas: {str(e)}'}, status=500)

        try:
            cuenta_query = CuentaBancaria.objects.filter(id_solicitud=folio['id']).first()
            cuenta = CuentaBancariaSerializer(cuenta_query).data
            folio['cuenta'] = cuenta

            if cuenta['id_solicitud'] is not None:
                pago_query = Pago.objects.filter(cuenta_bancaria=folio['cuenta']['id_cuenta_bancaria'])
                pagos = PagoSerializer(pago_query, many=True).data

                for pago in pagos:
                    deuda_query = HistorialDeuda.objects.filter(id_pago=pago['id_pago']).first()
                    deuda = HistorialDeudaSerializer(deuda_query).data
                    pago['historial_deuda'] = deuda

                    doc_pago_query = FileStorage.objects.filter(content_type='14', id_foranea=pago['id_pago']).first()
                    doc_pago = FileStorageSerializer(doc_pago_query).data
                    pago['documento'] = doc_pago

                folio['movimientos'] = pagos
        except Exception as e:
            return Response({'error': f'Error al cargar la cuenta bancaria o pagos: {str(e)}'}, status=500)
        
        try:
            status_sig_query = TiposStatus.objects.filter(pk=status.data['status_siguiente']).first()
            status_sig = TiposStatusSerializer(status_sig_query)
            folio['status_siguiente'] = status_sig.data
        except Exception as e:
            return Response({'error': f'Error al cargar el estado siguiente: {str(e)}'}, status=500)

        try:
            if folio['status_siguiente']['es_status_abierto'] == False:
                usuarios_siguiente_query = FolioRolUsuarioAsignado.objects.filter(
                    folio_id=folio['id'], 
                    rol_id=folio['status_siguiente']['visible_rol'], 
                    direccion_id=folio['status_siguiente']['visible_departamento']
                )
                usuarios_siguiente = FolioRolUsuarioAsignadoSerializer(usuarios_siguiente_query, many=True)
                
                if len(usuarios_siguiente.data) > 0:
                    folio['status_siguiente']['fue_asignado'] = True
                    folio['status_siguiente']['usuarios'] = []
                else:
                    folio['status_siguiente']['fue_asignado'] = False
                    if folio['status_siguiente']['visible_departamento'] == 3 and folio['sede_asignada'] is not None:
                        usuarios_posibles_sig_q = VistaIntUserGroups.objects.filter(
                            direccion_id=folio['status_siguiente']['visible_departamento'], 
                            group_ids__contains=[folio['status_siguiente']['visible_rol'], folio['sede_asignada']]
                        )
                    else:
                        usuarios_posibles_sig_q = VistaIntUserGroups.objects.filter(
                            direccion_id=folio['status_siguiente']['visible_departamento'], 
                            group_ids__contains=[folio['status_siguiente']['visible_rol']]
                        )
                    usuarios_posibles_sig = VistaIntUserGroupsSerializer(usuarios_posibles_sig_q, many=True)
                    folio['status_siguiente']['usuarios'] = usuarios_posibles_sig.data
        except Exception as e:
            return Response({'error': f'Error al cargar usuarios asignados del estado siguiente: {str(e)}'}, status=500)

        try:
            status_alt_query = TiposStatus.objects.filter(pk=status.data['status_alternativo']).first()
            status_alt = TiposStatusSerializer(status_alt_query)
            folio['status_alternativo'] = status_alt.data

            if folio['status_alternativo']['es_status_abierto'] == False:
                usuarios_alternativo_query = FolioRolUsuarioAsignado.objects.filter(
                    folio_id=folio['id'], 
                    rol_id=folio['status_alternativo']['visible_rol'], 
                    direccion_id=folio['status_alternativo']['visible_departamento']
                )
                usuarios_alternativo = FolioRolUsuarioAsignadoSerializer(usuarios_alternativo_query, many=True)
                if len(usuarios_alternativo.data) > 0:
                    folio['status_alternativo']['fue_asignado'] = True
                else:
                    folio['status_alternativo']['fue_asignado'] = False
        except Exception as e:
            return Response({'error': f'Error al cargar el estado alternativo o usuarios asignados: {str(e)}'}, status=500)

        return Response(folio)

class GetUsuarioGrupoRol(APIView):
    def get(self, request):
        a = request.GET.get('d')
        dep2 = request.GET.get('d2')
        request.GET.get('rol')
        #ViewAllUsers.objects.filter(group_ids__contains=)



# banca starts
class CuentaBancariaViewSet(viewsets.ModelViewSet):
    queryset = CuentaBancaria.objects.all()
    serializer_class = CuentaBancariaSerializer

    @action(detail=True, methods=['post'], url_path='process-payment')
    def process_payment(self, request, pk=None):
        cuenta = self.get_object()
        payment_amount = request.data.get('payment_amount')
        description = request.data.get('description')
        cuenta.process_payment(payment_amount, description)
        return Response({'status': 'payment processed'}, status=status.HTTP_200_OK)

class PagoViewSet(viewsets.ModelViewSet):
    queryset = Pago.objects.all()
    serializer_class = PagoSerializer

class HistorialPagoViewSet(viewsets.ModelViewSet):
    queryset = HistorialPago.objects.all()
    serializer_class = HistorialPagoSerializer

class TipoDetallePagoViewSet(viewsets.ModelViewSet):
    queryset = TipoDetallePago.objects.all().order_by('id_tipo_detalle_pago')
    serializer_class = TipoDetallePagoSerializer

class DetallePagoViewSet(viewsets.ModelViewSet):
    queryset = DetallePago.objects.all()
    serializer_class = DetallePagoSerializer

class HistorialDeudaViewSet(viewsets.ModelViewSet):
    queryset = HistorialDeuda.objects.all()
    serializer_class = HistorialDeudaSerializer

# banca ends

class CesionDetailViewSet(viewsets.ModelViewSet):
    queryset = CesionDetail.objects.all()
    serializer_class = CesionDetailSerializer
    def get_queryset(self):
        folio_id = self.request.query_params.get('folio')  # Get the 'folio' param from the request
        if folio_id:
            return CesionDetail.objects.filter(folio__id=folio_id)  # Filter by folio_id
        return CesionDetail.objects.all()  # Return all if no filter is provided

class ProrrogaDetailViewSet(viewsets.ModelViewSet):
    queryset = ProrrogaDetail.objects.all()
    serializer_class = ProrrogaDetailSerializer
    def get_queryset(self):
        folio_id = self.request.query_params.get('folio')  # Get the 'folio' param from the request
        if folio_id:
            return ProrrogaDetail.objects.filter(folio__id=folio_id)  # Filter by folio_id
        return ProrrogaDetail.objects.all()  # Return all if no filter is provided

class SucesionDetailViewSet(viewsets.ModelViewSet):
    queryset = SucesionDetail.objects.all()
    serializer_class = SucesionDetailSerializer
    def get_queryset(self):
        folio_id = self.request.query_params.get('folio')  # Get the 'folio' param from the request
        if folio_id:
            return SucesionDetail.objects.filter(folio__id=folio_id)  # Filter by folio_id
        return SucesionDetail.objects.all()  # Return all if no filter is provided

class HerederoViewSet(viewsets.ModelViewSet):
    queryset = Heredero.objects.all()
    serializer_class = HerederoSerializer
    def get_queryset(self):
        folio_id = self.request.query_params.get('folio')  # Get the 'folio' param from the request
        if folio_id:
            return Heredero.objects.filter(folio__id=folio_id)  # Filter by folio_id
        return Heredero.objects.all()  # Return all if no filter is provided   

class FolioTipoTramiteViewSet(viewsets.ModelViewSet):
    queryset = FolioTipoTramite.objects.all()
    serializer_class = FolioTipoTramiteSerializer
    def get_queryset(self):
        folio_id = self.request.query_params.get('folio')  # Get the 'folio' param from the request
        if folio_id:
            return FolioTipoTramite.objects.filter(folio__id=folio_id)  # Filter by folio_id
        return FolioTipoTramite.objects.all()  # Return all if no filter is provided

class DireccionInmuebleViewSet(viewsets.ModelViewSet):
    queryset = DireccionInmueble.objects.all()
    serializer_class = DireccionInmuebleSerializer
    def get_queryset(self):
        folio_id = self.request.query_params.get('folio')  # Get the 'folio' param from the request
        if folio_id:
            return DireccionInmueble.objects.filter(folio__id=folio_id)  # Filter by folio_id
        return DireccionInmueble.objects.all()  # Return all if no filter is provided


class FolioWithTipoViewSet(viewsets.ModelViewSet):
    queryset = FolioWithTipo.objects.all()
    serializer_class = FolioWithTipoSerializer

    def get_queryset(self):
        tipo_tramite = self.request.query_params.get('tipo_tramite')
        if tipo_tramite:
            return FolioWithTipo.objects.filter(tipo_tramite=tipo_tramite)
        return super().get_queryset()

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        if not queryset.exists() and request.query_params.get('tipo_tramite'):
            return Response(
                {"Aviso": "Solicitud no encontrada."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


from django.db import connection
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
import json

class GetSolicitudesAsignadasExtended(APIView):
    def get(self, request):
        id_usuario = request.GET.get('u')
        tipo_tramite = request.GET.get('tipo_tramite')
        status_solicitud = request.GET.get('statusSolicitud')
        search_query = request.GET.get('search_query', '').lower()
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 25))  # Tamaño de página por defecto

        def remove_accents(text):
            return text.translate(str.maketrans("áéíóúÁÉÍÓÚñÑüÜ", "aeiouAEIOUnNuU"))

        search_query = remove_accents(search_query)

        # Obtener información del usuario
        usuario_query = VistaUserGroups.objects.filter(id=id_usuario).first()
        usuario = VistaUserGroupsSerializer(usuario_query).data

        # Consulta para contar el total (sin paginación)
        count_query = """
            SELECT COUNT(DISTINCT vfe.id)
            FROM "novo"."vista_folio_extended" vfe
            LEFT JOIN "novo"."tipos_status" ts ON vfe.status = ts.id
            LEFT JOIN "novo"."solicitantes" rs ON vfe.id = rs.folio_id
            LEFT JOIN "novo"."solicitant_address" ads ON rs.id = ads.solicitant
            LEFT JOIN "novo"."users_departamentos" d ON rs.department_of_birth_id = d.id
            LEFT JOIN "novo"."vista_user_groups" ug ON vfe.user_id = ug.id
            LEFT JOIN "novo"."cuentas_bancarias" cb ON cb.id_folio = vfe.id
        """
        
        # Consulta principal con paginación
        sql_query = """
            SELECT DISTINCT ON (vfe.id) vfe.*, 
                ts.descripcion as status_descripcion,
                rs.first_name || ' ' || rs.last_name as solicitante_nombre,
                rs.birth_country as solicitante_birth_country,
                rs.email as solicitante_email,
                rs.nit as solicitante_nit,
                rs.passport as solicitante_passport,
                ads.avenue as address_avenue,
                ads.colonia as address_colonia,
                ads.finca as address_finca,
                d.departamento_name as departamento_name,
                CAST(vfe.historial_status AS JSON) as historial_status
            FROM "novo"."vista_folio_extended" vfe
            LEFT JOIN "novo"."tipos_status" ts ON vfe.status = ts.id
            LEFT JOIN "novo"."solicitantes" rs ON vfe.id = rs.folio_id
            LEFT JOIN "novo"."solicitant_address" ads ON rs.id = ads.solicitant
            LEFT JOIN "novo"."users_departamentos" d ON rs.department_of_birth_id = d.id
            LEFT JOIN "novo"."vista_user_groups" ug ON vfe.user_id = ug.id
            LEFT JOIN "novo"."cuentas_bancarias" cb ON cb.id_folio = vfe.id
        """
        
        query_params = []
        where_clauses = []

        # Condiciones de usuario
        if 10 in usuario['group_ids'] or usuario.get('direccion_id') is None:
            where_clauses.append("vfe.user_id = %s")
            query_params.append(usuario['id'])
        elif not (6 in usuario['group_ids'] and usuario.get('direccion_id') == 2) and \
             not (1 in usuario['group_ids'] or 2 in usuario['group_ids'] or \
             3 in usuario['group_ids'] or usuario.get('direccion_id') == 5):
            where_clauses.append("vfe.usuarios_asignados @> ARRAY[%s]::bigint[]")
            query_params.append(usuario['id'])

        # Filtro por tipo de trámite
        if tipo_tramite:
            where_clauses.append("vfe.tipo_tramite = %s")
            query_params.append(tipo_tramite)

        # filtro por status
        if status_solicitud == '41':
            where_clauses.append("vfe.status = %s")
            query_params.append(str(status_solicitud))

        # Condiciones de búsqueda
        if search_query:
            like_pattern = f"%{search_query}%"
            search_conditions = [
                        "TRANSLATE(LOWER(vfe.correlative), 'áéíóúüñ', 'aeioun') ILIKE %s", 
                        "TRANSLATE(LOWER(vfe.status), 'áéíóúüñ', 'aeioun') ILIKE %s", 
                        "TRANSLATE(LOWER(vfe.status_anterior), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(vfe.tipo_tramite), 'áéíóúüñ', 'aeioun') ILIKE %s", 
                        "TRANSLATE(LOWER(ts.descripcion), 'áéíóúüñ', 'aeioun') ILIKE %s", 
                        "TRANSLATE(LOWER(rs.first_name), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(rs.last_name), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(rs.birth_country), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(rs.email), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(rs.nit), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(rs.passport), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(ads.avenue), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(ads.colonia), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(ads.finca), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(d.departamento_name), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(ug.email), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(vfe.id::text), 'áéíóúüñ', 'aeioun') ILIKE %s",
                        "TRANSLATE(LOWER(cb.correlativo::text), 'áéíóúüñ', 'aeioun') ILIKE %s"
                # ... (todas las demás condiciones de búsqueda)
            ]
            where_clauses.append(f"({' OR '.join(search_conditions)})")
            query_params.extend([like_pattern] * len(search_conditions))

        # Add WHERE clause if needed
        if where_clauses:
            where_clause = " WHERE " + " AND ".join(where_clauses)
            sql_query += where_clause
            count_query += where_clause

        #sql_query += " ORDER BY vfe.id DESC"
        #sql_query += " ORDER BY vfe.id, vfe.created_at DESC"
        #sql_query = sql_query.replace("SELECT DISTINCT ON (vfe.id)", "SELECT")
        sql_query += " ORDER BY vfe.id, vfe.created_at DESC"

        # Add pagination to main query
        offset = (page - 1) * page_size
        sql_query += f" LIMIT %s OFFSET %s"
        query_params.extend([page_size, offset])

        # Execute count query
        with connection.cursor() as cursor:
            cursor.execute(count_query, query_params[:-2])  # Exclude LIMIT and OFFSET params
            total_items = cursor.fetchone()[0]

        # Execute main query
        with connection.cursor() as cursor:
            cursor.execute(sql_query, query_params)
            columns = [col[0] for col in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]

        unique_results = {}
        # Enrich data as before
        for solicitud in results:
            unique_results[solicitud['id']] = solicitud
            if isinstance(solicitud['historial_status'], str):
                try:
                    solicitud['historial_status'] = json.loads(solicitud['historial_status'])
                except json.JSONDecodeError:
                    solicitud['historial_status'] = []

            status_query = TiposStatus.objects.filter(pk=solicitud['status']).first()
            solicitud['status_detalle'] = TiposStatusSerializer(status_query).data

            solicitante_query = RefactoredSolicitant.objects.filter(folio_id=solicitud['id']).first()
            solicitud['solicitante'] = RefactoredSolicitantSerializer(solicitante_query).data

            rate_amounts_query = RateAmount.objects.filter(folio_id=solicitud['id'])
            solicitud['rates'] = RateAmountSerializer(rate_amounts_query, many=True).data

            if solicitud['rates']:
                rate_amount = solicitud['rates'][0]
                residencia_query = AddressSolicitant.objects.filter(id=rate_amount['address']).first()
                residencia = AddressSolicitantSerializer(residencia_query).data
                solicitud['residencia'] = residencia
                rate_amount['residencia'] = residencia

                departamento_query = Departamentos.objects.filter(id=residencia['department_residence']).first()
                departamento = DepartamentosSerializer(departamento_query).data
                solicitud['departamento'] = departamento['departamento_name']
                rate_amount['residencia']['departamento'] = departamento['departamento_name']

        results = list(unique_results.values())

        # Aplica el filtro
        if status_solicitud != '41':
            results = [s for s in results if es_editable_backend(s, usuario)]


        return Response({
            'solicitudes': results,
            'groups': usuario['group_ids'],
            'direccion_id': usuario.get('direccion_id'),
            'pagination': {
                'total_items': total_items,
                'page': page,
                'page_size': page_size,
                'total_pages': (total_items + page_size - 1) // page_size
            }
        }, status=status.HTTP_200_OK)


def es_editable_backend(solicitud, usuario):
    status = solicitud.get("status_detalle", {})
    if not status:
        return False

    es_abierto = status.get("es_status_abierto", False)
    visible_rol = status.get("visible_rol")

    visible_departamento = status.get("visible_departamento")
    # OBTENER usuarios_asignados con valor por defecto
    # usuarios_asignados = solicitud.get('usuarios_asignados', []) or []  # ← CORRECCIÓN


    if es_abierto:
        return (
            visible_rol in (usuario.get('group_ids', []) or []) and
            (visible_departamento == usuario.get('direccion_id') or visible_rol == 10)
        )
    else:
        return (
            usuario.get('id') in (solicitud.get('usuarios_asignados', []) or []) and
            visible_rol in (usuario.get('group_ids', []) or []) and
            (visible_departamento == usuario.get('direccion_id') or visible_rol == 10)
        )


class GetSolicitudesAsignadasExtendedProceso(APIView):
    def get(self, request):
        id_usuario = request.GET.get('u')
        tipo_tramite = request.GET.get('tipo_tramite')
        status_solicitud = request.GET.get('statusSolicitud')
        search_query = request.GET.get('search_query', '').lower()
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 25))

        def remove_accents(text):
            return text.translate(str.maketrans("áéíóúÁÉÍÓÚñÑüÜ", "aeiouAEIOUnNuU"))

        search_query = remove_accents(search_query)

        usuario_query = VistaUserGroups.objects.filter(id=id_usuario).first()
        usuario = VistaUserGroupsSerializer(usuario_query).data

        # Armamos la query base SIN paginar
        sql_query = """
            SELECT DISTINCT ON (vfe.id) vfe.*, 
                ts.descripcion as status_descripcion,
                rs.first_name || ' ' || rs.last_name as solicitante_nombre,
                rs.birth_country as solicitante_birth_country,
                rs.email as solicitante_email,
                rs.nit as solicitante_nit,
                rs.passport as solicitante_passport,
                ads.avenue as address_avenue,
                ads.colonia as address_colonia,
                ads.finca as address_finca,
                d.departamento_name as departamento_name,
                ug.email as user_email,
                CAST(vfe.historial_status AS JSON) as historial_status
            FROM novo.vista_folio_extended vfe
            LEFT JOIN novo.tipos_status ts ON vfe.status = ts.id
            LEFT JOIN novo.solicitantes rs ON vfe.id = rs.folio_id
            LEFT JOIN novo.solicitant_address ads ON rs.id = ads.solicitant
            LEFT JOIN novo.users_departamentos d ON rs.department_of_birth_id = d.id
            LEFT JOIN novo.vista_user_groups ug ON vfe.user_id = ug.id
            LEFT JOIN novo.cuentas_bancarias cb ON cb.id_folio = vfe.id
        """

        query_params = []
        where_clauses = []

        if 10 in usuario['group_ids'] or usuario.get('direccion_id') is None:
            where_clauses.append("vfe.user_id = %s")
            query_params.append(usuario['id'])
        elif not (6 in usuario['group_ids'] and usuario.get('direccion_id') == 2) and \
                not (1 in usuario['group_ids'] or 2 in usuario['group_ids'] or 3 in usuario['group_ids'] or usuario.get('direccion_id') == 5):
            where_clauses.append("vfe.usuarios_asignados @> ARRAY[%s]::bigint[]")
            query_params.append(usuario['id'])

        if tipo_tramite:
            where_clauses.append("vfe.tipo_tramite = %s")
            query_params.append(tipo_tramite)

        if status_solicitud == '41':
            where_clauses.append("vfe.status = %s")
            query_params.append(str(status_solicitud))

        if search_query:
            like_pattern = f"%{search_query}%"
            search_conditions = [
                "TRANSLATE(LOWER(vfe.correlative), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(rs.first_name), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(rs.last_name), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(rs.email), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(vfe.id::text), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(cb.correlativo), 'áéíóúüñ', 'aeioun') ILIKE %s"
                # ... puedes agregar más campos si lo deseas
            ]
            where_clauses.append(f"({' OR '.join(search_conditions)})")
            query_params.extend([like_pattern] * len(search_conditions))

        if where_clauses:
            sql_query += " WHERE " + " AND ".join(where_clauses)

        # sql_query += " ORDER BY vfe.id DESC"
        # sql_query += " ORDER BY vfe.id, vfe.created_at DESC"
        # sql_query = sql_query.replace("SELECT DISTINCT ON (vfe.id)", "SELECT")
        sql_query += " ORDER BY vfe.id, vfe.created_at DESC"

        with connection.cursor() as cursor:
            cursor.execute(sql_query, query_params)
            columns = [col[0] for col in cursor.description]
            all_results = [dict(zip(columns, row)) for row in cursor.fetchall()]

        unique_results = {}
        for solicitud in all_results:
            unique_results[solicitud['id']] = solicitud
            if isinstance(solicitud['historial_status'], str):
                try:
                    solicitud['historial_status'] = json.loads(solicitud['historial_status'])
                except json.JSONDecodeError:
                    solicitud['historial_status'] = []

            status_query = TiposStatus.objects.filter(pk=solicitud['status']).first()
            solicitud['status_detalle'] = TiposStatusSerializer(status_query).data

            solicitante_query = RefactoredSolicitant.objects.filter(folio_id=solicitud['id']).first()
            solicitud['solicitante'] = RefactoredSolicitantSerializer(solicitante_query).data

            rate_amounts_query = RateAmount.objects.filter(folio_id=solicitud['id'])
            solicitud['rates'] = RateAmountSerializer(rate_amounts_query, many=True).data

            if solicitud['rates']:
                rate_amount = solicitud['rates'][0]
                residencia_query = AddressSolicitant.objects.filter(id=rate_amount['address']).first()
                residencia = AddressSolicitantSerializer(residencia_query).data
                solicitud['residencia'] = residencia
                rate_amount['residencia'] = residencia

                departamento_query = Departamentos.objects.filter(id=residencia['department_residence']).first()
                departamento = DepartamentosSerializer(departamento_query).data
                solicitud['departamento'] = departamento['departamento_name']
                rate_amount['residencia']['departamento'] = departamento['departamento_name']

        all_results = list(unique_results.values())

        # FILTRO: SOLO NO EDITABLES
        def es_editable_backend(solicitud, usuario):
            status = solicitud.get("status_detalle", {})
            if not status:
                return False
	    
            es_abierto = status.get("es_status_abierto", False)
            visible_rol = status.get("visible_rol")
            visible_departamento = status.get("visible_departamento")

            # CORRECCIÓN COMPLETA
            # usuarios_asignados = solicitud.get('usuarios_asignados', []) or []
            # group_ids = usuario.get('group_ids', []) or []
            # direccion_id = usuario.get('direccion_id')
            # user_id = usuario.get('id')

            if es_abierto:
                return (
                    visible_rol in (usuario.get('group_ids', []) or []) and
                    (visible_departamento == usuario.get('direccion_id') or visible_rol == 10)
                )
            else:
                return (
                    usuario.get('id') in (solicitud.get('usuarios_asignados', []) or []) and
                    visible_rol in (usuario.get('group_ids', []) or []) and
                    (visible_departamento == usuario.get('direccion_id') or visible_rol == 10)
                )

        no_editables = [s for s in all_results if not es_editable_backend(s, usuario)]

        # 🔄 PAGINACIÓN MANUAL
        total_items = len(no_editables)
        start = (page - 1) * page_size
        end = start + page_size
        paginated_results = no_editables[start:end]

        return Response({
            'solicitudes': paginated_results,
            'groups': usuario['group_ids'],
            'direccion_id': usuario.get('direccion_id'),
            'pagination': {
                'total_items': total_items,
                'page': page,
                'page_size': page_size,
                'total_pages': (total_items + page_size - 1) // page_size
            }
        }, status=status.HTTP_200_OK)


class GetSolicitudesReporteria(APIView):
    def get(self, request):
        #id_usuario = request.GET.get('u')
        tipo_tramite = request.GET.get('tipo_tramite')
        fecha_inicio_str = request.GET.get('fecha_inicio')
        fecha_fin_str = request.GET.get('fecha_fin')
        fecha_inicio = convertir_fecha(fecha_inicio_str)
        fecha_fin = convertir_fecha(fecha_fin_str)

        # Validaciones de formato y lógica de fechas
        if (fecha_inicio_str and not fecha_inicio) or (fecha_fin_str and not fecha_fin):
            return Response({"error": "Formato de fecha inválido. Usa dd/mm/yyyy."}, status=400)

        if fecha_inicio and fecha_fin and fecha_inicio > fecha_fin:
            return Response({"error": "La fecha de inicio no puede ser mayor que la fecha de fin."}, status=400)

        status_solicitud = request.GET.get('statusSolicitud')
        search_query = request.GET.get('search_query', '').lower()
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 25))  # Tamaño de página por defecto

        def remove_accents(text):
            return text.translate(str.maketrans("áéíóúÁÉÍÓÚñÑüÜ", "aeiouAEIOUnNuU"))

        search_query = remove_accents(search_query)

        # Obtener información del usuario
        # VistaUserGroups.objects.filter(id=id_usuario).first()
        #usuario = VistaUserGroupsSerializer(usuario_query).data

        # Consulta para contar el total (sin paginación)
        count_query = """
            SELECT COUNT(DISTINCT vfe.id)
            FROM "novo"."vista_folio_extended" vfe
            LEFT JOIN "novo"."tipos_status" ts ON vfe.status = ts.id
            LEFT JOIN "novo"."solicitantes" rs ON vfe.id = rs.folio_id
            LEFT JOIN "novo"."solicitant_address" ads ON rs.id = ads.solicitant
            LEFT JOIN "novo"."users_departamentos" d ON rs.department_of_birth_id = d.id
            LEFT JOIN "novo"."vista_user_groups" ug ON vfe.user_id = ug.id
        """

        # Consulta principal con paginación
        sql_query = """
            SELECT DISTINCT ON (vfe.id) vfe.*, 
                ts.descripcion as status_descripcion,
                rs.first_name || ' ' || rs.last_name as solicitante_nombre,
                rs.birth_country as solicitante_birth_country,
                rs.email as solicitante_email,
                rs.nit as solicitante_nit,
                rs.passport as solicitante_passport,
                ads.avenue as address_avenue,
                ads.colonia as address_colonia,
                ads.finca as address_finca,
                d.departamento_name as departamento_name,
                ug.email as user_email, up.primer_nombre as user_first_name,
                up.primer_apellido as user_last_name,
                CAST(vfe.historial_status AS JSON) as historial_status
            FROM "novo"."vista_folio_extended" vfe
            LEFT JOIN "novo"."tipos_status" ts ON vfe.status = ts.id
            LEFT JOIN "novo"."solicitantes" rs ON vfe.id = rs.folio_id
            LEFT JOIN "novo"."solicitant_address" ads ON rs.id = ads.solicitant
            LEFT JOIN "novo"."users_departamentos" d ON rs.department_of_birth_id = d.id
            LEFT JOIN "novo"."vista_user_groups" ug ON vfe.user_id = ug.id
            LEFT JOIN novo.users_userprofile up ON vfe.user_id = up.user_id
        """

        query_params = []
        where_clauses = []

        # Condiciones de usuario
        # if 10 in usuario['group_ids'] or usuario.get('direccion_id') is None:
        #     where_clauses.append("vfe.user_id = %s")
        #     query_params.append(usuario['id'])
        # elif not (6 in usuario['group_ids'] and usuario.get('direccion_id') == 2) and \
        #         not (1 in usuario['group_ids'] or 2 in usuario['group_ids'] or \
        #              3 in usuario['group_ids'] or usuario.get('direccion_id') == 5):
        #     where_clauses.append("vfe.usuarios_asignados @> ARRAY[%s]::bigint[]")
        #     query_params.append(usuario['id'])

        # Filtro por tipo de trámite
        if tipo_tramite:
            if tipo_tramite != 'todos':
                where_clauses.append("vfe.tipo_tramite = %s")
                query_params.append(tipo_tramite)

        if fecha_inicio and fecha_fin:
            where_clauses.append("vfe.created_at::date BETWEEN %s AND %s")
            query_params.append(fecha_inicio)
            query_params.append(fecha_fin)
        elif fecha_inicio:
            where_clauses.append("vfe.created_at::date >= %s")
            query_params.append(fecha_inicio)
        elif fecha_fin:
            where_clauses.append("vfe.created_at::date <= %s")
            query_params.append(fecha_fin)

        # Condiciones de búsqueda
        if search_query:
            like_pattern = f"%{search_query}%"
            search_conditions = [
                "TRANSLATE(LOWER(vfe.correlative), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(vfe.status), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(vfe.status_anterior), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(vfe.tipo_tramite), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(ts.descripcion), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(rs.first_name), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(rs.last_name), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(rs.birth_country), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(rs.email), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(rs.nit), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(rs.passport), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(ads.avenue), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(ads.colonia), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(ads.finca), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(d.departamento_name), 'áéíóúüñ', 'aeioun') ILIKE %s",
                "TRANSLATE(LOWER(ug.email), 'áéíóúüñ', 'aeioun') ILIKE %s"
                # ... (todas las demás condiciones de búsqueda)
            ]
            where_clauses.append(f"({' OR '.join(search_conditions)})")
            query_params.extend([like_pattern] * len(search_conditions))

        # Add WHERE clause if needed
        if where_clauses:
            where_clause = " WHERE " + " AND ".join(where_clauses)
            sql_query += where_clause
            count_query += where_clause

        # sql_query += " ORDER BY vfe.id DESC"
        # sql_query += " ORDER BY vfe.id, vfe.created_at DESC"
        sql_query = sql_query.replace("SELECT DISTINCT ON (vfe.id)", "SELECT")
        sql_query += " ORDER BY vfe.created_at DESC"

        # Add pagination to main query
        offset = (page - 1) * page_size
        sql_query += f" LIMIT %s OFFSET %s"
        query_params.extend([page_size, offset])

        # Execute count query
        with connection.cursor() as cursor:
            cursor.execute(count_query, query_params[:-2])  # Exclude LIMIT and OFFSET params
            total_items = cursor.fetchone()[0]

        # Execute main query
        with connection.cursor() as cursor:
            cursor.execute(sql_query, query_params)
            columns = [col[0] for col in cursor.description]
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]

        # Enrich data as before
        for solicitud in results:
            if isinstance(solicitud['historial_status'], str):
                try:
                    solicitud['historial_status'] = json.loads(solicitud['historial_status'])
                except json.JSONDecodeError:
                    solicitud['historial_status'] = []

            solicitud['usuario_asignado'] = {
                 'id': solicitud['user_id'],
                'email': solicitud.get('user_email'),
                'first_name': solicitud.get('user_first_name', ''),
                'last_name': solicitud.get('user_last_name', '')
            }

            solicitud.pop('user_email', None)
            solicitud.pop('user_first_name', None)
            solicitud.pop('user_last_name', None)

            status_query = TiposStatus.objects.filter(pk=solicitud['status']).first()
            solicitud['status_detalle'] = TiposStatusSerializer(status_query).data

            solicitante_query = RefactoredSolicitant.objects.filter(folio_id=solicitud['id']).first()
            solicitud['solicitante'] = RefactoredSolicitantSerializer(solicitante_query).data

            rate_amounts_query = RateAmount.objects.filter(folio_id=solicitud['id'])
            solicitud['rates'] = RateAmountSerializer(rate_amounts_query, many=True).data

            if solicitud['rates']:
                rate_amount = solicitud['rates'][0]
                residencia_query = AddressSolicitant.objects.filter(id=rate_amount['address']).first()
                residencia = AddressSolicitantSerializer(residencia_query).data
                solicitud['residencia'] = residencia
                rate_amount['residencia'] = residencia

                departamento_query = Departamentos.objects.filter(id=residencia['department_residence']).first()
                departamento = DepartamentosSerializer(departamento_query).data
                solicitud['departamento'] = departamento['departamento_name']
                rate_amount['residencia']['departamento'] = departamento['departamento_name']

        return Response({
            'solicitudes': results,
            'pagination': {
                'total_items': total_items,
                'page': page,
                'page_size': page_size,
                'total_pages': (total_items + page_size - 1) // page_size
            }
        }, status=status.HTTP_200_OK)

def convertir_fecha(fecha_str):
    try:
        return datetime.strptime(fecha_str, '%d/%m/%Y').date()
    except (ValueError, TypeError):
        return None
