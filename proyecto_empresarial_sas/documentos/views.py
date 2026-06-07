from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import FileResponse, Http404
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.db import transaction
from django_ratelimit.decorators import ratelimit
from django.views.decorators.csrf import csrf_protect

from .models import (
    Empresa,
    Perfil,
    Carpeta,
    Documento,
    Servicio,
    Portafolio,
    Testimonio,
)

from .forms import LoginForm

import os

# ======================================================
# CONFIG
# ======================================================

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

MAX_SIZE = 5 * 1024 * 1024


# ======================================================
# HELPERS
# ======================================================


def get_perfil(user):
    try:
        perfil = Perfil.objects.select_related(
            "empresa",
            "user",
        ).get(user=user)

    except Perfil.DoesNotExist:
        raise PermissionDenied("Usuario sin perfil")

    if not perfil.activo:
        raise PermissionDenied("Usuario inactivo")

    return perfil


def es_gerente(perfil):
    return perfil.rol == "gerente"


def puede_editar(perfil):
    return perfil.rol != "consulta"


def validar_archivo(archivo):
    ext = os.path.splitext(archivo.name)[1].lower()

    if ext not in EXTENSIONES_PERMITIDAS:
        return "Formato no permitido"

    if archivo.size > MAX_SIZE:
        return "Máximo permitido 5MB"

    return None


# ======================================================
# AUTH
# ======================================================


@csrf_protect
@ratelimit(
    key="ip",
    rate="2/m",
    method="POST",
    block=True,
)
def login_view(request):

    # =====================================
    # SI YA ESTÁ LOGUEADO
    # =====================================

    if request.user.is_authenticated:
        return redirect("documentos:dashboard")

    # =====================================
    # FORM
    # =====================================

    form = LoginForm()

    # =====================================
    # POST
    # =====================================

    if request.method == "POST":

        form = LoginForm(request.POST)

        # =====================================
        # VALIDAR FORM + CAPTCHA
        # =====================================

        if form.is_valid():

            username = form.cleaned_data["username"].strip()
            password = form.cleaned_data["password"].strip()

            # =====================================
            # AUTENTICACIÓN
            # =====================================

            user = authenticate(
                request,
                username=username,
                password=password,
            )

            # =====================================
            # USUARIO INVÁLIDO
            # =====================================

            if not user:
                return render(
                    request,
                    "login.html",
                    {
                        "form": form,
                        "error": "Credenciales inválidas",
                    },
                )

            # =====================================
            # PERFIL
            # =====================================

            if not hasattr(user, "perfil"):
                return render(
                    request,
                    "login.html",
                    {
                        "form": form,
                        "error": "Usuario sin perfil",
                    },
                )

            # =====================================
            # PERFIL INACTIVO
            # =====================================

            if not user.perfil.activo:
                return render(
                    request,
                    "login.html",
                    {
                        "form": form,
                        "error": "Usuario inactivo",
                    },
                )

            # =====================================
            # LOGIN
            # =====================================

            login(request, user)

            messages.success(
                request,
                "Bienvenido al sistema",
            )

            return redirect("documentos:dashboard")

        # =====================================
        # CAPTCHA INVÁLIDO
        # =====================================

        return render(
            request,
            "login.html",
            {
                "form": form,
                "error": "Verificación de seguridad inválida",
            },
        )

    # =====================================
    # GET
    # =====================================

    return render(
        request,
        "login.html",
        {
            "form": form,
        },
    )


# ======================================================
# LOGOUT
# ======================================================


@login_required
def logout_view(request):

    logout(request)

    messages.success(
        request,
        "Sesión cerrada correctamente",
    )

    return redirect("documentos:login")


# ======================================================
# REGISTRO SAAS
# ======================================================


