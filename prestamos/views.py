import json
from django.shortcuts import render
from django.http import JsonResponse
from .models import Libro, Lector, Prestamo
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages  # Para mostrar mensajes de éxito/error
from django.shortcuts import redirect # Para redirigir la página
import openpyxl                   # La librería que acabamos de instalar
def vista_prestamo(request):
    """
    Esta función (o 'vista') se encarga de recibir una solicitud web
    y devolver (renderizar) nuestra plantilla HTML.
    """
    return render(request, 'prestamos/prestamo.html')


# --- VISTA 2 (API): BUSCA UN ÍTEM ---

def buscar_item(request):
    """
    Esta vista de API recibe un código (desde JavaScript),
    busca en la base de datos y devuelve los detalles del ítem.
    """
    if request.method == 'POST':
        try:
            # Carga los datos enviados por JavaScript
            data = json.loads(request.body)
            codigo = data.get('codigo_escaneado')
            tipo = data.get('tipo_busqueda') # 'libro' o 'lector'

            if not codigo:
                return JsonResponse({'success': False, 'error': 'No se envió código'}, status=400)

            # Busca en la base de datos
            if tipo == 'libro':
                libro = Libro.objects.get(codigo_barras=codigo)
                # Si lo encuentra, devuelve los datos
                return JsonResponse({
                    'success': True,
                    'tipo': 'libro',
                    'info': {
                        'titulo': libro.titulo,
                        'autor': libro.autor,
                        'codigo': libro.codigo_barras
                    }
                })
            
            elif tipo == 'lector':
                lector = Lector.objects.get(codigo_qr=codigo)
                # Si lo encuentra, devuelve los datos
                return JsonResponse({
                    'success': True,
                    'tipo': 'lector',
                    'info': {
                        'nombre': f"{lector.nombre} {lector.apellido}",
                        'codigo': lector.codigo_qr
                    }
                })
            
            else:
                return JsonResponse({'success': False, 'error': 'Tipo de búsqueda no válido'}, status=400)

        except (Libro.DoesNotExist, Lector.DoesNotExist):
            # Si el código no existe en la base de datos
            return JsonResponse({'success': False, 'error': 'Ítem no encontrado'}, status=404)
        
        except Exception as e:
            # Para cualquier otro error
            return JsonResponse({'success': False, 'error': str(e)}, status=500)
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)


# --- VISTA 3 (API): CONFIRMA Y GUARDA EL PRÉSTAMO ---

def confirmar_prestamo(request):
    """
    Esta vista de API recibe los códigos del libro y el lector,
    y crea un nuevo registro de Prestamo en la base de datos.
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            codigo_libro = data.get('codigo_libro')
            codigo_lector = data.get('codigo_lector')

            if not codigo_libro or not codigo_lector:
                return JsonResponse({'success': False, 'error': 'Faltan datos'}, status=400)

            # 1. Busca los objetos reales en la base de datos
            libro_a_prestar = Libro.objects.get(codigo_barras=codigo_libro)
            lector_que_pide = Lector.objects.get(codigo_qr=codigo_lector)
            
            # 2. Verificamos si el libro ya está prestado (y no devuelto)
            if Prestamo.objects.filter(libro=libro_a_prestar, devuelto=False).exists():
               return JsonResponse({'success': False, 'error': 'Este libro ya está prestado'}, status=400)

            # 3. Crea el nuevo registro de Préstamo
            nuevo_prestamo = Prestamo.objects.create(
                libro=libro_a_prestar,
                lector=lector_que_pide
            )
            
            # 4. Responde con éxito
            return JsonResponse({
                'success': True,
                'mensaje': 'Préstamo registrado con éxito',
                'prestamo_id': nuevo_prestamo.id
            })

        except Libro.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Libro no encontrado'}, status=404)
        except Lector.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Lector no encontrado'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
@login_required(login_url='/admin/login/')
def vista_devolucion(request):
    """
    Esta vista muestra la página para devolver libros.
    Solo los usuarios que hayan iniciado sesión (como el admin) pueden verla.
    Si no has iniciado sesión, te redirige a la página de login del admin.
    """
    return render(request, 'prestamos/devolucion.html')
# --- VISTA 5 (API): PROCESA LA DEVOLUCIÓN DE UN LIBRO ---

@login_required # ¡Importante! Esta API también debe estar protegida
def procesar_devolucion(request):
    """
    Esta API busca el préstamo activo de un libro y lo marca como devuelto.
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            codigo_libro = data.get('codigo_libro')

            if not codigo_libro:
                return JsonResponse({'success': False, 'error': 'No se envió código de libro'}, status=400)

            # 1. Buscar el libro
            libro_a_devolver = Libro.objects.get(codigo_barras=codigo_libro)

            # 2. Buscar el préstamo ACTIVO (devuelto=False) de ese libro
            try:
                prestamo_activo = Prestamo.objects.get(
                    libro=libro_a_devolver, 
                    devuelto=False
                )
            except Prestamo.DoesNotExist:
                return JsonResponse({'success': False, 'error': 'Este libro no figura como prestado.'}, status=404)

            # 3. Marcar como devuelto
            prestamo_activo.devuelto = True
            prestamo_activo.fecha_devolucion = timezone.now()
            prestamo_activo.save() # Guarda los cambios en la BD

            return JsonResponse({
                'success': True,
                'mensaje': '¡Devolución registrada!',
                'info': {
                    'titulo': prestamo_activo.libro.titulo,
                    'lector': f"{prestamo_activo.lector.nombre} {prestamo_activo.lector.apellido}"
                }
            })

        except Libro.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Ese código de libro no existe'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)

    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
