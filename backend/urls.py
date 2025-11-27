"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.contrib.auth import views as auth_views
from django.views.generic import TemplateView
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import permissions
from rest_framework.authtoken.views import obtain_auth_token
from django.views.decorators.csrf import csrf_exempt
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView,TokenVerifyView
from .views import get_all_departments, get_all_municipalities

from .views import CustomTokenObtainPairView

from . import email_view
from django.conf import settings
from django.conf.urls.static import static

from drf_yasg.views import get_schema_view
from drf_yasg import openapi


schema_view = get_schema_view(
   openapi.Info(
      title="OCRET API",
      default_version='v1',
      description="Documentación de la API de OCRET",
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/user/', include('users.urls')),
    path('ocret/', include('ocret.urls')),
    path('api/token/', csrf_exempt(CustomTokenObtainPairView.as_view()), name='token_obtain_pair'),
    #path('api/token/', csrf_exempt(TokenObtainPairView.as_view()), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),   
    #path('', include('planificacion.urls')),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    # Swagger / Redoc
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),

    path('send-email/', email_view.send_notification_email, name='send-email'),
    path('send-email-just/<int:direccion_id>/', email_view.email_justificacion, name='send-email'),
    path('emails-dir/<int:direccion_id>/', email_view.get_emails_by_direccion, name='actualizar-estado'),
    path('email_to_group_and_direccion/', email_view.email_to_group_and_direccion, name='email_to_group_and_direccion'),
    path('get-emails/', email_view.get_emails_view, name='get-emails'),
    path('send_custom_email/', email_view.send_custom_email, name='send_custom_email'),
    path('sit/', include('sit.urls')),
    path('departments/', get_all_departments, name='departments'),
    path('municipalities/', get_all_municipalities, name='municipalities'),

    #path('', TemplateView.as_view(template_name='index.html')),
    #re_path(r'^(?!admin/).*$', ensure_csrf_cookie(TemplateView.as_view(template_name="index.html"))),

    #re_path(r'^.*$', ensure_csrf_cookie(TemplateView.as_view(template_name="index.html"))),

]
urlpatterns += [
    re_path(r'^.*$', ensure_csrf_cookie(TemplateView.as_view(template_name="index.html"))),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