@csrf_protect
@ratelimit(
    key="ip",
    rate="3/m",
    method="POST",
    block=True,
)
def registro(request):

    # =====================================
    # SI YA ESTÁ LOGUEADO
    # =====================================

    if request.user.is_authenticated:
        return redirect("documentos:dashboard")

    # =====================================
    # POST
    # =====================================

    if request.method == "POST":

        try:

            with transaction.atomic():

                # =====================================
                # DATOS
                # =====================================

                username = request.POST.get(
                    "username",
                    "",
                ).strip()

                password = request.POST.get(
                    "password",
                    "",
                ).strip()

                nombre_empresa = request.POST.get(
                    "nombre_empresa",
                    "",
                ).strip()

                correo = request.POST.get(
                    "correo",
                    "empresa@email.com",
                ).strip()

                telefono = request.POST.get(
                    "telefono",
                    "000000",
                ).strip()

                ciudad = request.POST.get(
                    "ciudad",
                    "",
                ).strip()

                slogan = request.POST.get(
                    "slogan",
                    "",
                ).strip()

                descripcion = request.POST.get(
                    "descripcion",
                    "",
                ).strip()

                plantilla = request.POST.get(
                    "plantilla",
                    "corporativo",
                ).strip()

                # =====================================
                # VALIDACIONES
                # =====================================

                if not username:
                    raise Exception("Debes ingresar usuario")

                if not password:
                    raise Exception("Debes ingresar contraseña")

                if len(password) < 6:
                    raise Exception("La contraseña debe tener mínimo 6 caracteres")

                if not nombre_empresa:
                    raise Exception("Debes ingresar nombre empresa")

                if User.objects.filter(username=username).exists():
                    raise Exception("Ese usuario ya existe")

                # =====================================
                # CREAR USUARIO
                # =====================================

                user = User.objects.create_user(
                    username=username,
                    password=password,
                    email=correo,
                )

                # =====================================
                # CREAR EMPRESA
                # =====================================

                empresa = Empresa.objects.create(
                    usuario_propietario=user,
                    nombre=nombre_empresa,
                    correo=correo,
                    telefono=telefono,
                    ciudad=ciudad,
                    slogan=slogan,
                    descripcion=descripcion,
                    plantilla=plantilla,
                    color_primario="#0f172a",
                    color_secundario="#2563eb",
                )

                # =====================================
                # CREAR ESTRUCTURA AUTOMÁTICA
                # =====================================

                empresa.crear_estructura_inicial()

                # =====================================
                # LOGIN AUTOMÁTICO
                # =====================================

                login(request, user)

                messages.success(
                    request,
                    "Empresa creada correctamente",
                )

                return redirect("documentos:dashboard")

        except Exception as e:

            import traceback

            print("\n" + "=" * 80)
            print("ERROR REGISTRO EMPRESA")
            traceback.print_exc()
            print("=" * 80 + "\n")

            messages.error(
                request,
                str(e),
            )

            return render(
                request,
                "registro.html",
            )

    # =====================================
    # GET
    # =====================================

    return render(
        request,
        "registro.html",
    )


# ======================================================
# DASHBOARD
# ======================================================


@login_required
def dashboard(request):

    perfil = get_perfil(request.user)
    empresa = perfil.empresa

    # ==========================================
    # CARPETAS
    # ==========================================

    if perfil.rol == "gerente":

        carpetas = Carpeta.objects.filter(
            empresa=empresa,
            padre=None,
        ).order_by("nombre")

    else:

        carpetas = Carpeta.objects.filter(
            empresa=empresa,
            padre=None,
            tipo=perfil.area,
        ).order_by("nombre")

    # ==========================================
    # DOCUMENTOS RAÍZ
    # ==========================================

    documentos = [
        d
        for d in Documento.objects.filter(
            empresa=empresa,
            carpeta=None,
        ).order_by("-fecha_creacion")
        if d.acceso_permitido(perfil)
    ]

    # ==========================================
    # SUBIR ARCHIVO
    # ==========================================

    if request.method == "POST":

        if not puede_editar(perfil):
            raise PermissionDenied()

        archivo = request.FILES.get("archivo")

        titulo = request.POST.get(
            "titulo",
            "",
        ).strip()

        if not archivo:

            messages.error(
                request,
                "Debes seleccionar un archivo",
            )

            return redirect("documentos:dashboard")

        error = validar_archivo(archivo)

        if error:

            messages.error(
                request,
                error,
            )

            return redirect("documentos:dashboard")

        try:

            Documento.objects.create(
                titulo=titulo or archivo.name,
                archivo=archivo,
                empresa=empresa,
                subido_por=request.user,
            )

            messages.success(
                request,
                "Archivo subido correctamente",
            )

        except Exception:

            messages.error(
                request,
                "Error subiendo archivo",
            )

        return redirect("documentos:dashboard")

    return render(
        request,
        "dashboard.html",
        {
            "empresa": empresa,
            "perfil": perfil,
            "carpetas": carpetas,
            "documentos": documentos,
        },
    )


# ======================================================
# CARPETAS
# ======================================================


@login_required
@require_POST
def crear_carpeta(request):

    perfil = get_perfil(request.user)

    if not puede_editar(perfil):
        raise PermissionDenied()

    nombre = request.POST.get(
        "nombre",
        "",
    ).strip()

    if not nombre:

        messages.error(
            request,
            "Debes ingresar un nombre",
        )

        return redirect("documentos:dashboard")

    existe = Carpeta.objects.filter(
        empresa=perfil.empresa,
        padre=None,
        nombre__iexact=nombre,
    ).exists()

    if existe:

        messages.error(
            request,
            "Ya existe una carpeta con ese nombre",
        )

        return redirect("documentos:dashboard")

    Carpeta.objects.create(
        nombre=nombre,
        empresa=perfil.empresa,
        tipo=perfil.area,
        roles_permitidos=[perfil.rol],
    )

    messages.success(
        request,
        "Carpeta creada correctamente",
    )

    return redirect("documentos:dashboard")


