from django.db import models
from django.utils import timezone

class Libro(models.Model):
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=100, blank=True, null=True)
    codigo_barras = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.titulo

class Lector(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    codigo_qr = models.CharField(max_length=100, unique=True)

    # Esta es la línea que añadimos en el Paso 63
    es_activo = models.BooleanField(default=True) 

    # Esta es la línea que tenía el error de indentación
    # Debe estar al mismo nivel que 'nombre', 'apellido', etc.
    def __str__(self):
        estado = "Activo" if self.es_activo else "Inactivo"
        return f"{self.nombre} {self.apellido} ({estado})"

class Prestamo(models.Model):
    libro = models.ForeignKey(Libro, on_delete=models.PROTECT)
    lector = models.ForeignKey(Lector, on_delete=models.PROTECT)
    fecha_prestamo = models.DateTimeField(default=timezone.now)
    devuelto = models.BooleanField(default=False)
    fecha_devolucion = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        estado = "Devuelto" if self.devuelto else "Prestado"
        return f"{self.libro.titulo} prestado a {self.lector.nombre} ({estado})"