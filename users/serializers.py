from rest_framework import serializers
from .models import *
from django.contrib.auth.models import Group
from django.contrib.auth.hashers import make_password
from django.db import transaction


class DireccionUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = DireccionUser
        fields = '__all__'  # o especifica los campos que necesites

class DepartamentoUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = DepartamentoUser
        fields = '__all__'  # o especifica los campos que necesites
        
class UserSerializer(serializers.ModelSerializer):
    direccion = DireccionUserSerializer(read_only=True)
    custom_permissions = serializers.StringRelatedField(many=True, read_only=True)
    from rest_framework import serializers
from .models import CustomUser, DepartamentoUser, DireccionUser


class DireccionUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = DireccionUser
        fields = '__all__'  # o especifica los campos que necesites

class DepartamentoUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = DepartamentoUser
        fields = '__all__'  # o especifica los campos que necesites
        
class UserSerializer(serializers.ModelSerializer):
    direccion = DireccionUserSerializer(read_only=True)
    custom_permissions = serializers.StringRelatedField(many=True, read_only=True)
    groups = serializers.PrimaryKeyRelatedField(many=True, queryset=Group.objects.all())

    departamento = serializers.PrimaryKeyRelatedField(queryset=DepartamentoUser.objects.all(), allow_null=True)

    class Meta:
        model = CustomUser
        fields = ('id', 'username','email', 'direccion', 'departamento', 'custom_permissions', 'groups','first_name', 'last_name')

# Changes start here 

class CustomUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)
    groups = serializers.PrimaryKeyRelatedField(queryset=Group.objects.all(), many=True, required=False)

    class Meta:
        model = CustomUser
        fields = ['id', 'email', 'dpi', 'nit', 'passport', 'password', 'is_active', 'is_staff', 'date_joined', 'groups']
        print("fields", fields)

    def validate(self, data):
        if not data.get('dpi') and not data.get('passport'):
            raise serializers.ValidationError('Either DPI or Passport field must be set')
        if data.get('passport') and data.get('nationality') == 'Guatemala':
            raise serializers.ValidationError('Nationality cannot be Guatemala if passport is provided')
        if data.get('dpi') and not data.get('nit') and data.get('residenceCountry') == 'Guatemala':
            raise serializers.ValidationError('NIT is required if DPI is provided and residence country is Guatemala')
        return data
    
    def create(self, validated_data):
        groups_data = validated_data.pop('groups', None)
        password = validated_data.pop('password', None)
        if password:
            validated_data['password'] = make_password(password)
        user = CustomUser.objects.create_user(**validated_data)
        if groups_data:
            user.groups.set(groups_data)
        return user
    
    def update(self, instance, validated_data):
        with transaction.atomic():            
            password = validated_data.pop('password', None)
            group_data = validated_data.pop('groups', None)

            if password:
                instance.set_password(password)

            for attr, value in validated_data.items():
                setattr(instance, attr, value)

            instance.save()

            if group_data is not None:
                instance.groups.set(group_data)

            return instance



class UserProfileSerializer(serializers.ModelSerializer):
    user = CustomUserSerializer(read_only=True)
    def validate_nit(self, value):
        if value == '':
            return None
        return value
    

    class Meta:
        model = UserProfile
        fields = '__all__'


class InternalUserSerializer(serializers.ModelSerializer):
    direccion = serializers.PrimaryKeyRelatedField(queryset=DireccionUser.objects.all())
    renglon = serializers.PrimaryKeyRelatedField(queryset=Renglon.objects.all())
    groups = serializers.PrimaryKeyRelatedField(queryset=Group.objects.all(), many=True, required=False)

    extra_kwargs = {
            'direccion': {'required': False},
            'renglon': {'required': False},
        }
    
    class Meta:
        model = InternalUser
        fields = '__all__'

class ExternalUserType1Serializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalUserType1
        fields = '__all__'

class ExternalUserType2Serializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalUserType2
        fields = '__all__'

class DireccionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Direccion
        fields = ['id', 'nombre']

class RenglonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Renglon
        fields = ['id', 'nombre']


class FormDataSerializer(serializers.Serializer):

    primer_nombre = serializers.CharField()
    primer_apellido = serializers.CharField()
    dpi = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField()


class AccountTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountType
        fields = '__all__'

class ViewUsuariosInternosSerializer(serializers.ModelSerializer):
    class Meta:
        model = ViewUsuariosInternos
        fields = '__all__'

class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ['id', 'name']

        
class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = '__all__'

class DepartamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Departamentos
        fields = '__all__'

class MunicipioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Municipios
        fields = '__all__'

class ZonaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Zonas
        fields = '__all__'
        
class ViewUsuariosInternosEliminadosSerializer(serializers.ModelSerializer):
    class Meta:
        model = ViewUsuariosInternosEliminados
        fields = '__all__'
        
class ViewUsuariosExternosEliminadosSerializer(serializers.ModelSerializer):
    class Meta:
        model = ViewUsuariosExternosEliminados
        fields = '__all__'


class ExternalUsersActiveSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalUsersActive
        fields = '__all__'

class ExternalUsersPendingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalUsersPending
        fields = '__all__'

class ExternalUsersDeactivatedSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalUsersDeactivated
        fields = '__all__'
        
class ExternalUsersViewSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalUsersView
        fields = '__all__'

class ExternalUsersType2ViewSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalUsersType2View
        fields = '__all__'

class ExternalUserType2ActiveSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalUserType2Active
        fields = '__all__'

class ExternalUserType2PendingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalUserType2Pending
        fields = '__all__'

class ExternalUserType2DeactivatedSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalUserType2Deactivated
        fields = '__all__'

class InternalUsersSerializer(serializers.ModelSerializer):
    Groups = serializers.SerializerMethodField()

    def get_Groups(self, obj):
        return [int(g) for g in obj.Groups.split(', ')] if obj.Groups else []

    class Meta:
        model = InternalUsers
        fields = '__all__'

class InternalUsersActiveSerializer(serializers.ModelSerializer):
    Groups = serializers.SerializerMethodField()

    def get_Groups(self, obj):
        return [int(g) for g in obj.Groups.split(', ')] if obj.Groups else []

    class Meta:
        model = InternalUsersActive
        fields = '__all__'

class InternalUsersPendingSerializer(serializers.ModelSerializer):
    Groups = serializers.SerializerMethodField()

    def get_Groups(self, obj):
        return [int(g) for g in obj.Groups.split(', ')] if obj.Groups else []

    class Meta:
        model = InternalUsersPending
        fields = '__all__'

class InternalUsersDeactivatedSerializer(serializers.ModelSerializer):
    Groups = serializers.SerializerMethodField()

    def get_Groups(self, obj):
        return [int(g) for g in obj.Groups.split(', ')] if obj.Groups else []

    class Meta:
        model = InternalUsersDeactivated
        fields = '__all__'

class InternalUsersActiveAndPendingSerializer(serializers.ModelSerializer):
    Groups = serializers.SerializerMethodField()

    def get_Groups(self, obj):
        return [int(g) for g in obj.Groups.split(', ')] if obj.Groups else []

    class Meta:
        model = InternalUsersActiveAndPending
        fields = '__all__'


class UserGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserGroup
        fields = '__all__'
        