@login_required
@require_POST
def crear_subcarpeta(request, carpeta_id):

    perfil = get_perfil(request.user)

    padre = get_object_or_404(
        Carpeta,
        id=carpeta_id,
        empresa=perfil.empresa,
    )

    if not padre.puede_crear(perfil):
        raise PermissionDenied()

    nombre = request.POST.get(
        "nombre",
        "",
    ).strip()

    if not nombre:

        messages.error(
            request,
            "Debes ingresar un nombre",
        )

        return redirect(
            "documentos:ver_carpeta",
            id=padre.id,
        )

    existe = Carpeta.objects.filter(
        empresa=perfil.empresa,
        padre=padre,
        nombre__iexact=nombre,
    ).exists()

    if existe:

        messages.error(
            request,
            "Ya existe una subcarpeta con ese nombre",
        )

        return redirect(
            "documentos:ver_carpeta",
            id=padre.id,
        )

    Carpeta.objects.create(
        nombre=nombre,
        empresa=perfil.empresa,
        padre=padre,
        tipo=padre.tipo,
        roles_permitidos=padre.roles_permitidos,
    )

    messages.success(
        request,
        "Subcarpeta creada correctamente",
    )

    return redirect(
        "documentos:ver_carpeta",
        id=padre.id,
    )


@login_required
def ver_carpeta(request, id):

    perfil = get_perfil(request.user)

    carpeta = get_object_or_404(
        Carpeta,
        id=id,
        empresa=perfil.empresa,
    )

    if not carpeta.puede_ver(perfil):
        raise PermissionDenied()

    subcarpetas = [
        s for s in carpeta.subcarpetas.all().order_by("nombre") if s.puede_ver(perfil)
    ]

    documentos = [
        d
        for d in carpeta.documentos.all().order_by("-fecha_creacion")
        if d.acceso_permitido(perfil)
    ]

    return render(
        request,
        "carpeta.html",
        {
            "carpeta": carpeta,
            "subcarpetas": subcarpetas,
            "documentos": documentos,
            "perfil": perfil,
            "puede_crear": carpeta.puede_crear(perfil),
            "puede_eliminar": carpeta.puede_eliminar(perfil),
        },
    )


@login_required
@require_POST
def eliminar_carpeta(request, id):

    perfil = get_perfil(request.user)

    carpeta = get_object_or_404(
        Carpeta,
        id=id,
        empresa=perfil.empresa,
    )

    if not carpeta.puede_eliminar(perfil):
        raise PermissionDenied()

    padre = carpeta.padre

    try:

        carpeta.delete()

        messages.success(
            request,
            "Carpeta eliminada correctamente",
        )

    except Exception:

        messages.error(
            request,
            "No se pudo eliminar la carpeta",
        )

    if padre:

        return redirect(
            "documentos:ver_carpeta",
            id=padre.id,
        )

    return redirect("documentos:dashboard")


# ======================================================
# DOCUMENTOS
# ======================================================


@login_required
@require_POST
def subir_archivo_carpeta(request, carpeta_id):

    perfil = get_perfil(request.user)

    carpeta = get_object_or_404(
        Carpeta,
        id=carpeta_id,
        empresa=perfil.empresa,
    )

    if not carpeta.puede_crear(perfil):
        raise PermissionDenied()

    archivo = request.FILES.get("archivo")

    if archivo:

        error = validar_archivo(archivo)

        if error:

            messages.error(
                request,
                error,
            )

        else:

            Documento.objects.create(
                titulo=request.POST.get("titulo") or archivo.name,
                archivo=archivo,
                carpeta=carpeta,
                empresa=perfil.empresa,
                subido_por=request.user,
            )

            messages.success(
                request,
                "Documento subido correctamente",
            )

    else:

        messages.error(
            request,
            "Debes seleccionar un archivo",
        )

    return redirect(
        "documentos:ver_carpeta",
        id=carpeta.id,
    )


@login_required
def ver_documento_seguro(request, id):

    perfil = get_perfil(request.user)

    doc = get_object_or_404(
        Documento,
        id=id,
        empresa=perfil.empresa,
    )

    if not doc.acceso_permitido(perfil):
        raise PermissionDenied()

    if not doc.archivo:
        raise Http404("Archivo no encontrado")

    return FileResponse(
        doc.archivo.open("rb"),
        as_attachment=False,
    )


