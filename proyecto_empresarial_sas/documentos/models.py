from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator

import uuid
import os

# =========================================================
# HELPERS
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


def roles_default():
    return [
        "gerente",
        "contador",
        "empleado",
        "marketing",
        "rrhh",
        "finanzas",
        "operaciones",
    ]


def validar_extension_archivo(value):
    ext = os.path.splitext(value.name)[1].lower()
    if ext not in EXTENSIONES_PERMITIDAS:
        raise ValidationError("Formato de archivo no permitido")


def _ruta(carpeta, filename):
    ext = filename.split(".")[-1].lower()
    return f"{carpeta}/{uuid.uuid4()}.{ext}"


def ruta_documento(instance, filename):
    return _ruta("documentos", filename)


def ruta_servicio(instance, filename):
    return _ruta("servicios", filename)


def ruta_portafolio(instance, filename):
    return _ruta("portafolio", filename)


def ruta_logos(instance, filename):
    return _ruta("logos", filename)


def ruta_portadas(instance, filename):
    return _ruta("portadas", filename)


def ruta_testimonios(instance, filename):
    return _ruta("testimonios", filename)


# =========================================================
# EMPRESA
# =========================================================


class Empresa(models.Model):

    PLANES = [
        ("gratis", "Gratis"),
        ("pro", "Pro"),
        ("empresarial", "Empresarial"),
    ]

    PLANTILLAS = [
        ("corporativo", "Corporativo"),
        ("clinica", "Clínica"),
        ("restaurant", "Restaurante"),
        ("abogados", "Abogados"),
        ("inmobiliaria", "Inmobiliaria"),
    ]

    usuario_propietario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="empresas_propias",
        null=True,
        blank=True,
    )

    nombre = models.CharField(max_length=200)

    slug = models.SlugField(unique=True, blank=True)

    slogan = models.CharField(max_length=255, blank=True)
    descripcion = models.TextField(blank=True)

    mision = models.TextField(blank=True)
    vision = models.TextField(blank=True)

    valor1 = models.CharField(max_length=120, blank=True)
    valor2 = models.CharField(max_length=120, blank=True)
    valor3 = models.CharField(max_length=120, blank=True)
    valor4 = models.CharField(max_length=120, blank=True)

    logo = models.ImageField(upload_to=ruta_logos, blank=True, null=True)
    portada = models.ImageField(upload_to=ruta_portadas, blank=True, null=True)
    og_imagen = models.ImageField(upload_to=ruta_portadas, blank=True, null=True)

    titulo_seo = models.CharField(max_length=70, blank=True)
    meta_descripcion = models.CharField(max_length=160, blank=True)
    keywords_seo = models.CharField(max_length=300, blank=True)

    correo = models.EmailField(blank=True)
    telefono = models.CharField(max_length=40, blank=True)
    whatsapp = models.CharField(max_length=30, blank=True)

    mensaje_whatsapp = models.CharField(
        max_length=250,
        default="Hola quiero información",
    )

    direccion = models.CharField(max_length=250, blank=True)
    ciudad = models.CharField(max_length=120, blank=True)
    google_maps = models.URLField(blank=True)

    horario = models.CharField(max_length=250, blank=True)
    sitio_web = models.URLField(blank=True)

    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    youtube = models.URLField(blank=True)

    color_primario = models.CharField(max_length=20, default="#0f172a")
    color_secundario = models.CharField(max_length=20, default="#2563eb")

    plantilla = models.CharField(
        max_length=50,
        choices=PLANTILLAS,
        default="corporativo",
    )

    activa_publica = models.BooleanField(default=True)
    mostrar_servicios = models.BooleanField(default=True)
    mostrar_portafolio = models.BooleanField(default=True)
    mostrar_contacto = models.BooleanField(default=True)

    plan = models.CharField(
        max_length=50,
        choices=PLANES,
        default="gratis",
    )

    almacenamiento_max_mb = models.PositiveIntegerField(default=500)

    fecha_creacion = models.DateTimeField(default=timezone.now)

    # =========================================================
    # META (ÍNDICES PARA PERFORMANCE)
    # =========================================================
    class Meta:
        ordering = ["nombre"]
        indexes = [
            models.Index(fields=["nombre"]),
            models.Index(fields=["slug"]),
            models.Index(fields=["ciudad"]),
            models.Index(fields=["usuario_propietario"]),
        ]

    # =========================================================
    # VALIDACIONES
    # =========================================================
    def clean(self):
        super().clean()

        # limpiar espacios
        if self.nombre:
            self.nombre = self.nombre.strip()

        if self.whatsapp:
            self.whatsapp = self.whatsapp.strip()

            numero = self.whatsapp.replace("+", "").replace(" ", "").replace("-", "")

            if not numero.isdigit():
                raise ValidationError("WhatsApp debe contener solo números")

            if len(numero) < 7 or len(numero) > 15:
                raise ValidationError("Número de WhatsApp inválido")

            self.whatsapp = numero

    # =========================================================
    # SAVE SEGURO + SLUG ROBUSTO
    # =========================================================
    def save(self, *args, **kwargs):

        # limpiar nombre siempre
        if self.nombre:
            self.nombre = self.nombre.strip()

        # slug seguro
        if not self.slug:
            base = slugify(self.nombre or "")

            if not base:
                base = f"empresa-{uuid.uuid4().hex[:6]}"

            slug = base
            contador = 1

            while Empresa.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{contador}"
                contador += 1

            self.slug = slug

        self.full_clean()
        super().save(*args, **kwargs)

    # =========================================================
    # ESTRUCTURA INICIAL
    # =========================================================
    def crear_estructura_inicial(self):
        from .models import Carpeta

        areas = [
            ("Gerencia", "gerencia"),
            ("Recursos Humanos", "rrhh"),
            ("Finanzas", "finanzas"),
            ("Marketing", "marketing"),
            ("Operaciones", "operaciones"),
            ("Contabilidad", "contador"),
        ]

        estructura = {
            "Gerencia": ["Documentos", "Procesos", "Reportes"],
            "Recursos Humanos": ["Documentos", "Procesos", "Reportes"],
            "Finanzas": ["Documentos", "Procesos", "Reportes"],
            "Marketing": ["Documentos", "Procesos", "Reportes"],
            "Operaciones": ["Documentos", "Procesos", "Reportes"],
            "Contabilidad": ["Facturas", "Impuestos", "Balances", "Nomina"],
        }

        for nombre_area, tipo in areas:

            raiz, _ = Carpeta.objects.get_or_create(
                empresa=self,
                nombre=nombre_area,
                padre=None,
                defaults={
                    "tipo": tipo,
                    "roles_permitidos": ["gerente", tipo],
                },
            )

            for sub in estructura[nombre_area]:
                Carpeta.objects.get_or_create(
                    empresa=self,
                    padre=raiz,
                    nombre=sub,
                )

    def __str__(self):
        return self.nombre


