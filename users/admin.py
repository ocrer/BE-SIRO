from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from .forms import CustomUserCreationForm, CustomUserChangeForm
from .models import CustomUser, DepartamentoUser, DireccionUser
from .models import (
    CustomUser, UserProfile, InternalUser, ExternalUserType1, ExternalUserType2,
    Direccion, Renglon, EmailVerification, Document
)
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
@admin.register(DireccionUser)
class DireccionAdmin(admin.ModelAdmin):
    list_display = ['direccion_id','descripcion']
    
@admin.register(DepartamentoUser)
class DepartamentoAdmin(admin.ModelAdmin):
    list_display = ['direccion_id','departamento']
    

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'UserProfile'


class CustomUserAdmin(BaseUserAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    model = CustomUser
    list_display = ('email', 'dpi', 'is_active', 'is_staff')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups')
    search_fields = ('email', 'dpi')
    ordering = ('email',)
    readonly_fields = ('date_joined',)

    fieldsets = (
        (None, {'fields': ('email', 'dpi', 'password')}),
        (_('Personal info'), {'fields': ()}),  # Adjust if needed
        (_('Permissions'), {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'dpi', 'password1', 'password2', 'is_staff', 'is_active')
        }),
    )


class DireccionAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)

class RenglonAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    search_fields = ('nombre',)

class EmailVerificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'verification_code', 'is_verified', 'code_generation_time')
    search_fields = ('user', 'verification_code')

class DocumentAdmin(admin.ModelAdmin):
    list_display = ('user', 'document_type', 'uploaded_at')
    search_fields = ('user', 'document_type')

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(UserProfile)  
admin.site.register(InternalUser)  
admin.site.register(ExternalUserType1)  
admin.site.register(ExternalUserType2)  
admin.site.register(Direccion, DireccionAdmin)
admin.site.register(Renglon, RenglonAdmin)
admin.site.register(EmailVerification, EmailVerificationAdmin)
admin.site.register(Document, DocumentAdmin)