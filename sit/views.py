import statistics
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse, JsonResponse

from rest_framework.decorators import api_view, parser_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response

# Create your views here.
from rest_framework import generics, viewsets
from rest_framework.views import APIView
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import Archivos, AsignacionDireccion, Convenios, Direcciones, Estados, TiposEstado, Seguimientos, Asignaciones
from .serializers import ArchivosLightSerializer, ArchivosSerializer, AsignacionDireccionSerializer, ConveniosSerializer, DireccionesSerializer, EstadosSerializer, SolicitudJoinSerializer, TiposEstadoSerializer, SeguimientosSerializer, AsignacionesSerializer

from rest_framework.permissions import AllowAny
from rest_framework.decorators import permission_classes
from rest_framework import status

class ArchivosViewSet(viewsets.ModelViewSet):
    queryset = Archivos.objects.all()
    serializer_class = ArchivosSerializer

    def get_queryset(self):
        return Archivos.objects.filter(eliminado=False)

class ConveniosViewSet(viewsets.ModelViewSet):
    queryset = Convenios.objects.filter(eliminado=False).order_by('-id_convenio')
    serializer_class = ConveniosSerializer

    def list(self, request, *args, **kwargs):
        # Get the page parameter from the request
        page = request.GET.get('page', 1)

        # Create a Paginator object with your queryset and the number of items per page
        paginator = Paginator(self.queryset, 10)

        try:
            # Get the requested page
            current_page = paginator.page(page)
        except EmptyPage:
            # If the requested page is out of range, return an empty list
            return JsonResponse({'count': 0, 'results': []})

        # Serialize the data for the current page
        serializer = self.get_serializer(current_page, many=True)

        # Return the paginated response
        return JsonResponse({'count': paginator.count, 'results': serializer.data})
    
class EstadosViewSet(viewsets.ModelViewSet):
    queryset = Estados.objects.all()
    serializer_class = EstadosSerializer

class TiposEstadoViewSet(viewsets.ModelViewSet):
    queryset = TiposEstado.objects.all()
    serializer_class = TiposEstadoSerializer

class SeguimientosViewSet(viewsets.ModelViewSet):
    queryset = Seguimientos.objects.all()
    serializer_class = SeguimientosSerializer

class AsignacionesViewSet(viewsets.ModelViewSet):
    queryset = Asignaciones.objects.all()
    serializer_class = AsignacionesSerializer

class AsignacionDireccionViewSet(viewsets.ModelViewSet):
    queryset = AsignacionDireccion.objects.all()
    serializer_class = AsignacionDireccionSerializer

class DireccionesViewSet(viewsets.ModelViewSet):
    queryset = Direcciones.objects.all()
    serializer_class = DireccionesSerializer

#views que devuelven datos generales de la base de datos

@api_view(['GET'])
def get_next_id_convenio(request):
    last_convenio = Convenios.objects.all().order_by('-id_convenio').first()

    if last_convenio:
        next_id = last_convenio.id_convenio + 1
    else:
        next_id = 1

    return Response({"next_id": next_id})

@api_view(['GET'])
def get_next_id_seguimiento(request):
    last_seguimiento = Seguimientos.objects.all().order_by('-id_seguimiento').first()

    if last_seguimiento:
        next_id = last_seguimiento.id_seguimiento + 1
    else:
        next_id = 1

    return Response({"next_id": next_id})

@api_view(['GET'])
def get_next_id_asignacion(request):
    last_asignacion = Asignaciones.objects.all().order_by('-id_asignacion').first()

    if last_asignacion:
        next_id = last_asignacion.id_asignacion + 1
    else:
        next_id = 1

    return Response({"next_id": next_id})

@api_view(['GET'])
def get_next_id_asignacion_direccion(request):
    last_asignacion = AsignacionDireccion.objects.all().order_by('-id').first()

    if last_asignacion:
        next_id = last_asignacion.id + 1
    else:
        next_id = 1

    return Response({"next_id": next_id})