# =========================================================
# PERFIL
# =========================================================


class Perfil(models.Model):

    ROLES = [
        ("gerente", "Gerente"),
        ("contador", "Contador"),
        ("empleado", "Empleado"),
        ("marketing", "Marketing"),
        ("consulta", "Solo lectura"),
    ]

    AREAS = [
        ("gerencia", "Gerencia"),
        ("rrhh", "RRHH"),
        ("finanzas", "Finanzas"),
        ("marketing", "Marketing"),
        ("operaciones", "Operaciones"),
        ("contador", "Contabilidad"),
    ]

    # =====================================================
    # RELACIONES
    # =====================================================

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="perfil",
    )

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="usuarios",
    )

    # =====================================================
    # PERMISOS
    # =====================================================

    rol = models.CharField(
        max_length=50,
        choices=ROLES,
        default="consulta",
    )

    area = models.CharField(
        max_length=50,
        choices=AREAS,
        default="operaciones",
    )

    cargo = models.CharField(
        max_length=120,
        blank=True,
    )

    # =====================================================
    # DATOS PERFIL
    # =====================================================

    telefono = models.CharField(
        max_length=30,
        blank=True,
    )

    foto = models.ImageField(
        upload_to="perfiles/",
        blank=True,
        null=True,
    )

    bio = models.TextField(blank=True)

    fecha_ingreso = models.DateField(
        null=True,
        blank=True,
    )

    activo = models.BooleanField(default=True)

    # =====================================================
    # META
    # =====================================================

    class Meta:
        ordering = ["user__username"]

        constraints = [
            models.UniqueConstraint(
                fields=["user", "empresa"],
                name="perfil_unico_empresa_usuario",
            )
        ]

        indexes = [
            models.Index(fields=["empresa"]),
            models.Index(fields=["rol"]),
            models.Index(fields=["user"]),
        ]

    # =====================================================
    # VALIDACIÓN SEGURA
    # =====================================================

    def clean(self):
        super().clean()

        if not self.user:
            raise ValidationError("Usuario es obligatorio")

        if not self.empresa:
            raise ValidationError("Empresa es obligatoria")

        # evitar inconsistencias
        if self.rol not in dict(self.ROLES):
            raise ValidationError("Rol inválido")

        if self.area not in dict(self.AREAS):
            raise ValidationError("Área inválida")

        if self.telefono:
            self.telefono = self.telefono.strip()

    # =====================================================
    # HELPERS
    # =====================================================

    def es_gerente(self):
        return self.rol == "gerente"

    def puede_editar(self):
        return self.rol in ["gerente", "contador", "marketing", "empleado"]

    def es_consulta(self):
        return self.rol == "consulta"

    def __str__(self):
        return f"{self.user.username} - {self.empresa.nombre}"


