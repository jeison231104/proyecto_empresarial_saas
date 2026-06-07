from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import (
    Empresa,
    Perfil,
    Carpeta,
    Servicio,
    Portafolio,
    Testimonio,
)

# =========================================================
# AL CREAR EMPRESA -> estructura inicial automática
# =========================================================


@receiver(post_save, sender=Empresa)
def crear_estructura_empresa(sender, instance, created, **kwargs):

    if not created:
        return

    user = instance.usuario_propietario

    # -----------------------------------
    # Perfil gerente
    # -----------------------------------
    if user:

        Perfil.objects.get_or_create(
            user=user,
            empresa=instance,
            defaults={
                "rol": "gerente",
                "area": "gerencia",
                "cargo": "Propietario",
            },
        )
    # -----------------------------------
    # Carpetas iniciales
    # -----------------------------------
    areas = [
        ("Gerencia", "gerencia"),
        ("Recursos Humanos", "rrhh"),
        ("Finanzas", "finanzas"),
        ("Marketing", "marketing"),
        ("Operaciones", "operaciones"),
    ]

    for nombre, tipo in areas:

        Carpeta.objects.get_or_create(
            empresa=instance, nombre=nombre, defaults={"tipo": tipo}
        )

    # -----------------------------------
    # Servicio demo
    # -----------------------------------
    Servicio.objects.get_or_create(
        empresa=instance,
        titulo="Servicio Principal",
        defaults={
            "descripcion": "Describe aquí tu servicio principal.",
            "destacado": True,
            "orden": 1,
        },
    )

    # -----------------------------------
    # Portafolio demo
    # -----------------------------------
    Portafolio.objects.get_or_create(
        empresa=instance,
        titulo="Proyecto Destacado",
        defaults={
            "descripcion": "Muestra aquí un caso de éxito.",
            "orden": 1,
        },
    )

    # -----------------------------------
    # Testimonio demo
    # -----------------------------------
    Testimonio.objects.get_or_create(
        empresa=instance,
        nombre="Cliente Demo",
        defaults={
            "cargo": "Cliente",
            "comentario": "Excelente servicio y resultados.",
        },
    )