@login_required
@require_POST
def eliminar_documento(request, id):

    perfil = get_perfil(request.user)

    if not es_gerente(perfil):
        raise PermissionDenied()

    doc = get_object_or_404(
        Documento,
        id=id,
        empresa=perfil.empresa,
    )

    carpeta_origen = doc.carpeta

    if doc.archivo:

        try:
            doc.archivo.delete(save=False)

        except Exception:
            pass

    doc.delete()

    messages.success(
        request,
        "Documento eliminado correctamente",
    )

    if carpeta_origen:

        return redirect(
            "documentos:ver_carpeta",
            id=carpeta_origen.id,
        )

    return redirect("documentos:dashboard")


# =====================================================
# USUARIOS
# =====================================================


@login_required
def lista_usuarios(request):

    perfil = get_perfil(request.user)

    if not es_gerente(perfil):
        raise PermissionDenied()

    usuarios = (
        Perfil.objects.filter(
            empresa=perfil.empresa,
        )
        .select_related("user")
        .order_by("user__username")
    )

    return render(
        request,
        "usuarios.html",
        {
            "usuarios": usuarios,
            "ROLES": Perfil.ROLES,
            "AREAS": Perfil.AREAS,
        },
    )


# =====================================================
# CREAR USUARIO
# =====================================================


@login_required
@require_POST
def crear_usuario(request):

    perfil = get_perfil(request.user)

    if not es_gerente(perfil):
        raise PermissionDenied()

    username = request.POST.get(
        "username",
        "",
    ).strip()

    password = request.POST.get(
        "password",
        "",
    ).strip()

    rol = request.POST.get(
        "rol",
        "consulta",
    ).strip()

    area = request.POST.get(
        "area",
        rol,
    ).strip()

    cargo = request.POST.get(
        "cargo",
        "",
    ).strip()

    # =====================================
    # VALIDAR ROL
    # =====================================

    roles_validos = [r[0] for r in Perfil.ROLES]

    if rol not in roles_validos:

        messages.error(
            request,
            "Rol inválido",
        )

        return redirect("documentos:lista_usuarios")

    # =====================================
    # VALIDAR AREA
    # =====================================

    areas_validas = [a[0] for a in Perfil.AREAS]

    if area not in areas_validas:

        messages.error(
            request,
            "Área inválida",
        )

        return redirect("documentos:lista_usuarios")

    # =====================================
    # VALIDACIONES
    # =====================================

    if not username:

        messages.error(
            request,
            "Usuario obligatorio",
        )

        return redirect("documentos:lista_usuarios")

    if len(username) < 3:

        messages.error(
            request,
            "Usuario demasiado corto",
        )

        return redirect("documentos:lista_usuarios")

    if not password:

        messages.error(
            request,
            "Contraseña obligatoria",
        )

        return redirect("documentos:lista_usuarios")

    if len(password) < 6:

        messages.error(
            request,
            "La contraseña debe tener mínimo 6 caracteres",
        )

        return redirect("documentos:lista_usuarios")

    if User.objects.filter(username=username).exists():

        messages.error(
            request,
            "Usuario ya existe",
        )

        return redirect("documentos:lista_usuarios")

    try:

        with transaction.atomic():

            user = User.objects.create_user(
                username=username,
                password=password,
            )

            Perfil.objects.create(
                user=user,
                empresa=perfil.empresa,
                rol=rol,
                area=area,
                cargo=cargo,
            )

            # ==================================
            # ASEGURAR CARPETA CONTABILIDAD
            # ==================================

            if rol in ["contador", "gerente"]:

                contabilidad, _ = Carpeta.objects.get_or_create(
                    empresa=perfil.empresa,
                    nombre="Contabilidad",
                    padre=None,
                    defaults={
                        "tipo": "contador",
                        "roles_permitidos": [
                            "gerente",
                            "contador",
                        ],
                    },
                )

                for sub in [
                    "Facturas",
                    "Impuestos",
                    "Balances",
                    "Nomina",
                ]:

                    Carpeta.objects.get_or_create(
                        empresa=perfil.empresa,
                        padre=contabilidad,
                        nombre=sub,
                    )

        messages.success(
            request,
            "Usuario creado correctamente",
        )

    except Exception as e:

        messages.error(
            request,
            f"Error creando usuario: {str(e)}",
        )

    return redirect("documentos:lista_usuarios")


# =====================================================
# EDITAR USUARIO
# =====================================================


