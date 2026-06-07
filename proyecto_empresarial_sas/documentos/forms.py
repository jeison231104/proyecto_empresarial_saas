from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from captcha.fields import CaptchaField

import os

from .models import (
    Carpeta,
    Documento,
    Perfil,
    Servicio,
    Portafolio,
)

# =========================================================
# CONFIG SEGURIDAD
# =========================================================

EXTENSIONES_PERMITIDAS = [
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".png",
    ".jpg",
    ".jpeg",
    ".ppt",
    ".pptx",
]

IMAGENES_PERMITIDAS = [
    ".jpg",
    ".jpeg",
    ".png",
]

MAX_SIZE = 5 * 1024 * 1024

MAX_IMAGE_SIZE = 3 * 1024 * 1024

# =========================================================
# HELPERS
# =========================================================


def validar_extension(archivo, permitidas):

    ext = os.path.splitext(archivo.name)[1].lower()

    if ext not in permitidas:
        raise ValidationError("Tipo de archivo no permitido")

    return ext


def validar_tamano(archivo, limite):

    if archivo.size > limite:
        raise ValidationError(
            f"Archivo demasiado grande. Máximo {limite // 1024 // 1024}MB"
        )


# =========================================================
# LOGIN
# =========================================================


class LoginForm(forms.Form):

    username = forms.CharField(
        max_length=150,
        strip=True,
        widget=forms.TextInput(
            attrs={
                "placeholder": "👤 Usuario",
                "autocomplete": "off",
                "class": "input-field",
            }
        ),
    )

    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "🔒 Contraseña",
                "autocomplete": "off",
                "class": "input-field",
            }
        )
    )

    captcha = CaptchaField(
        label="",
        error_messages={
            "invalid": "Captcha inválido",
        },
    )


# =========================================================
# PERFIL / CONFIGURACION
# =========================================================


class PerfilForm(forms.ModelForm):

    first_name = forms.CharField(
        label="Nombre",
        max_length=100,
        widget=forms.TextInput(
            attrs={
                "class": "input-field",
            }
        ),
    )

    last_name = forms.CharField(
        label="Apellido",
        max_length=100,
        widget=forms.TextInput(
            attrs={
                "class": "input-field",
            }
        ),
    )

    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                "class": "input-field",
            }
        )
    )

    class Meta:

        model = Perfil

        fields = [
            "telefono",
            "cargo",
            "foto",
        ]

        widgets = {
            "telefono": forms.TextInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "cargo": forms.TextInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "foto": forms.FileInput(
                attrs={
                    "class": "input-field",
                }
            ),
        }

    def __init__(self, *args, **kwargs):

        self.user = kwargs.pop("user")

        super().__init__(*args, **kwargs)

        self.fields["first_name"].initial = self.user.first_name
        self.fields["last_name"].initial = self.user.last_name
        self.fields["email"].initial = self.user.email

    def clean_foto(self):

        foto = self.cleaned_data.get("foto")

        if not foto:
            return foto

        validar_extension(
            foto,
            IMAGENES_PERMITIDAS,
        )

        validar_tamano(
            foto,
            MAX_IMAGE_SIZE,
        )

        return foto

    def save(self, commit=True):

        perfil = super().save(commit=False)

        self.user.first_name = self.cleaned_data["first_name"]
        self.user.last_name = self.cleaned_data["last_name"]
        self.user.email = self.cleaned_data["email"]

        if commit:

            self.user.save()
            perfil.save()

        return perfil


# =========================================================
# CREAR USUARIO
# =========================================================


