import random
from django.core.mail import send_mail
from .models import CustomUser, EmailVerification
from datetime import datetime, timedelta
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.core.mail import EmailMessage

def generate_verification_code():
    return ''.join([str(random.randint(0, 9)) for _ in range(6)])

def send_verification_email(email, code):
    send_mail(
        'Codigo de verificación',
        f'To codigo de verificación es: {code}',
        'humanbrandstesting@outlook.com',
        [email],
        fail_silently=False,
    )

def send_verification_email(email, code):
    try:
        email_content = render_to_string('emails/auth_template.html', {
            'codigo':code
        })

        email = EmailMessage(
            'Código de verificación',
            email_content,
            'humanbrandstesting@outlook.com',
            [email]
        )
        email.content_subtype = "html"  # Importante para enviar HTML
        email.send()

        return JsonResponse({"message": "Correo enviado exitosamente."}, status=200)
        
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def create_and_send_code(user):
    code = generate_verification_code()
    send_verification_email(user.email, code)
    print("paso")
    verification_entry = EmailVerification(user=user, verification_code=code)
    try:
        print("entro {verification_entry}")
        verification_entry.save()
        print(verification_entry)
    except Exception as e:
        print(f"Error al guardar el código de verificación: {e}")

def verify_code(user, input_code):
    verification_entry = EmailVerification.objects.filter(user=user).last()
    if not verification_entry:
        return False
    if verification_entry.verification_code == input_code:
        verification_entry.is_verified = True
        verification_entry.save()
        return True
    return False

def is_code_expired(verification_entry):
    expiration_time = verification_entry.code_generation_time + timedelta(minutes=3)
    return datetime.now() > expiration_time


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .utils import verify_code

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_code_view(request):
    user = request.user
    input_code = request.data.get('code')
    
    if verify_code(user, input_code):
        # Aquí puedes generar y devolver un token JWT u otro token de autenticación
        return Response({"detail": "Verificación exitosa"})
    else:
        return Response({"error": "Condigo de verificación invalido"}, status=400)
