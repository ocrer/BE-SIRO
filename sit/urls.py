
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (ArchivosSeguimiento, ArchivosViewSet, AsignacionDeDireccion, AsignacionDireccionViewSet, AsignacionesConvenio, CoberturaServicioViewSet, ConveniosViewSet, DireccionesConvenio, DireccionesViewSet, DocumentoListView, DocumentoSolicitudUploadView, DocumentoViewSet, EstadoActualConvenioView, EstadoSolicitud, EstadosActual, EstadosViewSet, SeguimientosAsignacion, ServicioListView, ServicioViewSet, SolicitudJoinEstadoView, SolicitudViewSet, TiposDocumentoViewSet, TiposEstadoViewSet, SeguimientosViewSet, AsignacionesViewSet, UsuarioViewSet, abrir_archivo_asignacion, abrir_archivo_convenio, abrir_archivo_seguimiento, get_next_id_asignacion, get_next_id_asignacion_direccion, get_next_id_convenio, get_next_id_seguimiento, post_archivo, put_archivo)

router = DefaultRouter()
router.register(r'convenios', ConveniosViewSet)
router.register(r'archivos', ArchivosViewSet)
router.register(r'estados', EstadosViewSet)
router.register(r'tipos_estado', TiposEstadoViewSet)
router.register(r'asignaciones', AsignacionesViewSet)
router.register(r'seguimientos', SeguimientosViewSet)
router.register(r'direcciones', DireccionesViewSet)
router.register(r'asignacion_direccion', AsignacionDireccionViewSet)
router.register(r'usuarios', UsuarioViewSet)
router.register(r'solicitudes', SolicitudViewSet)
router.register(r'servicios', ServicioViewSet)
router.register(r'coberturaservicios', CoberturaServicioViewSet)
router.register(r'tiposdocumentos', TiposDocumentoViewSet)
router.register(r'documentos', DocumentoViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('next_id_convenio/', get_next_id_convenio, name='next_id_convenio'),
    path('next_id_seguimiento/', get_next_id_seguimiento, name='next_id_seguimiento'),
    path('next_id_asignacion/', get_next_id_asignacion, name='next_id_asignacion'),
    path('next_id_asignacion_direccion/', get_next_id_asignacion_direccion, name='next_id_asignacion_direccion'),

    path('post_archivo/', post_archivo, name='post_archivo'),
    path('put_archivo/<int:id_archivo>/', put_archivo, name='put_archivo'),

    path('estado_actual_convenio/', EstadoActualConvenioView.as_view(), name='estado_actual_convenio'),
    path('estados_actual/', EstadosActual.as_view(), name='estados_actual'),
    path('direcciones_convenio/', DireccionesConvenio.as_view(), name='direcciones_convenio'),
    path('asignaciones_convenio/', AsignacionesConvenio.as_view(), name='asignaciones_convenio'),
    path('seguimientos_asignacion/', SeguimientosAsignacion.as_view(), name='seguimientos_asignacion'),
    path('archivos_seguimiento/', ArchivosSeguimiento.as_view(), name='archivos_seguimiento'),
    path('asignacion_de_direccion/', AsignacionDeDireccion.as_view(), name='asignacion_de_direccion'),

    path('abrir_convenio/<int:id_convenio>/', abrir_archivo_convenio, name='abrir_convenio'),
    path('abrir_asignacion/<int:id_asignacion>/', abrir_archivo_asignacion, name='abrir_archivo_asignacion'),
    path('abrir_archivo_seguimiento/<int:id_archivo>/', abrir_archivo_seguimiento, name='abrir_archivo_seguimiento'),
    
    path('documents/upload/', DocumentoSolicitudUploadView.as_view(), name='document-upload'),
    path('documento/<int:id_solicitud>/', DocumentoListView.as_view(), name='documentos-list'),
    path('servicio/<int:id_solicitud>/', ServicioListView.as_view(), name='servicios-list'),
    path('solicitudjoin_estado/<int:tipo_estado>/', SolicitudJoinEstadoView.as_view(), name='solicitudjoin_estado'),
    path('estado_solicitud/<int:id_solicitud>/', EstadoSolicitud.as_view(), name='estado_solicitud'),
] 