# =========================================================
# CARPETAS
# =========================================================

TIPOS_CARPETA = [
    ("general", "General"),
    ("gerencia", "Gerencia"),
    ("rrhh", "RRHH"),
    ("finanzas", "Finanzas"),
    ("marketing", "Marketing"),
    ("operaciones", "Operaciones"),
    ("contador", "Contabilidad"),
]


class Carpeta(models.Model):

    nombre = models.CharField(max_length=255)

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="carpetas",
    )

    padre = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="subcarpetas",
    )

    tipo = models.CharField(
        max_length=30,
        choices=TIPOS_CARPETA,
        default="general",
    )

    roles_permitidos = models.JSONField(
        default=roles_default,
    )

    usuarios_permitidos = models.ManyToManyField(
        Perfil,
        blank=True,
        related_name="carpetas_permitidas",
    )

    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nombre"]

        indexes = [
            models.Index(fields=["empresa"]),
            models.Index(fields=["tipo"]),
            models.Index(fields=["padre"]),
        ]

    # =====================================================
    # VALIDACIÓN SEGURA
    # =====================================================

    def clean(self):
        super().clean()

        if not self.nombre:
            raise ValidationError("La carpeta debe tener nombre")

        self.nombre = self.nombre.strip()

        if self.padre:

            if self.padre.empresa_id != self.empresa_id:
                raise ValidationError("La carpeta padre debe ser de la misma empresa")

            if self.padre_id == self.id and self.id is not None:
                raise ValidationError("Una carpeta no puede ser su propia padre")

    # =====================================================
    # SAVE SEGURO
    # =====================================================

    def save(self, *args, **kwargs):

        # herencia controlada de seguridad
        if self.padre:

            self.tipo = self.padre.tipo
            self.roles_permitidos = list(self.padre.roles_permitidos)

        self.full_clean()
        super().save(*args, **kwargs)

    # =====================================================
    # PERMISOS (OPTIMIZADOS)
    # =====================================================

    def acceso_permitido(self, perfil):

        if not perfil:
            return False

        if perfil.empresa_id != self.empresa_id:
            return False

        if perfil.es_gerente():
            return True

        if perfil.rol in self.roles_permitidos:
            return True

        # evitar query M2M innecesario si no aplica
        if self.usuarios_permitidos.filter(id=perfil.id).exists():
            return True

        return False

    def puede_ver(self, perfil):
        return self.acceso_permitido(perfil)

    def puede_crear(self, perfil):
        return (
            perfil and perfil.empresa_id == self.empresa_id and not perfil.es_consulta()
        )

    def puede_eliminar(self, perfil):
        return (
            perfil
            and perfil.empresa_id == self.empresa_id
            and perfil.rol in ["gerente", "contador"]
        )

    def puede_administrar(self, perfil):
        return perfil and perfil.empresa_id == self.empresa_id and perfil.es_gerente()

    def __str__(self):
        return self.nombre


