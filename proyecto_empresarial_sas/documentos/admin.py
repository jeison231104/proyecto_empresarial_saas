from django.contrib import admin

from .models import (
    Empresa,
    Perfil,
    Carpeta,
    Documento,
    Servicio,
    Portafolio,
    Testimonio,
    Lead,
)

# =========================================================
# EMPRESA
# =========================================================


@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):

    list_display = (
        "nombre",
        "plan",
        "activa_publica",
        "ciudad",
        "correo",
        "fecha_creacion",
    )

    search_fields = (
        "nombre",
        "correo",
        "ciudad",
    )

    list_filter = (
        "plan",
        "activa_publica",
        "fecha_creacion",
    )

    prepopulated_fields = {
        "slug": ("nombre",),
    }


# =========================================================
# PERFIL
# =========================================================


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "empresa",
        "rol",
        "area",
        "activo",
    )

    search_fields = (
        "user__username",
        "empresa__nombre",
    )

    list_filter = (
        "rol",
        "area",
        "activo",
    )


# =========================================================
# CARPETAS
# =========================================================


@admin.register(Carpeta)
class CarpetaAdmin(admin.ModelAdmin):

    list_display = (
        "nombre",
        "empresa",
        "tipo",
        "padre",
        "fecha_creacion",
    )

    search_fields = (
        "nombre",
        "empresa__nombre",
    )

    list_filter = (
        "tipo",
        "empresa",
    )


# =========================================================
# DOCUMENTOS
# =========================================================


@admin.register(Documento)
class DocumentoAdmin(admin.ModelAdmin):

    list_display = (
        "titulo",
        "empresa",
        "carpeta",
        "es_publico",
        "fecha_creacion",
    )

    search_fields = (
        "titulo",
        "empresa__nombre",
    )

    list_filter = (
        "es_publico",
        "fecha_creacion",
    )


# =========================================================
# SERVICIOS
# =========================================================


@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):

    list_display = (
        "titulo",
        "empresa",
        "activo",
        "destacado",
        "orden",
    )

    search_fields = (
        "titulo",
        "empresa__nombre",
    )

    list_filter = (
        "activo",
        "destacado",
    )

    prepopulated_fields = {
        "slug": ("titulo",),
    }


# =========================================================
# PORTAFOLIO
# =========================================================


@admin.register(Portafolio)
class PortafolioAdmin(admin.ModelAdmin):

    list_display = (
        "titulo",
        "empresa",
        "cliente",
        "fecha",
    )

    search_fields = (
        "titulo",
        "cliente",
        "empresa__nombre",
    )

    list_filter = ("fecha",)


# =========================================================
# TESTIMONIOS
# =========================================================


@admin.register(Testimonio)
class TestimonioAdmin(admin.ModelAdmin):

    list_display = (
        "nombre",
        "empresa",
        "calificacion",
        "destacado",
    )

    search_fields = (
        "nombre",
        "empresa__nombre",
    )

    list_filter = (
        "calificacion",
        "destacado",
    )


# =========================================================
# LEADS
# =========================================================


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):

    list_display = (
        "nombre",
        "empresa",
        "email",
        "telefono",
        "origen",
        "atendido",
        "fecha",
    )

    search_fields = (
        "nombre",
        "email",
        "empresa__nombre",
    )

    list_filter = (
        "atendido",
        "origen",
        "fecha",
    )
