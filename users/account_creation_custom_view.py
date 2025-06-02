from datetime import datetime, timedelta
import logging
from django.conf import settings
from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import CustomUser
from .serializers import FormDataSerializer
from django.core.mail import send_mail
from rest_framework.permissions import AllowAny
import jwt
from rest_framework.decorators import api_view
from django.utils import timezone
from django.template.loader import render_to_string
from django.core.mail import EmailMessage


class AccountCreationEmailAPIView(APIView):
    permission_classes = [AllowAny]
    http_method_names = ['post']

    def post(self, request, *args, **kwargs):
        serializer = FormDataSerializer(data=request.data)
        if serializer.is_valid():
            # Check if user exists
            dpi = serializer.validated_data.get('dpi')
            email = serializer.validated_data.get('email')
            if CustomUser.objects.filter(dpi=dpi).exists() or CustomUser.objects.filter(email=email).exists():
                return Response({"error": "Ya existe un usuario con este DPI o correo electrónico."}, status=status.HTTP_400_BAD_REQUEST)

            # Create JWT token
            token = self.create_jwt_token({'form_data': serializer.validated_data, 'current_step': 2})
            completion_url = f"{settings.FRONTEND_URL}/auth/login?token={token}&step=2"
            self.send_account_completion_email(email, completion_url)
            return Response({"message": "Correo electrónico enviado para la creación de cuenta. Revisa tu bandeja de entrada para completar el proceso."}, status=status.HTTP_200_OK)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def send_account_completion_email(self, email, completion_url):
        subject = "Completa la Creación de Tu Cuenta"
        mensaje = "Haz clic en el botón a continuación para completar la creación de tu cuenta."
        
        email_content = render_to_string('emails/new_user.html', {
            'motivo': subject,
            'mensaje': mensaje,
            'enlace': completion_url 
        })
        
        email = EmailMessage(
            subject,
            email_content,
            'development@wearehumanbrands.com',
            to=[email],
        )
        
        email.content_subtype = "html"
        email.encoding = 'utf-8'
        email.send()

        return JsonResponse({"message": "Correo enviado exitosamente."}, status=200)
    
        
    # def create_jwt_token(self, payload):
    #     exp_time = timezone.now() + timedelta(hours=24)
    #     payload.update({'exp': exp_time, 'iat': timezone.now()})
    #     token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
    #     return token
    
    def create_jwt_token(self, payload):
        exp_time = timezone.now() + timedelta(hours=24)
        payload.update({'exp': exp_time, 'iat': timezone.now()})
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
        print(f"Encoded token type: {type(token)}")  # Depuración
        # Asegúrate de que el token sea una cadena
        if isinstance(token, bytes):
            token = token.decode('utf-8')
        print(f"Final token type: {type(token)}")  # Depuración    
        return token

    # @api_view(['POST'])
    # def verify_account_creation_token(request):
    #     token = request.data.get('token')
    #     try:
    #         payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
    #         # Check if user already exists or any other checks you need
    #         return Response({"message": "Token is valid", "data": payload}, status=status.HTTP_200_OK)
    #     except jwt.ExpiredSignatureError:
    #         return Response({"error": "This token has expired"}, status=status.HTTP_400_BAD_REQUEST)
    #     except jwt.InvalidTokenError:
    #         return Response({"error": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)
    
    
    # @api_view(['GET'])
    # def verify_token(request):
    #     logger = logging.getLogger(__name__)
    #     token = request.GET.get('token', None)
    #     if token is None:
    #         return Response({'error': 'Token is required'}, status=400)
    #     try:
    #         payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
    #         logger.info(f"Token verified successfully. Payload: {payload}")
    #     except jwt.ExpiredSignatureError:
    #         logger.error("Token expired.")
    #         # Handle expired token
    #     except jwt.InvalidTokenError:
    #         logger.error("Invalid token.")

    @api_view(['POST'])
    def verify_account_creation_token(request):
        token = request.data.get('token')
        print(f"Received token type: {type(token)}")  # Depuración
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
            print(f"Decoded payload: {payload}")  # Depuración
            # Check if user already exists or any other checks you need
            return Response({"message": "Token is valid", "data": payload}, status=status.HTTP_200_OK)
        except jwt.ExpiredSignatureError:
            return Response({"error": "This token has expired"}, status=status.HTTP_400_BAD_REQUEST)
        except jwt.InvalidTokenError:
            return Response({"error": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)

    @api_view(['GET'])
    def verify_token(request):
        logger = logging.getLogger(__name__)
        token = request.GET.get('token', None)
        print(f"Received token type: {type(token)}")  # Depuración
        if token is None:
            return Response({'error': 'Token is required'}, status=400)
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
            logger.info(f"Token verified successfully. Payload: {payload}")
            return Response({"message": "Token verified successfully", "data": payload}, status=status.HTTP_200_OK)
        except jwt.ExpiredSignatureError:
            logger.error("Token expired.")
            return Response({"error": "Token expired"}, status=status.HTTP_400_BAD_REQUEST)
        except jwt.InvalidTokenError:
            logger.error("Invalid token.")
            return Response({"error": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)