class CrearUsuarioForm(forms.Form):

    username = forms.CharField(
        max_length=150,
        strip=True,
        widget=forms.TextInput(
            attrs={
                "class": "input-field",
            }
        ),
    )

    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "input-field",
            }
        ),
    )

    rol = forms.ChoiceField(
        choices=Perfil.ROLES,
        widget=forms.Select(
            attrs={
                "class": "input-field",
            }
        ),
    )

    area = forms.ChoiceField(
        choices=Perfil.AREAS,
        widget=forms.Select(
            attrs={
                "class": "input-field",
            }
        ),
    )

    cargo = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "input-field",
            }
        ),
    )

    def __init__(self, *args, **kwargs):

        self.empresa = kwargs.pop("empresa")

        super().__init__(*args, **kwargs)

    def clean_username(self):

        username = self.cleaned_data["username"].strip()

        if len(username) < 3:
            raise ValidationError("Usuario demasiado corto")

        if User.objects.filter(username=username).exists():
            raise ValidationError("Usuario ya existe")

        return username

    def clean_password(self):

        password = self.cleaned_data["password"]

        if len(password) < 6:
            raise ValidationError("La contraseña debe tener mínimo 6 caracteres")

        return password

    def save(self):

        user = User.objects.create_user(
            username=self.cleaned_data["username"],
            password=self.cleaned_data["password"],
        )

        Perfil.objects.create(
            user=user,
            empresa=self.empresa,
            rol=self.cleaned_data["rol"],
            area=self.cleaned_data["area"],
            cargo=self.cleaned_data["cargo"],
        )

        return user


# =========================================================
# EDITAR USUARIO
# =========================================================


class EditarUsuarioForm(forms.ModelForm):

    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(
            attrs={
                "class": "input-field",
            }
        ),
    )

    class Meta:

        model = Perfil

        fields = [
            "rol",
            "area",
            "cargo",
            "activo",
        ]

        widgets = {
            "rol": forms.Select(
                attrs={
                    "class": "input-field",
                }
            ),
            "area": forms.Select(
                attrs={
                    "class": "input-field",
                }
            ),
            "cargo": forms.TextInput(
                attrs={
                    "class": "input-field",
                }
            ),
        }

    def save(self, commit=True):

        perfil = super().save(commit=False)

        nueva_password = self.cleaned_data.get("password")

        if nueva_password:

            if len(nueva_password) < 6:
                raise ValidationError("La contraseña debe tener mínimo 6 caracteres")

            perfil.user.set_password(nueva_password)

            if commit:
                perfil.user.save()

        if commit:
            perfil.save()

        return perfil


# =========================================================
# CARPETAS
# =========================================================