# =========================================================
# DOCUMENTOS
# =========================================================


class Documento(models.Model):

    titulo = models.CharField(max_length=200, blank=True)

    archivo = models.FileField(
        upload_to=ruta_documento,
        validators=[validar_extension_archivo],
    )

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="documentos",
    )

    carpeta = models.ForeignKey(
        Carpeta,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="documentos",
    )

    subido_por = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="documentos_subidos",
    )

    es_publico = models.BooleanField(default=False)

    token_publico = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
    )

    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha_creacion"]

        indexes = [
            models.Index(fields=["empresa"]),
            models.Index(fields=["fecha_creacion"]),
            models.Index(fields=["subido_por"]),
            models.Index(fields=["carpeta"]),
        ]

    # =====================================================
    # SEGURIDAD DE ACCESO
    # =====================================================

    def acceso_permitido(self, perfil):

        if not perfil:
            return False

        # público = acceso abierto
        if self.es_publico:
            return True

        # seguridad multiempresa
        if perfil.empresa_id != self.empresa_id:
            return False

        # carpeta controla permisos si existe
        if self.carpeta:
            return self.carpeta.acceso_permitido(perfil)

        # fallback empresa
        return True

    # =====================================================
    # VALIDACIÓN
    # =====================================================

    def clean(self):
        super().clean()

        if not self.empresa:
            raise ValidationError("El documento debe pertenecer a una empresa")

        if self.carpeta:

            if self.carpeta.empresa_id != self.empresa_id:
                raise ValidationError(
                    "La carpeta y el documento deben pertenecer a la misma empresa"
                )

    # =====================================================
    # SAVE SEGURO
    # =====================================================

    def save(self, *args, **kwargs):

        self.full_clean()

        # título automático seguro
        if not self.titulo and self.archivo:
            self.titulo = os.path.basename(self.archivo.name)

        super().save(*args, **kwargs)

    def __str__(self):

        if self.titulo:
            return self.titulo

        if self.archivo:
            return os.path.basename(self.archivo.name)

        return "Documento"


# =========================================================
# SERVICIOS
# =========================================================


class Servicio(models.Model):

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="servicios",
    )

    titulo = models.CharField(max_length=150)

    slug = models.SlugField(blank=True, unique=True)

    descripcion = models.TextField()

    imagen = models.ImageField(
        upload_to=ruta_servicio,
        blank=True,
        null=True,
    )

    url_servicio = models.URLField(blank=True)

    activo = models.BooleanField(default=True)

    destacado = models.BooleanField(default=False)

    boton_texto = models.CharField(max_length=50, default="Solicitar")

    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden", "titulo"]

        indexes = [
            models.Index(fields=["empresa"]),
            models.Index(fields=["slug"]),
            models.Index(fields=["activo"]),
        ]

    # =====================================================
    # SAVE + SLUG SEGURO
    # =====================================================

    def save(self, *args, **kwargs):

        if self.titulo:
            self.titulo = self.titulo.strip()

        if not self.slug:

            base_slug = slugify(self.titulo or "")

            if not base_slug:
                base_slug = f"servicio-{uuid.uuid4().hex[:6]}"

            slug = base_slug
            contador = 1

            while Servicio.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{contador}"
                contador += 1

            self.slug = slug

        super().save(*args, **kwargs)

    def __str__(self):
        return self.titulo