#views que manejan blob

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def post_archivo(request):
    if request.method == 'POST':
        archivo = request.FILES.get('archivo')
        if archivo:
            archivo_content = archivo.read()
        else:
            archivo_content = None
        
        nombre = request.POST.get('nombre')
        content_type = request.POST.get('content_type')
        tipo = int(request.POST.get('tipo'))
        id_foranea = int(request.POST.get('id_foranea'))

        registro = Archivos(
            id_foranea = id_foranea,
            archivo = archivo_content,
            nombre = nombre,
            content_type = content_type,
            tipo = tipo
        )

        registro.save()
        return JsonResponse({'message': 'Archivo guardado con éxito'})
    else:
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
@api_view(['PUT'])
@parser_classes([MultiPartParser, FormParser])
def put_archivo(request, id_archivo):

    try:
        registro = Archivos.objects.get(pk=id_archivo)
    except Archivos.DoesNotExist:
        return JsonResponse({'error': 'Archivo no encontrado'}, status=404)
    
    if request.method == 'PUT':
        file = request.FILES.get('archivo')
        if file:
            registro.archivo = file.read()
        
        if 'nombre' in request.POST:
            registro.nombre = request.POST['nombre']
        if 'tipo' in request.POST:
            registro.tipo = int(request.POST['tipo'])
        if 'id_foranea' in request.POST:
            registro.id_foranea = int(request.POST['id_foranea'])
        if 'eliminado' in request.POST:
            registro.eliminado = request.POST['eliminado'] == 'true'

        registro.save()
        return JsonResponse({'message': 'Archivo guardado con éxito'})
    else:
        return JsonResponse({'error': 'Método no permitido'}, status=405)

#views que manejan filtros para una tabla
    
class EstadoActualConvenioView(APIView):

    def get(self, request):
        id_convenio = request.GET.get('id_convenio')
        estados = Estados.objects.filter(id_convenio=id_convenio, actual=True)
        serializer = EstadosSerializer(estados, many = True)
        return Response(serializer.data)
    
class EstadosActual(APIView):

    def get(self, request):
        page = request.query_params.get('page')
        
        estados = Estados.objects.filter(actual=True).order_by('-fecha')
        
        # Paginate the queryset
        paginator = Paginator(estados, 10)
        
        try:
            # Get the requested page
            current_page = paginator.page(page)
        except EmptyPage:
            # If the requested page is out of range, return an empty list
            return JsonResponse({'count': 0, 'results': []})
        
         # Serialize the data for the current page
        serializer = EstadosSerializer(current_page, many=True)
        
        # Return the paginated response
        return JsonResponse({'count': paginator.count, 'results': serializer.data})
    
class AsignacionDeDireccion(APIView):

    def get(self, request):
        page = request.query_params.get('page')
        id_direccion = request.GET.get('id_direccion', None)
        asigdirs = AsignacionDireccion.objects.filter(id_direccion = id_direccion).order_by('-fecha_actualizacion')

        paginator = Paginator(asigdirs, 10)
        
        try:
            # Get the requested page
            current_page = paginator.page(page)
        except EmptyPage:
            # If the requested page is out of range, return an empty list
            return JsonResponse({'count': 0, 'results': []})

        serializer = AsignacionDireccionSerializer(current_page, many = True)
        return JsonResponse({'count': paginator.count, 'results': serializer.data})
    

class AsignacionesConvenio(APIView):

    def get(self, request):
        id_convenio = request.GET.get('id_convenio', None)

        asignaciones = Asignaciones.objects.filter(id_convenio = id_convenio)
        serializer = AsignacionesSerializer(asignaciones, many = True)
        return Response(serializer.data)

class DireccionesConvenio(APIView):

    def get(self, request):
        id_convenio = request.GET.get('id_convenio', None)

        direcciones = AsignacionDireccion.objects.filter(id_convenio = id_convenio)
        serializer = AsignacionDireccionSerializer(direcciones, many = True)
        #queryset = Estados.objects.filter(actual=True).order_by('-fecha')
        return Response(serializer.data)
    
class SeguimientosAsignacion(APIView):

    def get(self, request):
        id_asignacion = request.GET.get('id_asignacion', None)

        seguimientos = Seguimientos.objects.filter(id_asignacion = id_asignacion)
        serializer = SeguimientosSerializer(seguimientos, many = True)
        return Response(serializer.data)
    
class ArchivosSeguimiento(APIView):

    def get(self, request):
        id_foranea = request.GET.get('id_foranea', None)

        archivos = Archivos.objects.filter(tipo = 2, id_foranea = id_foranea, eliminado = False)
        serializer = ArchivosLightSerializer(archivos, many = True)
        return Response(serializer.data)

#vistas que cargan archivos
    
def abrir_archivo_convenio(request, id_convenio):#devuelve el archivo cargado al sistema de un convenio

    documento = Archivos.objects.get(tipo = 0, id_foranea = id_convenio)
    archivo_binario = documento.archivo
    content_type = documento.content_type

    return HttpResponse(archivo_binario, content_type=content_type)

def abrir_archivo_asignacion(request, id_asignacion):#devuelve el archivo cargado al sistema de una asignacion

    documento = Archivos.objects.get(tipo = 1, id_foranea = id_asignacion)
    archivo_binario = documento.archivo
    content_type = documento.content_type

    return HttpResponse(archivo_binario, content_type=content_type)