# --- VISTA 6: MUESTRA EL HISTORIAL DE PRÉSTAMOS (PROTEGIDA) ---

@login_required(login_url='/admin/login/')
def vista_historial(request):
    """
    Esta vista obtiene todos los préstamos de la base de datos
    y los muestra en una página de historial.
    """
    # 1. Obtiene todos los objetos Prestamo
    # 2. Los ordena por 'fecha_prestamo' (con un guion '-' al inicio para
    #    indicar que es en orden descendente, del más nuevo al más viejo)
    lista_prestamos = Prestamo.objects.all().order_by('-fecha_prestamo')

    # 3. Prepara el 'contexto' para enviar los datos a la plantilla
    contexto = {
        'prestamos': lista_prestamos
    }

    # 4. Renderiza la nueva plantilla 'historial.html' con esos datos
    return render(request, 'prestamos/historial.html', contexto)
# --- VISTA 7: MUESTRA EL PANEL DE CONTROL DEL ADMIN (PROTEGIDA) ---

# REEMPLAZA tu 'vista_panel_admin' anterior por esta:

# REEMPLAZA tu 'vista_panel_admin' anterior por esta:

@login_required(login_url='/admin/login/')
def vista_panel_admin(request):
    """
    Esta vista ahora hace TRES cosas:
    1. (GET) Muestra la página del panel de control.
    2. (POST) Procesa un archivo Excel de Libros.
    3. (POST) Procesa un archivo Excel de Lectores.
    """

    # --- Lógica para procesar un archivo (POST) ---
    if request.method == 'POST':

        # --- FORMULARIO DE LIBROS ---
        if request.POST.get('form_type') == 'form_libros':
            archivo = request.FILES.get('archivo_excel_libros')
            if not archivo:
                messages.error(request, 'No se seleccionó ningún archivo para libros.')
                return redirect('pagina_panel_admin')

            try:
                wb = openpyxl.load_workbook(archivo)
                hoja = wb.active
                libros_creados = 0
                libros_omitidos = 0

                for fila in hoja.iter_rows(min_row=2, values_only=True):
                    titulo, autor, codigo_barras = (fila[0], fila[1], fila[2])

                    if not codigo_barras:
                        libros_omitidos += 1
                        continue

                    libro, creado = Libro.objects.get_or_create(
                        codigo_barras=str(codigo_barras),
                        defaults={'titulo': str(titulo), 'autor': str(autor)}
                    )
                    if creado: libros_creados += 1
                    else: libros_omitidos += 1

                messages.success(request, f'Carga de Libros: {libros_creados} creados, {libros_omitidos} omitidos.')
            except Exception as e:
                messages.error(request, f'Error al procesar archivo de Libros: {e}')

            return redirect('pagina_panel_admin')

        # --- FORMULARIO DE LECTORES ---
        elif request.POST.get('form_type') == 'form_lectores':
            archivo = request.FILES.get('archivo_excel_lectores')
            if not archivo:
                messages.error(request, 'No se seleccionó ningún archivo para lectores.')
                return redirect('pagina_panel_admin')

            try:
                wb = openpyxl.load_workbook(archivo)
                hoja = wb.active
                lectores_creados = 0
                lectores_omitidos = 0

                for fila in hoja.iter_rows(min_row=2, values_only=True):
                    nombre, apellido, codigo_qr = (fila[0], fila[1], fila[2])

                    if not codigo_qr:
                        lectores_omitidos += 1
                        continue

                    lector, creado = Lector.objects.get_or_create(
                        codigo_qr=str(codigo_qr),
                        defaults={'nombre': str(nombre), 'apellido': str(apellido)}
                    )
                    if creado: lectores_creados += 1
                    else: lectores_omitidos += 1

                messages.success(request, f'Carga de Lectores: {lectores_creados} creados, {lectores_omitidos} omitidos.')
            except Exception as e:
                messages.error(request, f'Error al procesar archivo de Lectores: {e}')

            return redirect('pagina_panel_admin')

    # --- Lógica para mostrar la página (GET) ---
    contexto = {} 
    return render(request, 'prestamos/panel_admin.html', contexto)
# --- VISTA 8: MUESTRA LA PÁGINA DE GESTIÓN DE LECTORES (PROTEGIDA) ---

@login_required(login_url='/admin/login/')
def vista_gestion_lectores(request):
    """
    Esta vista obtiene todos los lectores y los envía
    a una plantilla para gestionarlos (activar/desactivar).
    """
    # Obtenemos todos los lectores, ordenados por apellido
    lista_lectores = Lector.objects.all().order_by('apellido', 'nombre')

    contexto = {
        'lectores': lista_lectores
    }
    return render(request, 'prestamos/gestion_lectores.html', contexto)
# --- VISTA 9 (API): CAMBIA EL ESTADO (ACTIVO/INACTIVO) DE UN LECTOR ---

@login_required(login_url='/admin/login/')
def api_toggle_lector(request):
    """
    Esta API busca un lector por su ID y cambia
    su estado 'es_activo' (de True a False o viceversa).
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            lector_id = data.get('id')

            if not lector_id:
                return JsonResponse({'success': False, 'error': 'No se envió ID de lector'}, status=400)

            # Busca al lector por su ID
            lector = Lector.objects.get(id=lector_id)

            # Cambia el estado (si era True, lo pone False; si era False, lo pone True)
            lector.es_activo = not lector.es_activo
            lector.save() # Guarda el cambio

            return JsonResponse({
                'success': True,
                'nuevo_estado': lector.es_activo
            })

        except Lector.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Lector no encontrado'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)

    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)