# =========================================================
# PORTAFOLIO
# =========================================================


class Portafolio(models.Model):

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="proyectos",
    )

    titulo = models.CharField(max_length=150)

    descripcion = models.TextField(blank=True)

    imagen = models.ImageField(
        upload_to=ruta_portafolio,
        blank=True,
        null=True,
    )

    tecnologia = models.CharField(max_length=250, blank=True)

    cliente = models.CharField(max_length=150, blank=True)

    url_proyecto = models.URLField(blank=True)

    orden = models.PositiveIntegerField(default=0)

    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["orden", "-fecha"]

        indexes = [
            models.Index(fields=["empresa"]),
            models.Index(fields=["orden"]),
            models.Index(fields=["fecha"]),
        ]

    def save(self, *args, **kwargs):

        if self.titulo:
            self.titulo = self.titulo.strip()

        super().save(*args, **kwargs)

    def __str__(self):
        return self.tituloS


# =========================================================
# TESTIMONIOS
# =========================================================


class Testimonio(models.Model):

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="testimonios",
    )

    nombre = models.CharField(max_length=120)

    cargo = models.CharField(max_length=120, blank=True)

    comentario = models.TextField()

    foto = models.ImageField(
        upload_to=ruta_testimonios,
        blank=True,
        null=True,
    )

    calificacion = models.PositiveIntegerField(
        default=5,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],
        help_text="Valor entre 1 y 5",
    )

    destacado = models.BooleanField(default=True)

    class Meta:
        ordering = ["-id"]

        indexes = [
            models.Index(fields=["empresa"]),
            models.Index(fields=["destacado"]),
        ]

    # =====================================================
    # VALIDACIÓN SEGURA
    # =====================================================

    def clean(self):
        super().clean()

        if self.nombre:
            self.nombre = self.nombre.strip()

        if self.cargo:
            self.cargo = self.cargo.strip()

        if not self.comentario:
            raise ValidationError("El comentario no puede estar vacío")

        if self.empresa is None:
            raise ValidationError("El testimonio debe pertenecer a una empresa")

    def __str__(self):
        return self.nombre or "Testimonio"


# =========================================================
# LEADS
# =========================================================


class Lead(models.Model):

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="leads",
    )

    nombre = models.CharField(max_length=120)

    email = models.EmailField()

    telefono = models.CharField(max_length=60, blank=True)

    mensaje = models.TextField()

    origen = models.CharField(max_length=50, default="web")

    atendido = models.BooleanField(default=False)

    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha"]

        indexes = [
            models.Index(fields=["empresa"]),
            models.Index(fields=["fecha"]),
            models.Index(fields=["email"]),
            models.Index(fields=["atendido"]),
        ]

    # =====================================================
    # VALIDACIÓN SEGURA (ANTI-SPAM BÁSICO)
    # =====================================================

    def clean(self):
        super().clean()

        if self.nombre:
            self.nombre = self.nombre.strip()

        if self.telefono:
            self.telefono = self.telefono.strip()

        if self.mensaje:
            self.mensaje = self.mensaje.strip()

            if len(self.mensaje) < 5:
                raise ValidationError("Mensaje demasiado corto")

        if not self.email:
            raise ValidationError("El email es obligatorio")

        if self.empresa is None:
            raise ValidationError("El lead debe pertenecer a una empresa")

    # =====================================================
    # SEGURIDAD DE ACCESO (OPCIONAL PERO RECOMENDADO)
    # =====================================================

    def pertenece_empresa(self, empresa_id):
        return self.empresa_id == empresa_id

    def __str__(self):
        return f"{self.nombre} - {self.email}"
