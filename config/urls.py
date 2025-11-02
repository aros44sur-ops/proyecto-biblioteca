from django.contrib import admin
from django.urls import path, include # Importante añadir 'include'

urlpatterns = [
    path('admin/', admin.site.urls),

    # Esta línea es la magia:
    # Cualquier URL que empiece con "prestamo/"
    # la manejará nuestro archivo 'prestamos.urls'.
    path('prestamo/', include('prestamos.urls')),
]