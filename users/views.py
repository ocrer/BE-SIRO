from venv import logger
from django.conf import settings
from django.shortcuts import get_object_or_404, render
from django.contrib.auth import authenticate
from rest_framework.decorators import api_view, permission_classes,action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status,pagination
from rest_framework import generics
from django.contrib.auth.hashers import check_password
from rest_framework_jwt.settings import api_settings
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.hashers import make_password
from django.db import models

from .models import *
from .serializers import *
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from django.db import transaction
from django.db.models import Q
from django.core.files.storage import FileSystemStorage
from django.contrib.auth.models import Group
from rest_framework import viewsets
from .serializers import GroupSerializer
import boto3
from django.http import HttpResponse, JsonResponse
from django.core.exceptions import ObjectDoesNotExist

from .serializers import (
    CustomUserSerializer,
    UserProfileSerializer,  
    InternalUserSerializer, 
    ExternalUserType1Serializer, 
)
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import CustomUser, Document
from rest_framework.views import APIView

from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.http import JsonResponse
import json
from django.views.decorators.http import require_http_methods

from django.core.mail import send_mail
from django.utils.html import strip_tags

@csrf_exempt
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    print("Entrando a user_profile")
    user = request.user
    print(f"Usuario: {user}")
    serializer = CustomUserSerializer(user)
    print(f"Datos serializados: {serializer.data}")
    return Response(serializer.data)

class UserDetailView(APIView):
    """
    Retrieve a user instance.
    """
    def get(self, request, pk, format=None):
        try:
            user = CustomUser.objects.get(pk=pk)
            serializer = CustomUserSerializer(user)
            return Response(serializer.data)
        except CustomUser.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        
class UserListView(generics.ListAPIView):
    serializer_class = CustomUserSerializer

    def get_queryset(self):
        direccion_id = self.kwargs['direccion_id']
        return CustomUser.objects.filter(direccion_id=direccion_id)
    
    
@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def create_user(request):
    logger.info('Request data: %s', request.data)
    serializer = CustomUserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()

        # Send notification email
        subject = 'Solicitud de Registro'
        # Render email template
        html_message = render_to_string('emails/welcome_email.html', {'user': user})
        plain_message = strip_tags(html_message)
        from_email = 'noresponder@ocret.gob.gt'
        to_email = user.email

        send_mail(subject, plain_message, from_email, [to_email], html_message=html_message)

        return Response(serializer.data, status=status.HTTP_201_CREATED)
    logger.error('Serializer errors: %s', serializer.errors)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DocumentUploadView(APIView):
    def post(self, request, *args, **kwargs):
        user_id = request.data.get('user_id')
        document_type =  request.data.get('document_type')
        user = get_object_or_404(CustomUser, id=user_id)

        for doc_type, file in request.FILES.items():
            Document.objects.create(user=user, document_type=document_type, file=file)

        return Response({"message": "Documentos subidos correctamente."}, status=status.HTTP_201_CREATED)