class CarpetaForm(forms.ModelForm):

    roles_permitidos = forms.MultipleChoiceField(
        choices=Perfil.ROLES,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:

        model = Carpeta

        fields = [
            "nombre",
            "padre",
            "roles_permitidos",
        ]

        widgets = {
            "nombre": forms.TextInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "padre": forms.Select(
                attrs={
                    "class": "input-field",
                }
            ),
        }

    def __init__(self, *args, **kwargs):

        self.empresa = kwargs.pop("empresa")

        super().__init__(*args, **kwargs)

        self.fields["padre"].queryset = Carpeta.objects.filter(empresa=self.empresa)

    def clean_nombre(self):

        nombre = self.cleaned_data["nombre"].strip()

        if len(nombre) < 2:
            raise ValidationError("Nombre demasiado corto")

        return nombre

    def save(self, commit=True):

        carpeta = super().save(commit=False)

        carpeta.empresa = self.empresa

        if commit:

            carpeta.save()

            self.save_m2m()

        return carpeta


# =========================================================
# DOCUMENTOS
# =========================================================


class DocumentoForm(forms.ModelForm):

    class Meta:

        model = Documento

        fields = [
            "titulo",
            "archivo",
            "carpeta",
        ]

        widgets = {
            "titulo": forms.TextInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "archivo": forms.FileInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "carpeta": forms.Select(
                attrs={
                    "class": "input-field",
                }
            ),
        }

    def __init__(self, *args, **kwargs):

        self.empresa = kwargs.pop("empresa")

        super().__init__(*args, **kwargs)

        self.fields["carpeta"].queryset = Carpeta.objects.filter(empresa=self.empresa)

    def clean_archivo(self):

        archivo = self.cleaned_data.get("archivo")

        if not archivo:
            raise ValidationError("Seleccione un archivo")

        validar_extension(
            archivo,
            EXTENSIONES_PERMITIDAS,
        )

        validar_tamano(
            archivo,
            MAX_SIZE,
        )

        return archivo

    def clean_titulo(self):

        titulo = self.cleaned_data["titulo"].strip()

        if len(titulo) < 2:
            raise ValidationError("Título demasiado corto")

        return titulo

    def save(self, commit=True):

        documento = super().save(commit=False)

        documento.empresa = self.empresa

        if commit:
            documento.save()

        return documento


# =========================================================
# PERMISOS CARPETA
# =========================================================


class PermisosCarpetaForm(forms.ModelForm):

    roles_permitidos = forms.MultipleChoiceField(
        choices=Perfil.ROLES,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    usuarios_permitidos = forms.ModelMultipleChoiceField(
        queryset=Perfil.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:

        model = Carpeta

        fields = [
            "roles_permitidos",
            "usuarios_permitidos",
        ]

    def __init__(self, *args, **kwargs):

        self.empresa = kwargs.pop("empresa")

        super().__init__(*args, **kwargs)

        self.fields["usuarios_permitidos"].queryset = Perfil.objects.filter(
            empresa=self.empresa,
            activo=True,
        )


# =========================================================
# SERVICIOS
# =========================================================


class ServicioForm(forms.ModelForm):

    class Meta:

        model = Servicio

        fields = [
            "titulo",
            "descripcion",
            "imagen",
            "url_servicio",
            "activo",
            "destacado",
            "boton_texto",
            "orden",
        ]

        widgets = {
            "titulo": forms.TextInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "descripcion": forms.Textarea(
                attrs={
                    "class": "input-field",
                }
            ),
            "imagen": forms.FileInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "url_servicio": forms.URLInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "boton_texto": forms.TextInput(
                attrs={
                    "class": "input-field",
                }
            ),
        }

    def clean_titulo(self):

        titulo = self.cleaned_data["titulo"].strip()

        if len(titulo) < 3:
            raise ValidationError("Título demasiado corto")

        return titulo

    def clean_url_servicio(self):

        url = self.cleaned_data.get("url_servicio")

        if url:

            validator = URLValidator()

            try:
                validator(url)

            except ValidationError:
                raise ValidationError("URL inválida")

        return url

    def clean_imagen(self):

        imagen = self.cleaned_data.get("imagen")

        if not imagen:
            return imagen

        validar_extension(
            imagen,
            IMAGENES_PERMITIDAS,
        )

        validar_tamano(
            imagen,
            MAX_IMAGE_SIZE,
        )

        return imagen


# =========================================================
# PORTAFOLIO
# =========================================================


class PortafolioForm(forms.ModelForm):

    class Meta:

        model = Portafolio

        fields = [
            "titulo",
            "descripcion",
            "imagen",
            "tecnologia",
            "cliente",
            "url_proyecto",
            "orden",
        ]

        widgets = {
            "titulo": forms.TextInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "descripcion": forms.Textarea(
                attrs={
                    "class": "input-field",
                }
            ),
            "imagen": forms.FileInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "tecnologia": forms.TextInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "cliente": forms.TextInput(
                attrs={
                    "class": "input-field",
                }
            ),
            "url_proyecto": forms.URLInput(
                attrs={
                    "class": "input-field",
                }
            ),
        }

    def clean_titulo(self):

        titulo = self.cleaned_data["titulo"].strip()

        if len(titulo) < 3:
            raise ValidationError("Título demasiado corto")

        return titulo

    def clean_url_proyecto(self):

        url = self.cleaned_data.get("url_proyecto")

        if url:

            validator = URLValidator()

            try:
                validator(url)

            except ValidationError:
                raise ValidationError("URL inválida")

        return url

    def clean_imagen(self):

        imagen = self.cleaned_data.get("imagen")

        if not imagen:
            return imagen

        validar_extension(
            imagen,
            IMAGENES_PERMITIDAS,
        )

        validar_tamano(
            imagen,
            MAX_IMAGE_SIZE,
        )

        return imagen
