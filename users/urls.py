from django.urls import include,path
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from rest_framework import routers

from .account_creation_custom_view import AccountCreationEmailAPIView


from .utils import verify_code_view

from .views import *
from django.views.decorators.csrf import csrf_exempt

router = routers.DefaultRouter()
router.register(r'departamentos-gt', DepartamentoViewSet, basename='departamentos-gt')
router.register(r'municipios-gt', MunicipioViewSet, basename='municipios-gt')
router.register(r'zonas-gt', ZonaViewSet, basename='zonas-gt')

router.register(r'custom-user', CustomUserView, basename='custom-user')

router.register(r'internal-user', InternalUserViewSet, basename='internal-user')
router.register(r'external-user-type1', ExternalUserType1ViewSet, basename='external-user-type1')
router.register(r'external-user-type1/update', ExternalUserType1ViewSet, basename='external-user-type1-update')
router.register(r'external-user-type2', ExternalUserType2ViewSet, basename='external-user-type2')
router.register(r'external-user-type2/update', ExternalUserType2ViewSet, basename='external-user-type2-update')
router.register(r'profile-data', UserProfileViewSet, basename='user-profile')
router.register(r'account-type', AccountTypeViewSet, basename='account-type')
router.register(r'direcciones-user', DireccionViewSet)
router.register(r'renglones', RenglonViewSet)
router.register(r'departamento-user', DepartamentoUserViewSet)
router.register(r'auth-groups', GroupViewSet, basename='auth-groups')
router.register(r'user-groups', UserGroupView, basename='user-groups')

router.register(r'usuarios-internos', InternalUsersViewSet, basename='usuarios-internos')
router.register(r'usuarios-internos-eliminados', InternalUsersDeactivatedViewSet, basename='usuarios-internos-eliminados')
router.register(r'usuarios-internos-pendientes', InternalUsersPendingViewSet, basename='usuarios-internos-pendientes')
router.register(r'usuarios-internos-activos', InternalUsersActiveViewSet, basename='usuarios-internos-activos')
router.register(r'usuarios-internos-a-p', InternalUsersActiveAndPendingViewSet, basename='usuarios-internos-a-p')

router.register(r'usuarios-externos-temp', ViewUsuariosExternosTempViewSet, basename='usuarios-externos-temp')

router.register(r'usuarios-externos-eliminados', ExternalUsersDeactivatedViewSet, basename='usuarios-externos-eliminados')
router.register(r'usuarios-externos-pendientes', ExternalUsersPendingViewSet, basename='usuarios-externos-pendientes')
router.register(r'usuarios-externos-activos', ExternalUsersActiveViewSet, basename='usuarios-externos-activos')
router.register(r'usuarios-externos-a-p', ExternalUsersViewSet, basename='usuarios-externos-a-p')

router.register(r'usuarios-externos-type2-eliminados', ExternalUserType2DeactivatedViewSet, basename='usuarios-externos-type2-eliminados')
router.register(r'usuarios-externos-type2-pendientes', ExternalUserType2PendingViewSet, basename='usuarios-externos-type2-pendientes')
router.register(r'usuarios-externos-type2-activos', ExternalUserType2ActiveViewSet, basename='usuarios-externos-type2-activos')
router.register(r'usuarios-externos-type2-a-p', ExternalUsersType2ViewSet, basename='usuarios-externos-type2-a-p')

