import json
from django.core.mail import send_mail
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import QueryDict
from users.models import CustomUser, DireccionUser

@csrf_exempt
def send_notification_email(request):
    try:
        # Obtener el nombre de la dirección desde el cuerpo de la solicitud
        body = json.loads(request.body)
        direccion = body.get('direccion', 'No especificado')
        emails_destino = get_emails_by_direccion(13)
        print(direccion)

        send_mail(
            'Notificación',
            f'La {direccion} ha enviado su POA para revision.',
            'humanbrandstesting@outlook.com',
            emails_destino,  # Pasa la lista directamente
            fail_silently=False,
        )
        return JsonResponse({"message": "Correo enviado exitosamente."}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
def email_justificacion(request, direccion_id):
    try:
        # Parsear el cuerpo de la solicitud
        body = json.loads(request.body)
        # Obtener la dirección, la lista de correos electrónicos y el contenido del mensaje
        direccion = body.get('direccion', 'No especificado')
        
        
        emails_destino = body.get('emails', ['yveliz@inap.gob.gt'])  # Asume que es una lista
        mensaje = body.get('mensaje', 'Mensaje no proporcionado')
        emails_destino = get_emails_by_direccion(direccion_id)
        print(emails_destino)
        # Enviar el correo electrónico
        send_mail(
            'Notificación',
            f'{direccion} : {mensaje}',
            'humanbrandstesting@outlook.com',
            emails_destino,  # Pasa la lista directamente
            fail_silently=False,
        )
        return JsonResponse({"message": "Correo enviado exitosamente."}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
    


def get_emails_by_direccion(direccion_id):
    users = CustomUser.objects.filter(direccion_id=direccion_id)
    return [user.email for user in users]



import random
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.core.mail import EmailMessage

def send_verification_code(user_email):
    code = random.randint(100000, 999999)  # Genera un código aleatorio de 6 dígitos
    
    try:
        email_content = render_to_string('emails/auth_template.html', {
            'codigo':code
        })

        email = EmailMessage(
            'Código de verificación',
            email_content,
            'humanbrandstesting@outlook.com',
            [user_email]
        )
        email.content_subtype = "html"  # Importante para enviar HTML
        email.send()

        return JsonResponse({"message": "Correo enviado exitosamente."}, status=200)
        
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

    send_mail(
        'Tu código de verificación',
        f'Tu código es: {code}',
        [user_email],
        fail_silently=False,
    )
    return code
        


from django.http import JsonResponse
import json

@csrf_exempt
def email_justificacion_return(request, direccion_id):
    try:
        body = json.loads(request.body)
        direccion = body.get('direccionNombre', 'No especificado')
        mensaje = body.get('mensaje', 'Mensaje no proporcionado')
        motivo = body.get('motivo', 'Motivo no especificado')
        dato_extra = body.get('dato_extra', '')

        # Obtener los emails de destino
        emails_destino = get_emails_by_direccion(direccion_id)

        # Renderizar el template del correo electrónico
        email_content = render_to_string('emails/email_template.html', {
            'direccion': direccion,
            'mensaje': mensaje,
            'motivo': motivo,
            'dato_extra': dato_extra
        })

        # Crear y enviar el correo electrónico
        email = EmailMessage(
            'Notificación',
            email_content,
            'humanbrandstesting@outlook.com',
            emails_destino
        )
        email.content_subtype = "html"  # Importante para enviar HTML
        email.send()
        

        return JsonResponse({"message": "Correo enviado exitosamente."}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
        
        

@csrf_exempt
def email_to_group_and_direccion(request):
    try:
        # Parsear el cuerpo de la solicitud
        body = json.loads(request.body)
        
        # Obtener la lista de IDs de grupos, la dirección y el contenido del mensaje
        group_ids = body.get('groups', [])  # Asume que es una lista de IDs
        direccion_id = body.get('direccion_id')
        mensaje = body.get('mensaje', 'Mensaje no proporcionado')
        print(group_ids)
        emails_destino = get_emails_by_groups_and_direccion(group_ids, direccion_id)
        print(emails_destino)
        
        # Enviar el correo electrónico
        send_mail(
            'Notificación',
            mensaje,
            'humanbrandstesting@outlook.com',
            emails_destino,  # Pasa la lista directamente
            fail_silently=False,
        )
        return JsonResponse({"message": "Correo enviado exitosamente."}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

def get_emails_by_groups_and_direccion(group_ids, direccion_id):
    # Filtrar usuarios que pertenecen a los grupos especificados y a la dirección especificada
    users = CustomUser.objects.filter(groups__id__in=group_ids, direccion_id=direccion_id).distinct()
    return [user.email for user in users]


def get_name_mail_by_groups_and_dir(group_ids, direccion_id):
    # Filtrar usuarios que pertenecen a los grupos especificados y a la dirección especificada
    users = CustomUser.objects.filter(groups__id__in=group_ids, direccion_id=direccion_id).distinct()
    return [{"name": f"{user.first_name} {user.last_name}", "email": user.email} for user in users]


from django.http import JsonResponse

@csrf_exempt
def get_emails_view(request):
    try:
        body = json.loads(request.body)
        group_ids = body.get('groups', [])
        direccion_id = body.get('direccion_id')
        user_data = get_name_mail_by_groups_and_dir(group_ids, direccion_id)
        return JsonResponse({"users": user_data}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
    
    
from django.core.mail import send_mail
from django.http import JsonResponse
import json
from django.views.decorators.csrf import csrf_exempt
from django.template.loader import render_to_string
from django.core.mail import EmailMessage

@csrf_exempt
def send_custom_email(request):
    try:
        # Parsear el cuerpo de la solicitud
        body = json.loads(request.body)
        
        # Obtener el asunto, lista de correos y el contenido del mensaje
        subject = body.get('subject', 'No especificado')
        emails_destino = body.get('emails', [])  # Asume que es una lista
        mensaje = body.get('mensaje', 'Mensaje no proporcionado')

        email_content = render_to_string('emails/email_template.html', {
            'sistema': 'sipp',
            'motivo': subject,
            'mensaje': mensaje
        })

        email = EmailMessage(
            subject,
            email_content,
            'humanbrandstesting@outlook.com', #TODO cambiar correo a SIGO
            emails_destino
        )

        email.content_subtype = "html"
        email.encoding = 'utf-8'
        email.send()

        return JsonResponse({"message": "Correo enviado exitosamente."}, status=200)
        
        # Enviar el correo electrónico
        send_mail(
            subject,
            mensaje,
            'sipp@inap.gob.gt',
            emails_destino,  # Pasa la lista directamente
            fail_silently=False,
        )
        return JsonResponse({"message": "Correo enviado exitosamente."}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)