class CustomUserList(generics.ListAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer

class CustomUserDetail(generics.RetrieveAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer


class UserGroupView(viewsets.ModelViewSet):
    serializer_class = UserGroupSerializer

    def get_queryset(self):
        """
        Return a queryset of UserGroup filtered by the user_id from the URL.
        """
        user_id = self.kwargs.get('pk')
        return UserGroup.objects.filter(user_id=user_id)

    def retrieve(self, request, pk=None):
        """
        Retrieve all user groups for a specific user.
        """
        queryset = self.get_queryset()
        if not queryset.exists():
            return Response({'error': 'No UserGroups found for this user.'}, status=404)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    

class CustomUserCreateView(generics.CreateAPIView):
    serializer_class = CustomUserSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            self.perform_create(serializer)
            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer

    @action(detail=False, methods=['get'], url_path='get-user/(?P<user_id>\\d+)')
    def get_user_by_id(self, request, user_id=None):
        """
        Retrieve a user profile by user_id.
        """
        user_profile = self.get_queryset().filter(user_id=user_id).first()
        if user_profile:
            serializer = self.get_serializer(user_profile)
            return Response(serializer.data)
        else:
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['put'], url_path='update-by-user/(?P<user_id>\\d+)')
    def update_by_user(self, request, user_id=None):
        # Attempt to retrieve the UserProfile instance using `user_id`
        user_profile_instance = self.get_queryset().filter(user_id=user_id).first()
        if user_profile_instance:
            # Perform update operation
            serializer = self.get_serializer(user_profile_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            # UserProfile not found for the given `user_id`
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['patch'], url_path='patch-by-user/(?P<user_id>\\d+)')
    def patch_by_user(self, request, user_id=None):
        user_profile_instance = self.get_queryset().filter(user_id=user_id).first()
        if user_profile_instance:
            serializer = self.get_serializer(user_profile_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)


class InternalUserViewSet(viewsets.ModelViewSet):
    queryset = InternalUser.objects.all()
    serializer_class = InternalUserSerializer

    @action(detail=False, methods=['get'], url_path='get-user/(?P<customuser_ptr_id>\\d+)')
    def get_user_by_id(self, request, customuser_ptr_id=None):
        """
        Retrieve a user profile by customuser_ptr_id.
        """
        user_profile = self.get_queryset().filter(customuser_ptr_id=customuser_ptr_id).first()
        if user_profile:
            serializer = self.get_serializer(user_profile)
            return Response(serializer.data)
        else:
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)
        

    @action(detail=False, methods=['put'], url_path='internal-user/(?P<customuser_ptr_id>\\d+)')
    def update_by_user(self, request, customuser_ptr_id=None):
        # Attempt to retrieve the UserProfile instance using `customuser_ptr_id`
        user_profile_instance = self.get_queryset().filter(customuser_ptr_id=customuser_ptr_id).first()
        if user_profile_instance:
            # Perform update operation
            serializer = self.get_serializer(user_profile_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            # UserProfile not found for the given `customuser_ptr_id`
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        if serializer.is_valid():
            direccion_id = request.data.get('direccion')
            renglon_id = request.data.get('renglon')
            direccion = DireccionUser.objects.get(pk=direccion_id) if direccion_id else None
            renglon = Renglon.objects.get(pk=renglon_id) if renglon_id else None
            
            user = InternalUser.objects.create_user(
                dpi=serializer.validated_data['dpi'],
                email=serializer.validated_data['email'],
                password=serializer.validated_data['password'],
            )
            
            user.direccion = direccion
            user.renglon = renglon
            user.save()

            group_ids = request.data.get('groups', [])
            for group_id in group_ids:
                group = Group.objects.get(id=group_id)
                user.groups.add(group)
            user.save()

            html_message = render_to_string('emails/welcome_email_internal_user.html', {'user': user})
            plain_message = strip_tags(html_message)

            send_mail(
                subject='Account Created',
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                html_message=html_message,
                fail_silently=False,
            )

            serializer = InternalUserSerializer(user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    @action(detail=False, methods=['patch'], url_path='patch-by-user/(?P<customuser_ptr_id>\\d+)')
    def patch_by_user(self, request, customuser_ptr_id=None):
        user_profile_instance = self.get_queryset().filter(customuser_ptr_id=customuser_ptr_id).first()
        if user_profile_instance:
            serializer = self.get_serializer(user_profile_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)


class ExternalUserType1ViewSet(viewsets.ModelViewSet):
    queryset = ExternalUserType1.objects.all()
    serializer_class = ExternalUserType1Serializer

    def perform_create(self, serializer):
        # Convert empty string passport values to None
        passport_value = self.request.data.get('pasaporte', None)
        if passport_value == '':
            passport_value = None
        serializer.save(pasaporte=passport_value)

    @action(detail=False, methods=['put'], url_path='external-user-type1/(?P<customuser_ptr_id>\\d+)')
    def update_by_user(self, request, customuser_ptr_id=None):
        # Attempt to retrieve the UserProfile instance using `customuser_ptr_id`
        user_profile_instance = self.get_queryset().filter(customuser_ptr_id=customuser_ptr_id).first()
        if user_profile_instance:
            # Perform update operation
            serializer = self.get_serializer(user_profile_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            # UserProfile not found for the given `customuser_ptr_id`
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()  # Deja que el serializador maneje la creación completa incluyendo el seteo de password
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'], url_path='get-user/(?P<customuser_id>\\d+)')
    def get_user_by_id(self, request, customuser_id=None):
        """
        Retrieve a user profile by customuser_id.
        """
        user_profile = self.get_queryset().filter(customuser_id=customuser_id).first()
        if user_profile:
            serializer = self.get_serializer(user_profile)
            return Response(serializer.data)
        else:
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)
        
    @action(detail=False, methods=['patch'], url_path='patch-by-user/(?P<customuser_id>\\d+)')
    def patch_by_user(self, request, customuser_id=None):
        user_profile_instance = self.get_queryset().filter(customuser_id=customuser_id).first()
        if user_profile_instance:
            serializer = self.get_serializer(user_profile_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)
        


class ExternalUserType2ViewSet(viewsets.ModelViewSet):
    queryset = ExternalUserType2.objects.all()
    serializer_class = ExternalUserType2Serializer

    def perform_create(self, serializer):
        # Convert empty string passport values to None
        passport_value = self.request.data.get('pasaporte_representante', None)
        if passport_value == '':
            passport_value = None
        serializer.save(pasaporte=passport_value)

    @action(detail=False, methods=['put'], url_path='external-user-type2/(?P<customuser_ptr_id>\\d+)')
    def update_by_user(self, request, customuser_ptr_id=None):
        # Attempt to retrieve the UserProfile instance using `customuser_ptr_id`
        user_profile_instance = self.get_queryset().filter(customuser_ptr_id=customuser_ptr_id).first()
        if user_profile_instance:
            # Perform update operation
            serializer = self.get_serializer(user_profile_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            # UserProfile not found for the given `customuser_ptr_id`
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            # user = ExternalUserType2.objects.create_user(
            #     dpi=serializer.validated_data['dpi'],
            #     email=serializer.validated_data['email'],
            #     password=serializer.validated_data['password'],
            #     nacionalidad=serializer.validated_data.get('nacionalidad', ''),
            #     fecha_vencimiento_dpi=serializer.validated_data.get('fecha_vencimiento_dpi'),
            #     numero_telefono=serializer.validated_data.get('numero_telefono', ''),
            # )
            # serializer = ExternalUserType2Serializer(user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'], url_path='get-user/(?P<customuser_id>\\d+)')
    def get_user_by_id(self, request, customuser_id=None):
        """
        Retrieve a user profile by customuser_id.
        """
        user_profile = self.get_queryset().filter(customuser_id=customuser_id).first()
        if user_profile:
            serializer = self.get_serializer(user_profile)
            return Response(serializer.data)
        else:
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)
        
    @action(detail=False, methods=['patch'], url_path='patch-by-user/(?P<customuser_id>\\d+)')
    def patch_by_user(self, request, customuser_id=None):
        user_profile_instance = self.get_queryset().filter(customuser_id=customuser_id).first()
        if user_profile_instance:
            serializer = self.get_serializer(user_profile_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'UserProfile not found.'}, status=status.HTTP_404_NOT_FOUND)


class AccountTypeViewSet(viewsets.ModelViewSet):
    queryset = AccountType.objects.all()
    serializer_class = AccountTypeSerializer

    @action(detail=False, methods=['put'], url_path='update-by-custom-user/(?P<customUser_id>\\d+)')
    def update_by_custom_user(self, request, customUser_id=None):
        account_type_instance = self.get_queryset().filter(customUser_id=customUser_id).first()
        if account_type_instance:
            old_status = account_type_instance.status

            serializer = self.get_serializer(account_type_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()

                if old_status != 'A' and serializer.data.get('status') == 'A':
                    user_email = account_type_instance.customUser.email
                    self.send_activation_email(user_email, account_type_instance.customUser)

                return Response(serializer.data)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'AccountType not found.'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'], url_path='get-user/(?P<customUser_id>\\d+)')
    def get_user_by_id(self, request, customUser_id=None):
        account_type_instance = self.get_queryset().filter(customUser_id=customUser_id).first()
        if account_type_instance:
            serializer = self.get_serializer(account_type_instance)
            return Response(serializer.data)
        else:
            return Response({'error': 'AccountType not found.'}, status=status.HTTP_404_NOT_FOUND)

    def send_activation_email(self, to_email, user):
        subject = 'Account Activated'
        html_message = render_to_string('emails/welcome_email_internal_user.html', {'user': user})
        plain_message = strip_tags(html_message)
        from_email = 'noresponder@ocret.gob.gt'

        send_mail(subject, plain_message, from_email, [to_email], html_message=html_message)
        

jwt_payload_handler = api_settings.JWT_PAYLOAD_HANDLER
jwt_encode_handler = api_settings.JWT_ENCODE_HANDLER


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get('username')  # Puede ser email, dpi, passport, o nit
    print(username)
    password = request.data.get('password')
    CustomUser = get_user_model()

    try:
        user = CustomUser.objects.filter(
            models.Q(email__iexact=username) |
            models.Q(dpi__iexact=username) |
            models.Q(passport__iexact=username) |
            models.Q(nit__iexact=username)
        ).first()

        if user and check_password(password, user.password):
            # Crear el token de refresco y de acceso
            refresh = RefreshToken.for_user(user)
            access_token = refresh.access_token

            print(f"Authenticated user: {user}")
            print(f"User ID: {user.id}")
            print(f"User email: {user.email}")
            
            response = {
                'authToken': str(access_token),
                'refreshToken': str(refresh),  # Opcional, si deseas enviar el token de refresco también
                'user': CustomUserSerializer(user).data
            }
            return Response(response, status=status.HTTP_200_OK)
        else:
            return Response({'detail': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    except CustomUser.DoesNotExist:
        return Response({'detail': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password(request):
    email = request.data.get('email')
    new_password = request.data.get('newPassword')

    if not email or not new_password:
        return Response({'detail': 'Email and new password are required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = CustomUser.objects.get(email=email)
        user.password = make_password(new_password)
        user.save()
        return Response({'detail': 'Password reset successful'}, status=status.HTTP_200_OK)
    except CustomUser.DoesNotExist:
        return Response({'detail': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class DireccionViewSet(viewsets.ModelViewSet):
    queryset = DireccionUser.objects.all()
    serializer_class = DireccionUserSerializer

class RenglonViewSet(viewsets.ModelViewSet):
    queryset = Renglon.objects.all()
    serializer_class = RenglonSerializer

class DepartamentoUserViewSet(viewsets.ModelViewSet):
    queryset = DepartamentoUser.objects.all()
    serializer_class = DepartamentoUserSerializer


class ViewUsuariosInternosPagination(pagination.PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

class CustomUserView(viewsets.ModelViewSet):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    lookup_field = 'pk'
    permission_classes = [IsAuthenticated]


class CustomUserUpdateView(generics.UpdateAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    lookup_field = 'pk'
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def patch(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)

class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    
class ViewUsuariosExternosPagination(pagination.PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class ViewUsuariosExternosTempViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExternalUserType1.objects.all()
    serializer_class = ExternalUserType1Serializer
    pagination_class = ViewUsuariosExternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(primer_nombre__icontains=search_text) |
                Q(segundo_nombre__icontains=search_text) |
                Q(otros_nombres__icontains=search_text) |
                Q(primer_apellido__icontains=search_text) |
                Q(segundo_apellido__icontains=search_text) |
                Q(apellido_casada__icontains=search_text) |
                Q(nit__icontains=search_text) |
                Q(nombre_completo__icontains=search_text) |
                Q(estado_descripcion__icontains=search_text) |
                Q(tipo_cuenta__icontains=search_text)|
                Q(direccion1__icontains=search_text)|
                Q(zona1__icontains=search_text)|
                Q(municipio1__icontains=search_text)|
                Q(departamento1__icontains=search_text)|
                Q(direccion_notificationes1__icontains=search_text)|
                Q(colegio1__icontains=search_text)|
                Q(profesion1__icontains=search_text)|
                Q(numero_colegiado1__icontains=search_text)
                
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('primer_apellido') 

def generate_presigned_url(request, document_path):
    s3_client = boto3.client('s3', aws_access_key_id='AKIAVEPQXE6OAJJO5M36', aws_secret_access_key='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', region_name='us-east-1')
    bucket_name = 'filesdvrs'

    try:
        response = s3_client.generate_presigned_url('get_object',
                                                    Params={'Bucket': bucket_name,
                                                            'Key': document_path},
                                                    ExpiresIn=3600)
    except Exception as e:
        return HttpResponse(str(e), status=500)
    return JsonResponse({'url': response})

class UserDocumentsView(APIView):
    def get(self, request, user_id, *args, **kwargs):
        try:
            documents = Document.objects.filter(user_id=user_id)
            serializer = DocumentSerializer(documents, many=True)
            return Response(serializer.data)
        except ObjectDoesNotExist:
            return Response({"message": "No documents found."}, status=404)
class DocumentUpdateOrCreateFileView(APIView):
    def post(self, request, *args, **kwargs):
        user_id = request.data.get('user_id')
        document_type = request.data.get('document_type')
        user = get_object_or_404(CustomUser, id=user_id)

        document, created = Document.objects.update_or_create(
            user=user, 
            document_type=document_type,
            defaults={'file': request.FILES.get('file')}
        )

        if created:
            message = "Documento creado correctamente."
        else:
            message = "Documento actualizado correctamente."

        return Response({"message": message}, status=status.HTTP_200_OK)
    
class DocumentUpdateOrCreateView(APIView):
    def post(self, request, *args, **kwargs):
        user_id = request.data.get('user_id')
        document_type = request.data.get('document_type')
        valido = request.data.get('valido')  # Obteniendo el valor de "valido" desde la solicitud
        aprobada = request.data.get('aprobada', None)  # Obteniendo "aprobada" si está presente, sino None

        user = get_object_or_404(CustomUser, id=user_id)

        # Preparando el diccionario defaults con los campos que quieres actualizar o crear, excluyendo 'file'
        defaults = {
            'valido': valido
        }

        # Si el campo "aprobada" está presente en la solicitud, inclúyelo en defaults
        if aprobada is not None:
            defaults['aprobada'] = aprobada

        # Si se incluye un archivo nuevo, actualiza 'file' también
        new_file = request.FILES.get('file')
        if new_file:
            defaults['file'] = new_file

        document, created = Document.objects.update_or_create(
            user=user, 
            document_type=document_type,
            defaults=defaults
        )

        message = "Documento creado correctamente." if created else "Documento actualizado correctamente."
        return Response({"message": message}, status=status.HTTP_200_OK)


class DocumentDeleteView(APIView):
    def delete(self, request, user_id, document_type):
        user = get_object_or_404(CustomUser, id=user_id)
        document_query = Document.objects.filter(user=user, document_type=document_type)

        # Comprueba si existe el documento
        if document_query.exists():
            # Elimina el documento
            document_query.delete()
            return Response({"message": "Documento eliminado correctamente."}, status=status.HTTP_200_OK)
        else:
            # El documento no existe
            return Response({"error": "Documento no encontrado."}, status=status.HTTP_404_NOT_FOUND)

@csrf_exempt
@require_http_methods(["POST"])
def request_password_reset(request):
    try:
        body = json.loads(request.body)
        email = body.get('email')
        user = CustomUser.objects.filter(email=email).first()

        if not user:
            return JsonResponse({'error': 'No user found with this email address.'}, status=404)
        
        # Crear un token de restablecimiento de contraseña
        token = PasswordResetToken.objects.create(user=user)
        reset_link = f"{settings.FRONTEND_URL}/frontend/nueva-contraseña/{token.token}"

        # Preparar y enviar el correo electrónico
        email_content = render_to_string('emails/password_reset.html', {
            'reset_link': reset_link
        })
        email = EmailMessage(
            'Restablecer contraseña',
            email_content,
            'noresponder@ocret.gob.gt',
            [user.email]
        )
        email.content_subtype = "html"
        email.send()

        return JsonResponse({"message": "We have sent you an email to reset your password."}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def password_reset_confirm(request, token):
    try:
        body = json.loads(request.body)
        new_password = body.get('password')
        reset_token = PasswordResetToken.objects.get(token=token)

        if reset_token.is_expired():
            return JsonResponse({'error': 'Token has expired.'}, status=400)

        user = reset_token.user
        user.set_password(new_password)
        user.save()
        reset_token.delete()  # Opcionalmente eliminar el token después de usarlo

        # Enviar confirmación de cambio de contraseña
        email_content = render_to_string('emails/notif_template.html', {
            'mensaje': 'Su contraseña fue reiniciada exitosamente.'
        })
        email = EmailMessage(
            'Su contraseña fue reiniciada',
            email_content,
            'noresponder@ocret.gob.gt',
            [user.email]
        )
        email.content_subtype = "html"
        email.encoding = 'utf-8'
        email.send()

        return JsonResponse({"message": "Your password has been reset successfully."}, status=200)
    except PasswordResetToken.DoesNotExist:
        return JsonResponse({"error": "Invalid token."}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

class DepartamentoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Departamentos.objects.all()
    serializer_class = DepartamentoSerializer


class MunicipioViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Municipios.objects.all()
    serializer_class = MunicipioSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        departamento_id = self.request.query_params.get('departamento_id')
        if departamento_id:
            queryset = queryset.filter(departamento_id=departamento_id)
        return queryset
    

class ZonaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Zonas.objects.all()
    serializer_class = ZonaSerializer

@require_http_methods(["GET"])
def get_user_details_by_token(request, token):
    try:
        reset_token = PasswordResetToken.objects.filter(token=token, expires_at__gte=timezone.now()).first()
        if not reset_token:
            return JsonResponse({'error': 'Invalid or expired token'}, status=404)
        
        user = reset_token.user
        user_details = {
            'name': user.profile.primer_nombre,  # Assuming 'profile' is a related name for the UserProfile
            'dpi': user.dpi
        }
        
        return JsonResponse(user_details, safe=False)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
    
class InternalUsersViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = InternalUsers.objects.all()
    serializer_class = InternalUsersSerializer
    pagination_class = ViewUsuariosInternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(primer_nombre__icontains=search_text) |
                Q(segundo_nombre__icontains=search_text) |
                Q(otros_nombres__icontains=search_text) |
                Q(primer_apellido__icontains=search_text) |
                Q(segundo_apellido__icontains=search_text) |
                Q(apellido_casada__icontains=search_text) |
                Q(nit__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('primer_apellido')

class InternalUsersActiveViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = InternalUsersActive.objects.all()
    serializer_class = InternalUsersActiveSerializer
    pagination_class = ViewUsuariosInternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(primer_nombre__icontains=search_text) |
                Q(segundo_nombre__icontains=search_text) |
                Q(otros_nombres__icontains=search_text) |
                Q(primer_apellido__icontains=search_text) |
                Q(segundo_apellido__icontains=search_text) |
                Q(apellido_casada__icontains=search_text) |
                Q(nit__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('primer_apellido')

class InternalUsersPendingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = InternalUsersPending.objects.all()
    serializer_class = InternalUsersPendingSerializer
    pagination_class = ViewUsuariosInternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(primer_nombre__icontains=search_text) |
                Q(segundo_nombre__icontains=search_text) |
                Q(otros_nombres__icontains=search_text) |
                Q(primer_apellido__icontains=search_text) |
                Q(segundo_apellido__icontains=search_text) |
                Q(apellido_casada__icontains=search_text) |
                Q(nit__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('primer_apellido')    


class InternalUsersDeactivatedViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = InternalUsersDeactivated.objects.all()
    serializer_class = InternalUsersDeactivatedSerializer
    pagination_class = ViewUsuariosInternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(primer_nombre__icontains=search_text) |
                Q(segundo_nombre__icontains=search_text) |
                Q(otros_nombres__icontains=search_text) |
                Q(primer_apellido__icontains=search_text) |
                Q(segundo_apellido__icontains=search_text) |
                Q(apellido_casada__icontains=search_text) |
                Q(nit__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('primer_apellido')


class InternalUsersActiveAndPendingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = InternalUsersActiveAndPending.objects.all()
    serializer_class = InternalUsersActiveAndPendingSerializer
    pagination_class = ViewUsuariosInternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(primer_nombre__icontains=search_text) |
                Q(segundo_nombre__icontains=search_text) |
                Q(otros_nombres__icontains=search_text) |
                Q(primer_apellido__icontains=search_text) |
                Q(segundo_apellido__icontains=search_text) |
                Q(apellido_casada__icontains=search_text) |
                Q(nit__icontains=search_text) |
                Q(dpi__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('primer_apellido')

class ViewUsuariosExternosEliminadosViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ViewUsuariosExternosEliminados.objects.all()
    serializer_class = ViewUsuariosExternosEliminadosSerializer
    pagination_class = ViewUsuariosExternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(primer_nombre__icontains=search_text) |
                Q(segundo_nombre__icontains=search_text) |
                Q(otros_nombres__icontains=search_text) |
                Q(primer_apellido__icontains=search_text) |
                Q(segundo_apellido__icontains=search_text) |
                Q(apellido_casada__icontains=search_text) |
                Q(nit__icontains=search_text) |
                Q(nombre_completo__icontains=search_text) |
                Q(tipo_cuenta__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('primer_apellido')


class ExternalUsersActiveViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExternalUsersActive.objects.all()
    serializer_class = ExternalUsersActiveSerializer
    pagination_class = ViewUsuariosExternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(primer_nombre__icontains=search_text) |
                Q(segundo_nombre__icontains=search_text) |
                Q(otros_nombres__icontains=search_text) |
                Q(primer_apellido__icontains=search_text) |
                Q(segundo_apellido__icontains=search_text) |
                Q(apellido_casada__icontains=search_text) |
                Q(user_nit__icontains=search_text) |
                Q(tipo_cuenta__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('primer_apellido')
    

class ExternalUsersPendingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExternalUsersPending.objects.all()
    serializer_class = ExternalUsersPendingSerializer
    pagination_class = ViewUsuariosExternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(primer_nombre__icontains=search_text) |
                Q(segundo_nombre__icontains=search_text) |
                Q(otros_nombres__icontains=search_text) |
                Q(primer_apellido__icontains=search_text) |
                Q(segundo_apellido__icontains=search_text) |
                Q(apellido_casada__icontains=search_text) |
                Q(user_nit__icontains=search_text) |
                Q(tipo_cuenta__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('primer_apellido')
    

class ExternalUsersDeactivatedViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExternalUsersDeactivated.objects.all()
    serializer_class = ExternalUsersDeactivatedSerializer
    pagination_class = ViewUsuariosExternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(primer_nombre__icontains=search_text) |
                Q(segundo_nombre__icontains=search_text) |
                Q(otros_nombres__icontains=search_text) |
                Q(primer_apellido__icontains=search_text) |
                Q(segundo_apellido__icontains=search_text) |
                Q(apellido_casada__icontains=search_text) |
                Q(user_nit__icontains=search_text) |
                Q(tipo_cuenta__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('primer_apellido')

class ExternalUsersViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExternalUsersView.objects.all()
    serializer_class = ExternalUsersViewSerializer
    pagination_class = ViewUsuariosExternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(primer_nombre__icontains=search_text) |
                Q(segundo_nombre__icontains=search_text) |
                Q(otros_nombres__icontains=search_text) |
                Q(primer_apellido__icontains=search_text) |
                Q(segundo_apellido__icontains=search_text) |
                Q(apellido_casada__icontains=search_text) |
                Q(user_nit__icontains=search_text) |
                Q(tipo_cuenta__icontains=search_text) |
                Q(dpi__icontains=search_text) |
                Q(user_nit__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('primer_apellido')


class ExternalUserType2ActiveViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExternalUserType2Active.objects.all()
    serializer_class = ExternalUserType2ActiveSerializer
    pagination_class = ViewUsuariosExternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(nombre_sociedad__icontains=search_text) |
                Q(nombre_comercial__icontains=search_text) |
                Q(nit_sociedad__icontains=search_text) |
                Q(tipo_cuenta__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('nombre_sociedad')
    

class ExternalUserType2PendingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExternalUserType2Pending.objects.all()
    serializer_class = ExternalUserType2PendingSerializer
    pagination_class = ViewUsuariosExternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(nombre_sociedad__icontains=search_text) |
                Q(nombre_comercial__icontains=search_text) |
                Q(nit_sociedad__icontains=search_text) |
                Q(tipo_cuenta__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('nombre_sociedad')
    

class ExternalUserType2DeactivatedViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExternalUserType2Deactivated.objects.all()
    serializer_class = ExternalUserType2DeactivatedSerializer
    pagination_class = ViewUsuariosExternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(nombre_sociedad__icontains=search_text) |
                Q(nombre_comercial__icontains=search_text) |
                Q(nit_sociedad__icontains=search_text) |
                Q(tipo_cuenta__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('nombre_sociedad')
    

class ExternalUsersType2ViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ExternalUsersType2View.objects.all()
    serializer_class = ExternalUsersType2ViewSerializer
    pagination_class = ViewUsuariosExternosPagination

    def get_queryset(self):
        search_text = self.request.query_params.get('search', None)
        if search_text:
            queryset = self.queryset.filter(
                Q(email__icontains=search_text) |
                Q(nombre_sociedad__icontains=search_text) |
                Q(nombre_comercial__icontains=search_text) |
                Q(nit_sociedad__icontains=search_text) |
                Q(tipo_cuenta__icontains=search_text) |
                Q(nit_representante__icontains=search_text) |
                Q(dpi__icontains=search_text)
            )
        else:
            queryset = self.queryset.all()
        return queryset.order_by('nombre_sociedad')
