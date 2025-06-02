from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.response import Response
from users.models import EmailVerification
from users.utils import create_and_send_code
from django.urls import reverse
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.response import Response
from rest_framework.decorators import api_view, parser_classes
from ocret.models import Departamentos, Municipios
from ocret.serializers import DepartamentosSerializer, MunicipiosSerializer
#from users.models import EmailVerification
#from users.utils import create_and_send_code
class CustomTokenObtainPairView(TokenObtainPairView):
    
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        
        # Verifica si la validación fue exitosa
        if response.status_code == 200:
            user = self.user_from_request(request)  # Aquí es donde obtienes el objeto user
            create_and_send_code(user)  # Utiliza la función para generar y enviar el código

        return response

    def user_from_request(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return serializer.user


@api_view(['GET'])
def api_root(request, format=None):
    return Response({
        'solicitudes': reverse('solicitudes-list', request=request, format=format),
        'solicitantes': reverse('solicitantes-list', request=request, format=format),
        'ethnics': reverse('ethnics', request=request, format=format),
        'rates': reverse('rates', request=request, format=format),
    })



@api_view(['GET'])
def get_all_departments(request):
    departments = Departamentos.objects.all().order_by('departamento')
    
    serializer = DepartamentosSerializer(departments, many = True)
    
    return Response(serializer.data)

@api_view(['GET'])
def get_all_municipalities(request):
    states = Municipios.objects.all().order_by('municipio')

    serializer = MunicipiosSerializer(states, many = True)

    return Response(serializer.data)