@login_required
@require_POST
def editar_usuario(request, id):

    perfil = get_perfil(request.user)

    if not es_gerente(perfil):
        raise PermissionDenied()

    usuario = get_object_or_404(
        Perfil,
        id=id,
        empresa=perfil.empresa,
    )

    nuevo_rol = request.POST.get(
        "rol",
        usuario.rol,
    ).strip()

    nueva_area = request.POST.get(
        "area",
        usuario.area,
    ).strip()

    nuevo_cargo = request.POST.get(
        "cargo",
        usuario.cargo,
    ).strip()

    roles_validos = [r[0] for r in Perfil.ROLES]
    areas_validas = [a[0] for a in Perfil.AREAS]

    if nuevo_rol not in roles_validos:

        messages.error(
            request,
            "Rol inválido",
        )

        return redirect("documentos:lista_usuarios")

    if nueva_area not in areas_validas:

        messages.error(
            request,
            "Área inválida",
        )

        return redirect("documentos:lista_usuarios")

    # =====================================
    # NO DEJAR LA EMPRESA SIN GERENTE
    # =====================================

    if usuario.rol == "gerente" and nuevo_rol != "gerente":

        gerentes = Perfil.objects.filter(
            empresa=perfil.empresa,
            rol="gerente",
            activo=True,
        ).count()

        if gerentes <= 1:

            messages.error(
                request,
                "Debe existir al menos un gerente activo",
            )

            return redirect("documentos:lista_usuarios")

    usuario.rol = nuevo_rol
    usuario.area = nueva_area
    usuario.cargo = nuevo_cargo

    usuario.activo = request.POST.get("activo") == "on"

    nueva_pass = request.POST.get(
        "password",
        "",
    ).strip()

    if nueva_pass:

        if len(nueva_pass) < 6:

            messages.error(
                request,
                "La nueva contraseña debe tener mínimo 6 caracteres",
            )

            return redirect("documentos:lista_usuarios")

        usuario.user.set_password(nueva_pass)
        usuario.user.save()

    usuario.save()

    messages.success(
        request,
        "Usuario actualizado correctamente",
    )

    return redirect("documentos:lista_usuarios")


# =====================================================
# ELIMINAR USUARIO
# =====================================================


@login_required
@require_POST
def eliminar_usuario(request, id):

    perfil = get_perfil(request.user)

    if not es_gerente(perfil):
        raise PermissionDenied()

    usuario = get_object_or_404(
        Perfil,
        id=id,
        empresa=perfil.empresa,
    )

    # =====================================
    # NO ELIMINARSE A SI MISMO
    # =====================================

    if usuario.user == request.user:

        messages.error(
            request,
            "No puedes eliminar tu propio usuario",
        )

        return redirect("documentos:lista_usuarios")

    # =====================================
    # NO ELIMINAR EL ULTIMO GERENTE
    # =====================================

    if usuario.rol == "gerente":

        gerentes = Perfil.objects.filter(
            empresa=perfil.empresa,
            rol="gerente",
            activo=True,
        ).count()

        if gerentes <= 1:

            messages.error(
                request,
                "Debe existir al menos un gerente activo",
            )

            return redirect("documentos:lista_usuarios")

    username = usuario.user.username

    usuario.user.delete()

    messages.success(
        request,
        f"Usuario {username} eliminado correctamente",
    )

    return redirect("documentos:lista_usuarios")


# =====================================================
# PERFIL USUARIO
# =====================================================


@login_required
def mi_perfil(request):

    perfil = get_perfil(request.user)

    return render(
        request,
        "documentos/mi_perfil.html",
        {
            "perfil": perfil,
            "empresa": perfil.empresa,
        },
    )


# =====================================================
# ACTUALIZAR PERFIL
# =====================================================

from django.contrib.auth import update_session_auth_hash
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from datetime import datetime