def abrir_archivo_seguimiento(request, id_archivo):#devuelve el archivo cargado al sistema de una asignacion

    documento = Archivos.objects.get(tipo = 2, id_archivo = id_archivo)
    archivo_binario = documento.archivo
    content_type = documento.content_type

    return HttpResponse(archivo_binario, content_type=content_type)

from rest_framework import viewsets
from .models import Usuario, Solicitud, Servicio, CoberturaServicio, TiposDocumento, Documento
from .serializers import UsuarioSerializer, SolicitudSerializer, ServicioSerializer, CoberturaServicioSerializer, TiposDocumentoSerializer, DocumentoSerializer

class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer

class SolicitudViewSet(viewsets.ModelViewSet):
    permission_classes = [AllowAny]
    queryset = Solicitud.objects.all()
    serializer_class = SolicitudSerializer

class ServicioViewSet(viewsets.ModelViewSet):
    queryset = Servicio.objects.all()
    serializer_class = ServicioSerializer

class CoberturaServicioViewSet(viewsets.ModelViewSet):
    queryset = CoberturaServicio.objects.all()
    serializer_class = CoberturaServicioSerializer

class TiposDocumentoViewSet(viewsets.ModelViewSet):
    queryset = TiposDocumento.objects.all()
    serializer_class = TiposDocumentoSerializer

class DocumentoViewSet(viewsets.ModelViewSet):
    queryset = Documento.objects.all()
    serializer_class = DocumentoSerializer
    
class DocumentoSolicitudUploadView(APIView):

    def post(self, request, *args, **kwargs):
        id_solicitud = request.data.get('id_solicitud')
        solicitud = get_object_or_404(Solicitud, id_solicitud=id_solicitud)

        id_tipo = request.data.get('id_tipo')
        tipo_documento = get_object_or_404(TiposDocumento, id_tipo=id_tipo)

        documentos_subidos = []

        for file in request.FILES.values():
            # La ruta y el nombre del archivo serán automáticamente manejados por el modelo
            nuevo_documento = Documento.objects.create(
                id_solicitud=solicitud,
                id_tipo=tipo_documento,
                ruta=file,  # Aquí Django manejará la ruta y el nombre del archivo
                content_type=file.content_type
            )
            documentos_subidos.append(nuevo_documento.id_documento)

        return Response({"message": "Documentos subidos correctamente.", "documentos": documentos_subidos}, status=status.HTTP_201_CREATED)
      
class DocumentoListView(APIView):
    def get(self, request, id_solicitud):
        documentos = Documento.objects.filter(id_solicitud=id_solicitud)
        serializer = DocumentoSerializer(documentos, many=True)
        return Response(serializer.data)

class ServicioListView(APIView):
    def get(self, request, id_solicitud):
        servicios = Servicio.objects.filter(id_solicitud=id_solicitud)
        serializer = ServicioSerializer(servicios, many=True)
        return Response(serializer.data)
    
class SolicitudJoinEstadoView(APIView):#view que devuelve una solicitud, su estado actual y sus seguimientos
    def get(self, request, tipo_estado):
        solicitudes = []
        estados = Estados.objects.filter(tipo = tipo_estado, actual = True)
        estado_serializer = EstadosSerializer(estados, many = True)
        estados = estado_serializer.data
        for estado in estados:
            solicitud = Solicitud.objects.filter(id_solicitud = estado['id_solicitud'])
            solicitudes_serializer = SolicitudJoinSerializer(solicitud, many = True)
            solicitudes_serializer.data[0]['estado'] = estado

            seguimiento = Seguimientos.objects.filter(id_solicitud = estado['id_solicitud']).order_by('-id_seguimiento')
            seguimientos_serializer = SeguimientosSerializer(seguimiento, many = True)
            solicitudes_serializer.data[0]['seguimientos'] = seguimientos_serializer.data

            servicios = Servicio.objects.filter(id_solicitud = estado['id_solicitud']).order_by('id_servicio')
            servicio_serializer = ServicioSerializer(servicios, many = True)
            solicitudes_serializer.data[0]['servicios'] = servicio_serializer.data

            documentos = Documento.objects.filter(id_solicitud = estado['id_solicitud']).order_by('id_tipo')
            documentos_serializer = DocumentoSerializer(documentos, many = True)
            solicitudes_serializer.data[0]['documentos'] = documentos_serializer.data

            solicitudes.append(solicitudes_serializer.data[0])

        return Response(solicitudes)

class EstadoSolicitud(APIView):
    def get(self, request, id_solicitud):
        estados = Estados.objects.filter(id_solicitud = id_solicitud).order_by('fecha')
        serializer = EstadosSerializer(estados, many = True)
        return Response(serializer.data)