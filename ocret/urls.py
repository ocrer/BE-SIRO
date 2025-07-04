
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import *
from django.conf import settings
from django.conf.urls.static import static


router = DefaultRouter()
router.register(r'main_folios', Main_folioViewSet)
router.register(r'rate_amounts', RateAmountViewSet)
router.register(r'rates', RateViewSet)
router.register(r'personal_references', PersonalReferenceViewSet)
router.register(r'address_solicitants', AddressSolicitantViewSet)
router.register(r'direccion_inmueble', DireccionInmuebleViewSet)
router.register(r'solicitants', RefactoredSolicitantViewSet)
router.register(r'file_storages', FileStorageViewSet)

router.register(r'ethnic_groups', EthnicGroupViewSet)
router.register(r'departamentos', DepartamentosViewSet)
# router.register(r'municipios', MunicipiosViewSet)
router.register(r'document_types', DocumentTypeViewSet)
router.register(r'tipos_status', TiposStatusViewSet)
router.register(r'user_departamentos', UserDepartamentosViewSet)
router.register(r'auth_group', AuthGroupViewSet)
router.register(r'seguimientos', SeguimientosViewSet)
router.register(r'observaciones', ObservacionesViewSet)
router.register(r'folio-rol-usuario-asignado', FolioRolUsuarioAsignadoViewSet)
router.register(r'vista-folio-tipo-status', VistaFolioTipoStatusViewSet)
router.register(r'vista-int-user-groups', VistaIntUserGroupsViewSet, basename='vistaintusergroups')
router.register(r'view-all-users', ViewAllUsersViewSet, basename='view-all-users')

# banca starts

router.register(r'cuentas', CuentaBancariaViewSet)
router.register(r'pagos', PagoViewSet)
router.register(r'tipos_detalles_pagos', TipoDetallePagoViewSet)
router.register(r'historial_deudas', HistorialDeudaViewSet)

router.register(r'historial_pagos', HistorialPagoViewSet)
router.register(r'detalles_pagos', DetallePagoViewSet)

# banca ends

router.register(r'cesion_details', CesionDetailViewSet)
router.register(r'prorroga_details', ProrrogaDetailViewSet)
router.register(r'sucesion_details', SucesionDetailViewSet)
router.register(r'herederos', HerederoViewSet)
router.register(r'folio_tipo_tramite', FolioTipoTramiteViewSet)
router.register(r'folio_tipo_tramite_lista', FolioWithTipoViewSet)


# router.register(r'convenios', ConveniosViewSet)
# router.register(r'archivos', ArchivosViewSet)
# router.register(r'estados', EstadosViewSet)
# router.register(r'tipos_estado', TiposEstadoViewSet)
# router.register(r'asignaciones', AsignacionesViewSet)
# router.register(r'seguimientos', SeguimientosViewSet)
# router.register(r'direcciones', DireccionesViewSet)
# router.register(r'asignacion_direccion', AsignacionDireccionViewSet)
# router.register(r'usuarios', UsuarioViewSet)
# router.register(r'solicitudes', SolicitudViewSet)
# router.register(r'servicios', ServicioViewSet)
# router.register(r'coberturaservicios', CoberturaServicioViewSet)
# router.register(r'tiposdocumentos', TiposDocumentoViewSet)
# router.register(r'documentos', DocumentoViewSet)


urlpatterns = [
    path('', include(router.urls)),
    path('file_storages/upload/', FileStorageViewSet.as_view({'post': 'upload'}), name='file-upload'),
    path('serve-file/<path:file_path>/', serve_file, name='serve-file'),
    path('generar-consolidado-pdf/<int:user_id>/<str:folio_id>/', generar_consolidado_pdf, name='generar-consolidado-pdf'),

    path('filtro-folios/', FiltroFolio.as_view(), name='filtro-folio'),
    path('folio-detalle/', FolioDetalle.as_view(), name='folio-detalle'),
    path('solicitudes-asignadas/', GetSolicitudesAsignadas.as_view(), name='solicitudes-asignadas'),
    path('solicitudes-asignadas-extendido/', GetSolicitudesAsignadasExtended.as_view(), name='solicitudes-asignadas-extendido'), 
    path('solicitudes-asignadas-extendido-proceso/', GetSolicitudesAsignadasExtendedProceso.as_view(), name='solicitudes-asignadas-extendido-proceso'),
    path('solicitudes-asignadas-reporteria/', GetSolicitudesReporteria.as_view(), name='solicitudes-reporteria'),
    path('eliminar-documento/<int:pk>/', EliminarDocumentoView.as_view(), name='eliminar-documento'),

    # path('next_id_convenio/', get_next_id_convenio, name='next_id_convenio'),
    # path('next_id_seguimiento/', get_next_id_seguimiento, name='next_id_seguimiento'),
    # path('next_id_asignacion/', get_next_id_asignacion, name='next_id_asignacion'),
    # path('next_id_asignacion_direccion/', get_next_id_asignacion_direccion, name='next_id_asignacion_direccion'),

    # path('post_archivo/', post_archivo, name='post_archivo'),
    # path('put_archivo/<int:id_archivo>/', put_archivo, name='put_archivo'),

    # path('estado_actual_convenio/', EstadoActualConvenioView.as_view(), name='estado_actual_convenio'),
    # path('estados_actual/', EstadosActual.as_view(), name='estados_actual'),
    # path('direcciones_convenio/', DireccionesConvenio.as_view(), name='direcciones_convenio'),
    # path('asignaciones_convenio/', AsignacionesConvenio.as_view(), name='asignaciones_convenio'),
    # path('seguimientos_asignacion/', SeguimientosAsignacion.as_view(), name='seguimientos_asignacion'),
    # path('archivos_seguimiento/', ArchivosSeguimiento.as_view(), name='archivos_seguimiento'),
    # path('asignacion_de_direccion/', AsignacionDeDireccion.as_view(), name='asignacion_de_direccion'),

    # path('abrir_convenio/<int:id_convenio>/', abrir_archivo_convenio, name='abrir_convenio'),
    # path('abrir_asignacion/<int:id_asignacion>/', abrir_archivo_asignacion, name='abrir_archivo_asignacion'),
    # path('abrir_archivo_seguimiento/<int:id_archivo>/', abrir_archivo_seguimiento, name='abrir_archivo_seguimiento'),
    
    # path('documents/upload/', DocumentoSolicitudUploadView.as_view(), name='document-upload'),
    # path('documento/<int:id_solicitud>/', DocumentoListView.as_view(), name='documentos-list'),
    # path('servicio/<int:id_solicitud>/', ServicioListView.as_view(), name='servicios-list'),
    # path('solicitudjoin_estado/<int:tipo_estado>/', SolicitudJoinEstadoView.as_view(), name='solicitudjoin_estado'),
    # path('estado_solicitud/<int:id_solicitud>/', EstadoSolicitud.as_view(), name='estado_solicitud'),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