urlpatterns = [

   path('profile/', user_profile, name='user-profile'),
   path('login/', login_view, name='login'),
   path('reset-password/', reset_password, name='reset-password'),
   path('verify-code/', csrf_exempt(verify_code_view), name='verify-code'),
   path('user-id/<int:pk>/', UserDetailView.as_view(), name='user-detail'),
   path('users-dir/<int:direccion_id>/', UserListView.as_view(), name='user-list-by-direccion'),
   path('create-user/', create_user, name='create-user'),
   path('update-custom/<int:pk>/', CustomUserUpdateView.as_view(), name='customuser-update'),
   path('patch-custom/<int:pk>/', CustomUserUpdateView.as_view(), name='customuser-patch'),
   path('documents/upload/', DocumentUploadView.as_view(), name='document-upload'),
   path('documents/edit/', DocumentUpdateOrCreateView.as_view(), name='document-update-or-create'),
   path('documents/update_or_create/', DocumentUpdateOrCreateFileView.as_view(), name='document-update-or-create'),
   path('document/delete/<int:user_id>/<str:document_type>/', DocumentDeleteView.as_view(), name='document-delete'),   path('user/<int:user_id>/documents/', UserDocumentsView.as_view(), name='user-documents'),
   path('send-account-creation-email/', AccountCreationEmailAPIView.as_view(), name='send-account-creation-email'),
   path('verify-token/', AccountCreationEmailAPIView.verify_account_creation_token, name='verify-token'),
   path('users/', CustomUserList.as_view(), name='customuser-list'),
   path('users/<int:pk>/', CustomUserDetail.as_view(), name='customuser-detail'),
   path('register/', CustomUserCreateView.as_view(), name='customuser-register'),
   path('account-type/<int:customUser_id>/update-by-custom-user/', AccountTypeViewSet.as_view({'put': 'update_by_custom_user'}), name='update-account-type-by-custom-user'),
   path('profile-data/<int:user_id>/update-by-user/', UserProfileViewSet.as_view({'put': 'update_by_user'}), name='update-userprofile-by-user-id'),
   path('profile-data/<int:user_id>/get-user/', UserProfileViewSet.as_view({'get': 'get_user_by_id'}), name='get-userprofile-by-user-id'),
   path('profile-data/<int:user_id>/patch-by-user/', UserProfileViewSet.as_view({'patch': 'patch_by_user'}), name='patch-userprofile-by-user-id'),

   path('internal-user/<int:customuser_ptr_id>/update-by-user/', InternalUserViewSet.as_view({'put': 'update_by_user'}), name='update-internaluser-by-user-id'),
   path('internal-user/<int:customuser_ptr_id>/get-user/', InternalUserViewSet.as_view({'get': 'get_user_by_id'}), name='get-internaluser-by-user-id'),
   path('internal-user/<int:customuser_ptr_id>/patch-by-user/', InternalUserViewSet.as_view({'patch': 'patch_by_user'}), name='patch-internaluser-by-user-id'),
   path('external-user-type1/<int:customuser_ptr_id>/update-by-user/', ExternalUserType1ViewSet.as_view({'put': 'update_by_user'}), name='update-externaluser-type1-by-user-id'),
   path('external-user-type2/<int:customuser_ptr_id>/update-by-user/', ExternalUserType2ViewSet.as_view({'put': 'update_by_user'}), name='update-externaluser-type2-by-user-id'),
   path('account-type/<int:customUser_id>/get-user/', AccountTypeViewSet.as_view({'get': 'get_user_by_id'}), name='get-accounttype-by-user-id'),
   path('external-user-type1/<int:customuser_id>/get-user/', ExternalUserType1ViewSet.as_view({'get': 'get_user_by_id'}), name='get-externaluser-type1-by-user-id'),
   path('external-user-type2/<int:customuser_id>/get-user/', ExternalUserType2ViewSet.as_view({'get': 'get_user_by_id'}), name='get-externaluser-type2-by-user-id'),
   path('external-user-type1/<int:customuser_id>/patch-by-user/', ExternalUserType1ViewSet.as_view({'patch': 'patch_by_user'}), name='patch-externaluser-type1-by-user-id'),
   path('external-user-type2/<int:customuser_id>/patch-by-user/', ExternalUserType2ViewSet.as_view({'patch': 'patch_by_user'}), name='patch-externaluser-type2-by-user-id'),

   path('generate-presigned-url/<path:document_path>/', generate_presigned_url, name='generate-presigned-url'),
   path('password-reset/', request_password_reset, name='password-reset'),
   path('password-reset-confirm/<uuid:token>/', password_reset_confirm, name='password-reset-confirm'),
   path('user-details-by-token/<uuid:token>/', get_user_details_by_token, name='user-details-by-token'),
   path('', include(router.urls)),
]
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)