from django.urls import path
from . import views

app_name = "documentos"

urlpatterns = [
    # =====================================================
    # HOME
    # =====================================================
    path("", views.login_view, name="home"),
    # =====================================================
    # AUTENTICACIÓN
    # =====================================================
    path("login/", views.login_view, name="login"),
    path("registro/", views.registro, name="registro"),
    path("logout/", views.logout_view, name="logout"),
    # =====================================================
    # DASHBOARD
    # =====================================================
    path("dashboard/", views.dashboard, name="dashboard"),
    # =====================================================
    # PERFIL
    # =====================================================
    path("mi-perfil/", views.mi_perfil, name="mi_perfil"),
    path("actualizar-perfil/", views.actualizar_perfil, name="actualizar_perfil"),
    path("cambiar-password/", views.cambiar_password, name="cambiar_password"),
    # =====================================================
    # CONFIGURACIÓN
    # =====================================================
    path("configuracion/", views.configuracion, name="configuracion"),
    # =====================================================
    # CARPETAS
    # =====================================================
    path("carpeta/<int:id>/", views.ver_carpeta, name="ver_carpeta"),
    path("crear-carpeta/", views.crear_carpeta, name="crear_carpeta"),
    path(
        "carpeta/<int:carpeta_id>/crear-subcarpeta/",
        views.crear_subcarpeta,
        name="crear_subcarpeta",
    ),
    path(
        "eliminar-carpeta/<int:id>/",
        views.eliminar_carpeta,
        name="eliminar_carpeta",
    ),
    # =====================================================
    # DOCUMENTOS
    # =====================================================
    path(
        "subir/<int:carpeta_id>/",
        views.subir_archivo_carpeta,
        name="subir_archivo_carpeta",
    ),
    path(
        "ver-documento/<int:id>/",
        views.ver_documento_seguro,
        name="ver_documento_seguro",
    ),
    path(
        "eliminar-documento/<int:id>/",
        views.eliminar_documento,
        name="eliminar_documento",
    ),
    # =====================================================
    # USUARIOS
    # =====================================================
    path("usuarios/", views.lista_usuarios, name="lista_usuarios"),
    path("usuarios/crear/", views.crear_usuario, name="crear_usuario"),
    path(
        "usuarios/<int:id>/editar/",
        views.editar_usuario,
        name="editar_usuario",
    ),
    path(
        "usuarios/<int:id>/eliminar/",
        views.eliminar_usuario,
        name="eliminar_usuario",
    ),
    # =====================================================
    # EMPRESA PÚBLICA
    # =====================================================
    path(
        "empresa/<slug:slug>/",
        views.perfil_publico_empresa,
        name="perfil_publico_empresa",
    ),
    # =====================================================
    # PANEL EMPRESARIAL
    # =====================================================
    path(
        "mi-empresa/branding/",
        views.panel_publicidad,
        name="panel_publicidad",
    ),
    path(
        "mi-empresa/editar/",
        views.editar_empresa,
        name="editar_empresa",
    ),
    # =====================================================
    # SERVICIOS
    # =====================================================
    path(
        "publicidad/servicio/guardar/",
        views.crear_servicio,
        name="crear_servicio",
    ),
    path(
        "publicidad/servicio/<int:id>/eliminar/",
        views.eliminar_servicio,
        name="eliminar_servicio",
    ),
    # =====================================================
    # PORTAFOLIO / PROYECTOS
    # =====================================================
    path(
        "publicidad/proyecto/guardar/",
        views.crear_proyecto,
        name="crear_proyecto",
    ),
    path(
        "publicidad/proyecto/<int:id>/editar/",
        views.editar_proyecto,
        name="editar_proyecto",
    ),
    path(
        "publicidad/proyecto/<int:id>/eliminar/",
        views.eliminar_proyecto,
        name="eliminar_proyecto",
    ),
    # =====================================================
    # TESTIMONIOS
    # =====================================================
    path(
        "publicidad/testimonio/guardar/",
        views.crear_testimonio,
        name="crear_testimonio",
    ),
    path(
        "publicidad/testimonio/<int:id>/eliminar/",
        views.eliminar_testimonio,
        name="eliminar_testimonio",
    ),
]
