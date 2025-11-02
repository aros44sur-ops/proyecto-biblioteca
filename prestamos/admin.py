from django.contrib import admin
from .models import Libro, Lector  # 1. Importa tus modelos

# 2. Registra los modelos para que aparezcan en el admin
admin.site.register(Libro)
admin.site.register(Lector)