@login_required
@require_POST
def actualizar_perfil(request):

    perfil = get_perfil(request.user)

    # =====================================
    # DATOS USER
    # =====================================

    first_name = request.POST.get(
        "first_name",
        "",
    ).strip()

    last_name = request.POST.get(
        "last_name",
        "",
    ).strip()

    email = request.POST.get(
        "email",
        "",
    ).strip()

    if email:

        try:
            validate_email(email)

        except ValidationError:

            messages.error(
                request,
                "Correo electrónico inválido",
            )

            return redirect("documentos:mi_perfil")

    request.user.first_name = first_name
    request.user.last_name = last_name
    request.user.email = email

    request.user.save()

    # =====================================
    # DATOS PERFIL
    # =====================================

    perfil.cargo = request.POST.get(
        "cargo",
        perfil.cargo,
    ).strip()

    perfil.telefono = request.POST.get(
        "telefono",
        perfil.telefono,
    ).strip()

    perfil.bio = request.POST.get(
        "bio",
        perfil.bio,
    ).strip()

    fecha_ingreso = request.POST.get(
        "fecha_ingreso",
        "",
    ).strip()

    if fecha_ingreso:

        try:

            perfil.fecha_ingreso = datetime.strptime(
                fecha_ingreso,
                "%Y-%m-%d",
            ).date()

        except ValueError:

            messages.error(
                request,
                "Fecha inválida",
            )

            return redirect("documentos:mi_perfil")

    # =====================================
    # FOTO PERFIL
    # =====================================

    foto = request.FILES.get("foto")

    if foto:

        extensiones_imagen = [
            ".jpg",
            ".jpeg",
            ".png",
        ]

        ext = os.path.splitext(foto.name)[1].lower()

        if ext not in extensiones_imagen:

            messages.error(
                request,
                "La foto debe ser JPG o PNG",
            )

            return redirect("documentos:mi_perfil")

        if foto.size > MAX_SIZE:

            messages.error(
                request,
                "La foto supera el tamaño permitido",
            )

            return redirect("documentos:mi_perfil")

        if perfil.foto:

            try:
                perfil.foto.delete(save=False)

            except Exception:
                pass

        perfil.foto = foto

    # =====================================
    # GUARDAR
    # =====================================

    perfil.save()

    messages.success(
        request,
        "Perfil actualizado correctamente",
    )

    return redirect("documentos:mi_perfil")


# =====================================================
# CAMBIAR PASSWORD
# =====================================================


@login_required
@require_POST
def cambiar_password(request):

    perfil = get_perfil(request.user)

    actual = request.POST.get(
        "password_actual",
        "",
    ).strip()

    nueva = request.POST.get(
        "password_nueva",
        "",
    ).strip()

    confirmar = request.POST.get(
        "password_confirmar",
        "",
    ).strip()

    # =====================================
    # VALIDAR PASSWORD ACTUAL
    # =====================================

    if not request.user.check_password(actual):

        messages.error(
            request,
            "La contraseña actual es incorrecta",
        )

        return redirect("documentos:mi_perfil")

    # =====================================
    # VALIDAR LONGITUD
    # =====================================

    if len(nueva) < 6:

        messages.error(
            request,
            "La nueva contraseña debe tener mínimo 6 caracteres",
        )

        return redirect("documentos:mi_perfil")

    # =====================================
    # VALIDAR CONFIRMACION
    # =====================================

    if nueva != confirmar:

        messages.error(
            request,
            "Las contraseñas no coinciden",
        )

        return redirect("documentos:mi_perfil")

    # =====================================
    # EVITAR MISMA PASSWORD
    # =====================================

    if actual == nueva:

        messages.error(
            request,
            "La nueva contraseña debe ser diferente",
        )

        return redirect("documentos:mi_perfil")

    # =====================================
    # CAMBIAR PASSWORD
    # =====================================

    request.user.set_password(nueva)
    request.user.save()

    # =====================================
    # MANTENER SESION
    # =====================================

    update_session_auth_hash(
        request,
        request.user,
    )

    messages.success(
        request,
        "Contraseña actualizada correctamente",
    )

    return redirect("documentos:mi_perfil")


# =====================================================
# CONFIGURACION
# =====================================================


@login_required
def configuracion(request):

    perfil = get_perfil(request.user)

    return render(
        request,
        "configuracion.html",
        {
            "perfil": perfil,
            "empresa": perfil.empresa,
        },
    )


# =====================================================
# PERFIL PUBLICO EMPRESA
# =====================================================


def perfil_publico_empresa(request, slug):

    empresa = get_object_or_404(
        Empresa,
        slug=slug,
        activa_publica=True,
    )

    servicios = Servicio.objects.filter(
        empresa=empresa,
        activo=True,
    ).order_by("orden")

    proyectos = Portafolio.objects.filter(
        empresa=empresa,
    ).order_by("orden")

    testimonios = Testimonio.objects.filter(
        empresa=empresa,
        destacado=True,
    )

    return render(
        request,
        "perfil_publico.html",
        {
            "empresa": empresa,
            "servicios": servicios,
            "proyectos": proyectos,
            "testimonios": testimonios,
        },
    )


# =====================================================
# PANEL PUBLICIDAD
# =====================================================


@login_required
def panel_publicidad(request):

    perfil = get_perfil(request.user)

    if perfil.rol not in ["gerente", "marketing"]:
        raise PermissionDenied()

    empresa = perfil.empresa

    servicios = Servicio.objects.filter(empresa=empresa).order_by("orden")

    portafolios = Portafolio.objects.filter(empresa=empresa).order_by("orden")

    testimonios = Testimonio.objects.filter(empresa=empresa)

    return render(
        request,
        "panel_publicidad.html",
        {
            "empresa": empresa,
            "servicios": servicios,
            "portafolios": portafolios,
            "testimonios": testimonios,
        },
    )


