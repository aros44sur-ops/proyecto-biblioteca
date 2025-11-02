# prestamos/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # --- Página Pública ---
    path('', views.vista_prestamo, name='pagina_prestamo'),

    # --- Páginas de Admin (Protegidas) ---
    path('panel/', views.vista_panel_admin, name='pagina_panel_admin'),
    path('devolucion/', views.vista_devolucion, name='pagina_devolucion'),
    path('historial/', views.vista_historial, name='pagina_historial'),
    path('gestion-lectores/', views.vista_gestion_lectores, name='pagina_gestion_lectores'),

    # --- URLs de la API ---
    path('api/buscar/', views.buscar_item, name='api_buscar'),
    path('api/confirmar/', views.confirmar_prestamo, name='api_confirmar'),
    path('api/devolver/', views.procesar_devolucion, name='api_devolver'),

    # --- AÑADE ESTA LÍNEA ---
    path('api/toggle-lector/', views.api_toggle_lector, name='api_toggle_lector'),
]