# =====================================================
# EDITAR EMPRESA
# =====================================================


@login_required
@require_POST
def editar_empresa(request):

    perfil = get_perfil(request.user)

    if not es_gerente(perfil):
        raise PermissionDenied()

    empresa = perfil.empresa

    nombre = request.POST.get(
        "nombre",
        empresa.nombre,
    ).strip()

    if not nombre:

        messages.error(
            request,
            "El nombre de la empresa es obligatorio",
        )

        return redirect("documentos:panel_publicidad")

    empresa.nombre = nombre

    empresa.slogan = request.POST.get(
        "slogan",
        empresa.slogan or "",
    ).strip()

    empresa.descripcion = request.POST.get(
        "descripcion",
        empresa.descripcion or "",
    ).strip()

    empresa.mision = request.POST.get(
        "mision",
        empresa.mision or "",
    ).strip()

    empresa.vision = request.POST.get(
        "vision",
        empresa.vision or "",
    ).strip()

    empresa.telefono = request.POST.get(
        "telefono",
        empresa.telefono or "",
    ).strip()

    empresa.whatsapp = request.POST.get(
        "whatsapp",
        empresa.whatsapp or "",
    ).strip()

    empresa.correo = request.POST.get(
        "correo",
        empresa.correo or "",
    ).strip()

    empresa.direccion = request.POST.get(
        "direccion",
        empresa.direccion or "",
    ).strip()

    empresa.sitio_web = request.POST.get(
        "sitio_web",
        empresa.sitio_web or "",
    ).strip()

    empresa.facebook = request.POST.get(
        "facebook",
        empresa.facebook or "",
    ).strip()

    empresa.instagram = request.POST.get(
        "instagram",
        empresa.instagram or "",
    ).strip()

    empresa.linkedin = request.POST.get(
        "linkedin",
        empresa.linkedin or "",
    ).strip()

    empresa.youtube = request.POST.get(
        "youtube",
        empresa.youtube or "",
    ).strip()

    if request.FILES.get("logo"):
        empresa.logo = request.FILES["logo"]

    if request.FILES.get("portada"):
        empresa.portada = request.FILES["portada"]

    empresa.save()

    messages.success(
        request,
        "Perfil público actualizado correctamente",
    )

    return redirect("documentos:panel_publicidad")


# =====================================================
# SERVICIOS
# =====================================================


@login_required
@require_POST
def crear_servicio(request):

    perfil = get_perfil(request.user)

    if perfil.rol not in ["gerente", "marketing"]:
        raise PermissionDenied()

    empresa = perfil.empresa

    servicio_id = request.POST.get(
        "servicio_id",
        "",
    ).strip()

    if servicio_id:

        servicio = get_object_or_404(
            Servicio,
            id=servicio_id,
            empresa=empresa,
        )

    else:

        servicio = Servicio(
            empresa=empresa,
        )

    titulo = request.POST.get(
        "titulo",
        "",
    ).strip()

    if not titulo:

        messages.error(
            request,
            "El título es obligatorio",
        )

        return redirect("documentos:panel_publicidad")

    servicio.titulo = titulo

    servicio.descripcion = request.POST.get(
        "descripcion",
        "",
    ).strip()

    servicio.url_servicio = request.POST.get(
        "url_servicio",
        "",
    ).strip()

    imagen = request.FILES.get("imagen")

    if imagen:

        ext = os.path.splitext(imagen.name)[1].lower()

        if ext not in [".jpg", ".jpeg", ".png"]:

            messages.error(
                request,
                "Solo se permiten imágenes JPG o PNG",
            )

            return redirect("documentos:panel_publicidad")

        if imagen.size > MAX_SIZE:

            messages.error(
                request,
                "La imagen supera el tamaño permitido",
            )

            return redirect("documentos:panel_publicidad")

        servicio.imagen = imagen

    servicio.save()

    messages.success(
        request,
        "Servicio guardado correctamente",
    )

    return redirect("documentos:panel_publicidad")


@login_required
@require_POST
def eliminar_servicio(request, id):

    perfil = get_perfil(request.user)

    if perfil.rol not in ["gerente", "marketing"]:
        raise PermissionDenied()

    servicio = get_object_or_404(
        Servicio,
        id=id,
        empresa=perfil.empresa,
    )

    if servicio.imagen:

        try:
            servicio.imagen.delete(save=False)
        except Exception:
            pass

    servicio.delete()

    messages.success(
        request,
        "Servicio eliminado correctamente",
    )

    return redirect("documentos:panel_publicidad")


# =====================================================
# PORTAFOLIO
# =====================================================


@login_required
@require_POST
def crear_proyecto(request):

    perfil = get_perfil(request.user)

    if perfil.rol not in ["gerente", "marketing"]:
        raise PermissionDenied()

    empresa = perfil.empresa

    proyecto_id = request.POST.get(
        "proyecto_id",
        "",
    ).strip()

    if proyecto_id:

        proyecto = get_object_or_404(
            Portafolio,
            id=proyecto_id,
            empresa=empresa,
        )

    else:

        proyecto = Portafolio(
            empresa=empresa,
        )

    titulo = request.POST.get(
        "titulo",
        "",
    ).strip()

    if not titulo:

        messages.error(
            request,
            "El título es obligatorio",
        )

        return redirect("documentos:panel_publicidad")

    proyecto.titulo = titulo

    proyecto.descripcion = request.POST.get(
        "descripcion",
        "",
    ).strip()

    proyecto.tecnologia = request.POST.get(
        "tecnologia",
        "",
    ).strip()

    proyecto.cliente = request.POST.get(
        "cliente",
        "",
    ).strip()

    proyecto.url_proyecto = request.POST.get(
        "url_proyecto",
        "",
    ).strip()

    imagen = request.FILES.get("imagen")

    if imagen:

        ext = os.path.splitext(imagen.name)[1].lower()

        if ext not in [".jpg", ".jpeg", ".png"]:

            messages.error(
                request,
                "Solo se permiten imágenes JPG o PNG",
            )

            return redirect("documentos:panel_publicidad")

        if imagen.size > MAX_SIZE:

            messages.error(
                request,
                "La imagen supera el tamaño permitido",
            )

            return redirect("documentos:panel_publicidad")

        proyecto.imagen = imagen

    proyecto.save()

    messages.success(
        request,
        "Proyecto guardado correctamente",
    )

    return redirect("documentos:panel_publicidad")


@login_required
@require_POST
def editar_proyecto(request, id):

    perfil = get_perfil(request.user)

    if perfil.rol not in ["gerente", "marketing"]:
        raise PermissionDenied()

    proyecto = get_object_or_404(
        Portafolio,
        id=id,
        empresa=perfil.empresa,
    )

    return redirect("documentos:panel_publicidad")


@login_required
@require_POST
def eliminar_proyecto(request, id):

    perfil = get_perfil(request.user)

    if perfil.rol not in ["gerente", "marketing"]:
        raise PermissionDenied()

    proyecto = get_object_or_404(
        Portafolio,
        id=id,
        empresa=perfil.empresa,
    )

    if proyecto.imagen:

        try:
            proyecto.imagen.delete(save=False)
        except Exception:
            pass

    proyecto.delete()

    messages.success(
        request,
        "Proyecto eliminado correctamente",
    )

    return redirect("documentos:panel_publicidad")


# =====================================================
# TESTIMONIOS
# =====================================================


@login_required
@require_POST
def crear_testimonio(request):

    perfil = get_perfil(request.user)

    if perfil.rol not in ["gerente", "marketing"]:
        raise PermissionDenied()

    empresa = perfil.empresa

    testimonio_id = request.POST.get(
        "testimonio_id",
        "",
    ).strip()

    if testimonio_id:

        t = get_object_or_404(
            Testimonio,
            id=testimonio_id,
            empresa=empresa,
        )

    else:

        t = Testimonio(
            empresa=empresa,
        )

    t.nombre = request.POST.get(
        "nombre",
        "",
    ).strip()

    t.cargo = request.POST.get(
        "cargo",
        "",
    ).strip()

    t.comentario = request.POST.get(
        "comentario",
        "",
    ).strip()

    if not t.nombre:

        messages.error(
            request,
            "Nombre obligatorio",
        )

        return redirect("documentos:panel_publicidad")

    if not t.comentario:

        messages.error(
            request,
            "Comentario obligatorio",
        )

        return redirect("documentos:panel_publicidad")

    t.save()

    messages.success(
        request,
        "Testimonio guardado correctamente",
    )

    return redirect("documentos:panel_publicidad")


@login_required
@require_POST
def eliminar_testimonio(request, id):

    perfil = get_perfil(request.user)

    if perfil.rol not in ["gerente", "marketing"]:
        raise PermissionDenied()

    testimonio = get_object_or_404(
        Testimonio,
        id=id,
        empresa=perfil.empresa,
    )

    testimonio.delete()

    messages.success(
        request,
        "Testimonio eliminado correctamente",
    )

    return redirect("documentos:panel_publicidad")
