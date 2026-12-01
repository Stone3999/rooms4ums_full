# -*- coding: utf-8 -*-
"""Genera el Formato de Avances final de ROOMS4UMS a partir de la plantilla.

Uso:
    python -X utf8 generar_documento.py

Produce documentación/mobile/FORMATO_AVANCES_ROOMS4UMS.docx conservando los
estilos, el encabezado y el pie de la plantilla Formato_Avances.docx.
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
PLANTILLA = ROOT / "Formato_Avances.docx"
SALIDA = Path(__file__).resolve().parent / "FORMATO_AVANCES_ROOMS4UMS.docx"
ASSETS = Path(__file__).resolve().parent / "assets"

INK = "19324A"
BLUE = "2D6784"
GRAY = "5A6B7B"
LIGHT = "F6F8FA"
WARM = "FFF3E0"

doc = Document(str(PLANTILLA))

# --- Vaciar el cuerpo conservando la última sección (encabezado/pie/estilos) ---
body = doc.element.body
for child in list(body):
    if child.tag == qn("w:sectPr"):
        continue
    body.remove(child)

# ---------------------------------------------------------------------------
# Utilidades de formato
# ---------------------------------------------------------------------------


def _shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def _cell_margins(cell, top=50, start=90, bottom=50, end=90):
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        el = OxmlElement(f"w:{tag}")
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tc_pr.append(mar)


def _rich(paragraph, text, size=None, color=None, bold=False, italic=False, font=None):
    """Agrega texto con marcas **negritas** a un párrafo."""
    for part in re.split(r"(\*\*.*?\*\*)", text):
        if not part:
            continue
        is_bold = part.startswith("**") and part.endswith("**")
        run = paragraph.add_run(part[2:-2] if is_bold else part)
        run.bold = bold or is_bold
        run.italic = italic
        if size:
            run.font.size = Pt(size)
        if color:
            run.font.color.rgb = RGBColor.from_string(color)
        if font:
            run.font.name = font


def h1(text):
    doc.add_heading(text, level=1)


def h2(text):
    doc.add_heading(text, level=2)


def p(text="", size=None, italic=False, color=None, align=None, after=6, keep=False):
    par = doc.add_paragraph()
    if align == "center":
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(after)
    if keep:
        par.paragraph_format.keep_with_next = True
    if text:
        _rich(par, text, size=size, italic=italic, color=color)
    return par


def lead(label, text, size=None):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(6)
    _rich(par, label, bold=True, size=size)
    _rich(par, text, size=size)
    return par


def bullets(items, style="List Bullet"):
    for item in items:
        par = doc.add_paragraph(style=style)
        par.paragraph_format.space_after = Pt(2)
        _rich(par, item)


def steps(items):
    for i, item in enumerate(items, 1):
        par = doc.add_paragraph()
        par.paragraph_format.left_indent = Inches(0.3)
        par.paragraph_format.first_line_indent = Inches(-0.3)
        par.paragraph_format.space_after = Pt(3)
        _rich(par, f"**{i}.** {item}")


def table(rows, widths=None, font_size=8.8, header=True):
    cols = len(rows[0])
    t = doc.add_table(rows=0, cols=cols)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False

    tbl_pr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    if widths:
        total = sum(widths)
        widths = [w * 6.65 / total for w in widths]

    for r_idx, row in enumerate(rows):
        tr = t.add_row()
        tr.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        for c_idx, value in enumerate(row):
            cell = tr.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _cell_margins(cell)
            if widths:
                cell.width = Inches(widths[c_idx])
            par = cell.paragraphs[0]
            par.paragraph_format.space_after = Pt(1)
            par.paragraph_format.space_before = Pt(1)
            par.paragraph_format.line_spacing = 1.0
            if header and r_idx == 0:
                _shade(cell, INK)
                _rich(par, str(value), size=font_size, color="FFFFFF", bold=True)
            else:
                if r_idx % 2 == 0:
                    _shade(cell, LIGHT)
                _rich(par, str(value), size=font_size)
        if r_idx == 0 and header:
            tr_pr = tr._tr.get_or_add_trPr()
            th = OxmlElement("w:tblHeader")
            th.set(qn("w:val"), "true")
            tr_pr.append(th)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def caption(label, text):
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(2)
    par.paragraph_format.space_after = Pt(8)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _rich(par, label, size=9, color=BLUE, bold=True)
    _rich(par, " " + text, size=9, color=GRAY)
    return par


def box(code, desc, fill=LIGHT, accent=BLUE):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    cell = t.cell(0, 0)
    cell.width = Inches(6.65)
    _cell_margins(cell, top=100, start=140, bottom=100, end=140)
    _shade(cell, fill)
    first = cell.paragraphs[0]
    first.paragraph_format.space_after = Pt(2)
    _rich(first, code, size=9.2, bold=True, color=accent)
    second = cell.add_paragraph()
    second.paragraph_format.space_after = Pt(0)
    _rich(second, desc, size=9)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def evidence(code, desc):
    return box(code, desc)


def note(text, title="Nota"):
    return box(title, text, fill=WARM, accent="B45F06")


def code_block(text):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    t.autofit = False
    cell = t.cell(0, 0)
    cell.width = Inches(6.65)
    _shade(cell, "F2F4F7")
    _cell_margins(cell, top=90, start=120, bottom=90, end=120)
    first = True
    for line in text.strip("\n").split("\n"):
        par = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        run = par.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(8.2)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def figure(filename, width=6.4):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(2)
    par.add_run().add_picture(str(ASSETS / filename), width=Inches(width))


def placeholders(items):
    """Cajas grises para capturas que se toman en el dispositivo."""
    t = doc.add_table(rows=1, cols=len(items))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    row = t.rows[0]
    row.height = Inches(1.45)
    row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    for cell, label in zip(row.cells, items):
        cell.width = Inches(6.65 / len(items))
        _shade(cell, "ECEFF3")
        _cell_margins(cell, top=60, start=60, bottom=60, end=60)
        par = cell.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_before = Pt(14)
        _rich(par, "CAPTURA PENDIENTE", size=7.5, color="8A97A5", bold=True)
        par2 = cell.add_paragraph()
        par2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _rich(par2, label, size=8, color="66727F")
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def front(text, size=11, bold=False, color=None, italic=False, before=0, after=0):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_before = Pt(before)
    par.paragraph_format.space_after = Pt(after)
    _rich(par, text, size=size, bold=bold, color=color, italic=italic)
    return par


# ---------------------------------------------------------------------------
# Portada
# ---------------------------------------------------------------------------
for _ in range(2):
    front("", size=10, after=10)
front("UNIVERSIDAD TECNOLÓGICA DE QUERÉTARO", size=15, bold=True, color=INK, after=2)
front("Comprehensive Mobile Development  ·  10.º cuatrimestre", size=11, color=BLUE, after=36)
front("FORMATO DE AVANCES", size=29, bold=True, color=INK, after=6)
front("Proyecto: ROOMS4UMS Mobile", size=19, bold=True, color=BLUE, after=4)
front("Aplicación Flutter integrada con backend NestJS, web PWA y wearable Wear OS",
      size=12, italic=True, color=GRAY, after=30)
front("Materia: Comprehensive Mobile Development", size=11, color=INK)
front("Alumno: David Eduardo Quiroz Rivera", size=11, color=INK)
front("Matrícula: 2023371160", size=11, color=INK)
front("Profesor: Gerardo Ramírez Villarreal", size=11, color=INK)
front("Grupo: IDGS16", size=11, color=INK)
front("Fecha: 30/11/2026", size=11, color=INK)
front("", size=10, after=16)
front("Documento construido a partir del repositorio ROOMS4UMS. Cada práctica indica qué está "
      "implementado y qué evidencia física falta; no se presentan como terminadas las pruebas que "
      "requieren un dispositivo emparejado o un entorno autorizado.",
      size=9, color=BLUE)
doc.add_page_break()

# ---------------------------------------------------------------------------
# Contenido
# ---------------------------------------------------------------------------
h1("Contenido")
contenido = [
    "1. Título del proyecto",
    "2. Resumen del curso anterior",
    "3. Justificación",
    "4. Selección de smart device",
    "5. Apartado para preguntas de temas",
    "   5.1 ¿Qué tipo de widget entre stateless y stateful es el más adecuado?",
    "   5.2 ¿Qué tipo de almacenamiento estructurado va a utilizar tu storage?",
    "   5.3 ¿Qué tipo de elementos complejos o de alto peso va a poder subir tu aplicación?",
    "6. División de entregables en 3 secciones",
    "7. Sección de prácticas de laboratorio aplicadas al proyecto",
    "   7.1 Práctica 1: Software de dispositivo y sistemas embebidos (Wear OS)",
    "   7.2 Práctica 2: Sensores y conexión IoT",
    "   7.3 Práctica 3: Consumo de una URL preasignada",
    "   7.4 Práctica 4: Almacenamiento estructurado",
    "   7.5 Práctica 5: Código seguro en aplicaciones móviles",
    "   7.6 Práctica 6: Interacción entre dispositivos",
    "   7.7 Práctica 7: Roles, atención de casos y archivos",
    "   7.8 Práctica 8: Pruebas de caja negra",
    "   7.9 Práctica 9: Base de datos compartida entre dispositivos",
    "   7.10 Práctica 10: Seguridad, autenticación y control de acceso",
    "   7.11 Práctica 11: Pruebas White Box",
    "   7.12 Práctica 12: Optimización, estrés y resiliencia",
    "   7.13 Prácticas 13 y 14: Automatización e integración continua",
    "8. Aplicación web progresiva (PWA)",
    "9. Seguridad y calidad del software",
    "10. Diseño y arquitectura de la solución",
    "11. Seguimiento del proyecto",
    "12. Integración con el dispositivo inteligente (reloj Wear OS)",
]
for item in contenido:
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(1)
    if item.startswith("   "):
        par.paragraph_format.left_indent = Inches(0.3)
        _rich(par, item.strip(), size=9.5, color=GRAY)
    else:
        _rich(par, item, size=10.5, bold=True, color=INK)
doc.add_page_break()

# ---------------------------------------------------------------------------
# 1. Título
# ---------------------------------------------------------------------------
h1("1. Título del proyecto")
p("**ROOMS4UMS Móvil**: cliente Flutter de la plataforma de foros ROOMS4UMS. Es la extensión móvil "
  "de la web Angular y del backend NestJS: comparte la misma API, las mismas bases de datos y las "
  "mismas cuentas de usuario. El ecosistema se completa con una aplicación para reloj Wear OS y con "
  "la web convertida en aplicación web progresiva (PWA).")
p("El proyecto no duplica el foro: lo lleva al teléfono y al reloj. Un post publicado desde la web "
  "aparece en el feed móvil, un comentario hecho en el móvil se ve en la web y una notificación puede "
  "abrir el post exacto en cualquiera de los dispositivos mediante una URL preasignada.")

# ---------------------------------------------------------------------------
# 2. Resumen del curso anterior
# ---------------------------------------------------------------------------
h1("2. Resumen del curso anterior")
p("ROOMS4UMS nació como una plataforma web de comunidades y foros con estética retro inspirada en "
  "Windows 95: puertas que representan salas, tipografía monoespaciada y una paleta naranja sobre "
  "negro. El curso anterior dejó funcionando la web y su API; esta entrega reutiliza esa base en "
  "lugar de crear un sistema aparte.")
table([
    ["Parte", "Tecnología", "Qué hacía al terminar el curso anterior"],
    ["Web", "Angular 19 con componentes standalone y signals", "Landing, salas, feed, posts, comentarios, populares, recientes, chat de voz, administración, cinco idiomas y temas por temporada."],
    ["API", "NestJS desplegado en Render con prefijo /api", "Autenticación JWT y WebAuthn, foro, salas, búsqueda unificada, administración de usuarios y roles, bitácora, notificaciones push."],
    ["Datos", "PostgreSQL (Supabase), MongoDB Atlas y Redis", "PostgreSQL para usuarios, roles, salas y auditoría; MongoDB para posts y comentarios; Redis para caché, búsqueda y sesiones de voz."],
    ["Archivos", "Supabase Storage", "Adjuntos de los posts: imágenes, PDF y ZIP."],
    ["Cuentas", "JWT + passkeys WebAuthn", "Inicio de sesión con contraseña o biometría, roles y bloqueo por intentos fallidos."],
], widths=[0.9, 2.3, 4.1])
p("La plataforma quedó funcional, pero solo podía usarse desde un navegador. No existía una "
  "aplicación móvil propia, no había acceso sin conexión y el reloj no participaba. Esa es la brecha "
  "que cubre ROOMS4UMS Móvil.")

# ---------------------------------------------------------------------------
# 3. Justificación
# ---------------------------------------------------------------------------
h1("3. Justificación")
p("Un foro se consulta en cualquier momento y desde cualquier lugar. Depender solo de la web limita "
  "la experiencia: la sesión no se conserva de forma natural, no hay acceso directo desde la pantalla "
  "de inicio, las notificaciones llegan solo si el navegador está abierto y no se aprovechan los "
  "sensores del dispositivo.")
p("La app Flutter lleva el foro al smartphone sin duplicar el backend. Hay una sola fuente de verdad: "
  "una sala creada en la web aparece en la app, un post publicado en el móvil aparece en la web y un "
  "usuario creado en cualquiera de los dos inicia sesión con la misma cuenta. La app guarda en SQLite "
  "solo contenido público del foro para seguir leyendo cuando la red falla, y mantiene el token de "
  "sesión separado, en SharedPreferences.")
p("El reloj Wear OS aporta dos cosas que el teléfono no puede dar solo: sensores que se llevan puestos "
  "(acelerómetro y giroscopio) y avisos que se sienten en la muñeca. La app del reloj mide el "
  "movimiento, envía telemetría al teléfono y recibe avisos y enlaces profundos para abrir la sala o "
  "el post exacto.")

# ---------------------------------------------------------------------------
# 4. Smart device
# ---------------------------------------------------------------------------
h1("4. Selección de smart device")
p("El dispositivo central es un smartphone Android (Android 14, API 34; probado en el emulador Pixel 7), "
  "porque es el único que cumple todo lo que necesita el foro: pantalla para leer y escribir, internet, "
  "almacenamiento local y cámara para adjuntar imágenes. Como dispositivo complementario se usa un "
  "reloj con Wear OS (Wear OS 5, API 34), que aporta sensores y avisos en la muñeca.")
table([
    ["Criterio", "Smartphone Android", "Reloj Wear OS", "Tableta"],
    ["Pantalla para leer y publicar", "Sí, 6.1 pulgadas", "Muy pequeña, 1.4 pulgadas", "Sí"],
    ["Internet", "Wi-Fi y datos móviles", "Wi-Fi, LTE y Bluetooth", "Wi-Fi"],
    ["Base de datos local", "SQLite nativa", "SharedPreferences y Data Layer", "SQLite nativa"],
    ["Sensores", "Acelerómetro, cámara, ubicación", "Acelerómetro, giroscopio, ritmo cardiaco", "Limitados"],
    ["Notificaciones", "Sí", "Sí, reflejadas desde el teléfono", "Sí"],
    ["Papel en ROOMS4UMS", "Dispositivo central: foro completo", "Complementario: telemetría y avisos", "No se usa"],
], widths=[2.0, 1.9, 2.0, 1.3])
p("La tableta se descarta porque no aporta nada que el smartphone no haga y complica el diseño de una "
  "interfaz pensada para el pulgar. El reloj no puede ser el dispositivo central por su pantalla, pero "
  "sí es el mejor para medir movimiento y avisar sin sacar el teléfono. La aplicación del reloj es "
  "independiente (standalone), se comunica con el teléfono por la Data Layer de Wear OS y usa la misma "
  "API cuando necesita datos del foro.")

# ---------------------------------------------------------------------------
# 5. Preguntas de temas
# ---------------------------------------------------------------------------
h1("5. Apartado para preguntas de temas")

h2("5.1 ¿Qué tipo de widget entre stateless y stateful es el más adecuado para mi proyecto?")
p("Ninguno de los dos por sí solo: el proyecto combina ambos y usa cada uno donde corresponde. La app "
  "tiene 13 widgets StatefulWidget y 13 StatelessWidget (conteo directo sobre lib/).")
bullets([
    "**StatefulWidget** para lo que cambia mientras el usuario interactúa: login y registro (cargando, "
    "error, mostrar contraseña), landing (verificación de sesión), home (carga de salas), sala (feed, "
    "paginación, composer con imágenes), detalle del post (comentarios y adjuntos), populares, panel "
    "del reloj, visor de imágenes y el armazón de navegación.",
    "**StatelessWidget** para piezas que solo dibujan datos: tarjetas de post, puertas de sala, "
    "formularios de autenticación, banners de error, chips de adjuntos, filas de comentarios y botones "
    "de la portada.",
])
p("Por qué: un widget stateless es más ligero y fácil de reutilizar porque Flutter lo vuelve a dibujar "
  "solo cuando cambian los datos que recibe; el stateful se reserva para lo que tiene estado propio "
  "(un formulario, una lista paginada, una selección). La sesión y el estado compartido no viven dentro "
  "de un widget: están en servicios estáticos (ApiService, LocalDatabase, DeepLinkService) que la "
  "interfaz consulta y actualiza con setState cuando corresponde.")

h2("5.2 ¿Qué tipo de almacenamiento estructurado va a utilizar tu storage?")
p("Se usa un modelo híbrido de tres niveles, porque cada tipo de dato tiene una necesidad distinta:")
bullets([
    "**Relacional (PostgreSQL/Supabase)** para usuarios, roles, permisos, salas y auditoría: son datos "
    "con integridad referencial y consultas por llave.",
    "**Documental (MongoDB Atlas)** para posts, comentarios y adjuntos: el contenido del foro crece en "
    "escritura, tiene campos variables (estado, prioridad, agente asignado) y se lee por sala y fecha.",
    "**Clave-valor (Redis)** para caché, búsqueda y sesiones de WebAuthn y voz.",
    "**SQLite local (sqflite)** en el teléfono para rooms_cache y posts_cache, con índices, llave "
    "foránea y caducidad. El token no se guarda ahí: vive en SharedPreferences para no exponerlo a "
    "consultas de la base.",
])
p("Por qué: el foro no es una sola tabla. Las cuentas y los permisos exigen integridad y relaciones; "
  "los posts exigen flexibilidad y velocidad de escritura; la caché exige respuestas inmediatas; y el "
  "teléfono necesita leer aunque no haya red. Se descarta un almacenamiento por vectores porque el "
  "proyecto no hace búsqueda semántica: la búsqueda se resuelve con MongoDB y Redis.")

h2("5.3 ¿Qué tipo de elementos complejos o de alto peso va a poder subir tu aplicación?")
p("Los elementos de alto peso son **imágenes** (JPEG, PNG y WebP) adjuntas a un post. La app móvil no "
  "sube audio, video ni documentos; la web sí admite PDF y ZIP en el mismo módulo de adjuntos.")
table([
    ["Aspecto", "Regla en ROOMS4UMS"],
    ["Formatos en móvil", "JPEG, PNG y WebP. Cualquier otro formato se rechaza antes de tocar la red."],
    ["Tamaño máximo", "3 MB por imagen y máximo 5 imágenes por publicación (coincide con FilesInterceptor('files', 5))."],
    ["Quién sube", "Cualquier usuario autenticado con permiso para publicar en la sala; el invitado solo lee."],
    ["Dónde se guardan", "Supabase Storage. MongoDB guarda la ruta interna (path), nunca una URL permanente."],
    ["Cómo se sirven", "El backend genera una URL firmada de 3600 s en cada lectura; si la firma falla, registra el aviso y degrada a URL pública."],
    ["En el teléfono", "Vista previa mientras se redacta y caché LRU de 12 imágenes / 5 MB para no re-descargar en cada aviso."],
], widths=[1.6, 5.0])
p("Por qué: las imágenes son lo que más pesa en un foro. Limitar formatos, tamaño y cantidad evita "
  "saturar la memoria del teléfono, gastar datos móviles y llenar el almacenamiento del servidor. "
  "Guardar solo la ruta y firmar la URL al leer evita que un enlace filtrado quede válido para siempre.")

# ---------------------------------------------------------------------------
# 6. Entregables
# ---------------------------------------------------------------------------
h1("6. División de entregables en 3 secciones")

h2("6.1 Primer parcial: acceso, salas y lectura")
bullets([
    "Proyecto Flutter con la identidad retro de ROOMS4UMS: naranja #FF8C00 sobre negro, bordes biselados y tipografía monoespaciada.",
    "Landing con verificación de sesión, inicio de sesión con JWT, registro con validación en tiempo real y acceso como invitado.",
    "Home con las salas como puertas, estado de cada sala (activa, mantenimiento, construcción) y feed por sala.",
    "Detalle del post con comentarios, adjuntos, populares y recientes.",
    "SQLite con rooms_cache y posts_cache, TTL y modo “sin conexión, mostrando caché local”.",
    "URLs preasignadas rooms4ums://home, popular, room/<slug> y post/<id>.",
])

h2("6.2 Segundo parcial: publicación, adjuntos y roles")
bullets([
    "Publicación de posts desde el móvil con título, contenido y hasta 5 imágenes.",
    "Subida real multipart/form-data en el campo files, con validación de formato y tamaño antes de enviar.",
    "Comentarios y actualización del feed tras publicar.",
    "Panel del reloj en la app: conversación teléfono ↔ Wear OS, contadores e historial.",
    "Roles y casos: estado PENDIENTE / EN_PROCESO / RESUELTO, prioridad, agente asignado y reasignación por administración.",
    "Idempotencia y control de versión para no duplicar posts ni pisar cambios.",
])

h2("6.3 Tercer parcial: Wear OS, PWA y entrega final")
bullets([
    "Aplicación Wear OS en Kotlin: servicio de telemetría con acelerómetro y giroscopio, Data Layer, chat real, avisos y deep links.",
    "Llamadas de voz en el móvil con WebRTC y servidores TURN, con controles de silenciar y colgar desde el reloj.",
    "Web Angular convertida en PWA instalable, con manifiesto, íconos y service worker.",
    "Endurecimiento de seguridad: URLs firmadas con caducidad, propiedad de posts, DTOs sin campos extra y bitácora.",
    "Pruebas automatizadas y CI en GitHub Actions para móvil, reloj, backend y web.",
    "Documento final, evidencias y presentación.",
])

# ---------------------------------------------------------------------------
# 7. Prácticas
# ---------------------------------------------------------------------------
h1("7. Sección de prácticas de laboratorio aplicadas al proyecto")
p("Cada práctica se aplicó a una parte real de ROOMS4UMS. La tabla resume el vínculo y el estado; "
  "las subsecciones explican qué se hizo, qué se probó y qué evidencia falta.")
table([
    ["Práctica", "Uso en ROOMS4UMS", "Estado"],
    ["1. Software de dispositivo", "Servicio de telemetría del reloj Wear OS con sensores y Data Layer.", "Implementado; falta prueba en reloj físico."],
    ["2. Sensores e IoT", "Acelerómetro y giroscopio del reloj como entrada; BLE entre teléfono y reloj.", "Implementado; falta par físico."],
    ["3. URL preasignada", "Deep links rooms4ums:// y URL de la API centralizada; adjuntos con URL firmada.", "Implementado y probado."],
    ["4. Almacenamiento estructurado", "SQLite con rooms_cache y posts_cache, índices y TTL.", "Implementado."],
    ["5. Código seguro", "Validadores, contraseña oculta, mensajes genéricos y límites de entrada.", "Implementado y probado."],
    ["6. Interacción entre dispositivos", "Chat de prueba teléfono ↔ reloj por Data Layer.", "Implementado; falta par físico."],
    ["7. Roles y archivos", "Admin, agente y usuarios; casos, asignación y adjuntos multipart.", "Implementado; falta demostración con 4 cuentas."],
    ["8. Caja negra", "Matriz de 12 requisitos observables.", "10 aprobados, 2 parciales."],
    ["9. Base compartida", "PostgreSQL + MongoDB + Redis; SQLite solo como caché.", "Arquitectura y concurrencia probadas; falta prueba cruzada manual."],
    ["10. Seguridad y acceso", "JWT, guards, propiedad, DTOs y URLs firmadas.", "5 controles con prueba automatizada; 5 verificados por configuración."],
    ["11. White Box", "Análisis estático, cobertura y auditoría de métodos críticos.", "Ejecutado; cobertura global 24.7 %."],
    ["12. Optimización y resiliencia", "Backoff, idempotencia, proyecciones y TTL.", "Implementado; medición de carga pendiente."],
    ["13 y 14. Automatización y CI", "34 pruebas Flutter, 29 backend, 12 web y 2 del reloj; 4 jobs en GitHub Actions.", "Configurado; primera corrida remota pendiente."],
], widths=[1.3, 3.3, 2.0])

h2("7.1 Práctica 1: Software de dispositivo y sistemas embebidos (Wear OS)")
lead("Aplicación en el proyecto (tercer parcial): ", "la app del reloj sigue la estructura de un "
     "firmware. `TelemetryService` es un servicio en primer plano que configura los sensores una sola "
     "vez (setup), recibe cada lectura del acelerómetro y del giroscopio (loop), calcula la magnitud "
     "del movimiento y publica telemetría en la Data Layer. `WearDataLayerListener` recibe los avisos "
     "del teléfono y `MainActivity` abre la pantalla correcta cuando llega un deep link.")
p("Es importante ser preciso: un reloj Wear OS no ejecuta firmware escrito por el alumno; el firmware "
  "lo firma el fabricante. Lo que se entrega es **software de dispositivo**: código que corre sobre "
  "hardware embebido real, accede a sensores físicos, se ejecuta en segundo plano con restricciones de "
  "memoria y energía y se comunica por radio con otro dispositivo.")
p("**Preguntas:**")
steps([
    "¿Qué es firmware? Es el software grabado en la memoria del dispositivo que controla su hardware. En el reloj, el firmware lo pone el fabricante; nuestra app es software de dispositivo que usa los sensores a través del sistema operativo.",
    "¿Qué diferencia hay entre un script convencional y uno de firmware? Un script corre sobre un sistema operativo, hace una tarea y termina. El software de dispositivo se queda activo, reacciona a los sensores y sigue funcionando aunque la pantalla se apague.",
    "¿Qué función tiene setup()? Se ejecuta una vez: en el reloj equivale a onCreate/onStartCommand del servicio, donde se obtienen SensorManager, acelerómetro y giroscopio y se registran los listeners.",
    "¿Qué función tiene loop()? Se repite sin fin: en el reloj es onSensorChanged, que se ejecuta con cada lectura (1 Hz) y decide qué hacer con ella.",
    "¿Qué hace digitalRead()? Lee el estado de una entrada. Aquí el equivalente es recibir x, y, z del SensorEvent y calcular su magnitud.",
    "¿Qué hace digitalWrite()? Pone una salida en alto o bajo. Aquí las salidas son publicar en la Data Layer, mostrar la notificación y vibrar.",
    "¿Qué significa INPUT_PULLUP? Es una entrada con un valor estable en reposo. En el reloj, el umbral ROTATION_THRESHOLD = 12.5 m/s² separa el reposo del movimiento y evita avisos por ruido del sensor.",
    "¿Por qué debe ejecutarse continuamente? Porque el reloj tiene que reaccionar a lo que ocurre en la muñeca; si el servicio terminara, dejaría de medir y de recibir avisos.",
    "¿Qué pasa si se configura mal un GPIO? Se leen valores falsos o se consume batería de más. En el reloj, pedir mal los permisos de Bluetooth o declarar un sensor que no existe deja el canal sin funcionar; por eso el acelerómetro es requisito y el ritmo cardiaco es opcional.",
    "¿Qué ventajas tiene una máquina de estados? Ordena el comportamiento (reposo, movimiento, aviso), evita bloqueos, facilita agregar estados y permite probar la lógica con señales simuladas, como hace WearLogicTest.",
])
evidence("Evidencia P1-1.", "Pruebas de la lógica del reloj (magnitud y umbral de rotación, serialización del mensaje) ejecutadas con gradlew test. Captura pendiente del servicio de telemetría en el emulador Wear OS.")

h2("7.2 Práctica 2: Sensores y conexión IoT")
p("La práctica original usa un sensor infrarrojo conectado a una placa. ROOMS4UMS no tiene hardware "
  "instalado en un local físico, así que la lectura del entorno se resolvió con los sensores que el "
  "usuario ya lleva puestos: acelerómetro y giroscopio del reloj. La “conexión IoT” es el enlace "
  "Bluetooth Low Energy entre el reloj y el teléfono, gestionado por la Data Layer de Wear OS.")
p("Flujo implementado: el reloj mide movimiento y envía telemetría al teléfono por DataClient "
  "(/rooms4ums/telemetry); el teléfono puede enviar un mensaje o un enlace al reloj por MessageClient "
  "(/rooms4ums/chat, /rooms4ums/link, /rooms4ums/open-room, /rooms4ums/post-created); el sistema "
  "refleja las notificaciones del teléfono en el reloj con imagen y vibración. No se inventó un sensor "
  "infrarrojo ni se simuló una placa: se adaptó el objetivo de la práctica al hardware disponible.")
note("La conversación teléfono ↔ reloj funciona en la interfaz y en las pruebas unitarias, pero la "
     "verificación del transporte BLE real requiere un teléfono Android y un reloj Wear OS emparejados. "
     "El emulador no reproduce el enlace físico.")

h2("7.3 Práctica 3: Consumo de una URL preasignada")
lead("Aplicación en el proyecto: ", "cada destino de la app tiene una URL estable y compartible, "
     "declarada en AndroidManifest.xml con un intent-filter VIEW/BROWSABLE para el esquema rooms4ums. "
     "La URL de la API vive en una sola constante (baseUrl en api_service.dart) y todas las peticiones "
     "anteponen el prefijo /api.")
code_block("""
rooms4ums://home                 ->  vuelve al inicio
rooms4ums://popular              ->  abre populares
rooms4ums://room/<slug>          ->  abre una sala
rooms4ums://post/<id>            ->  abre un post
rooms4ums://image/<postId>/<n>   ->  abre un adjunto (nonce t en cada apertura)
""")
p("Estas URLs viajan como payload de la notificación: al tocar el aviso en el teléfono o en el reloj, "
  "el sistema abre la app en la pantalla exacta. El detalle del post incluye un botón para generar y "
  "copiar el enlace, que es la operación inversa.")
p("**Preguntas:**")
steps([
    "¿Qué es una URL? La dirección única de un recurso en internet: protocolo, dominio, ruta y parámetros. En el proyecto, https://rooms4ums.onrender.com/api/rooms es la URL del listado de salas.",
    "¿Qué significa que sea preasignada? Que está definida de antemano y el usuario no la escribe. Los destinos de la app viven en el manifiesto y la URL de la API en api_service.dart.",
    "¿Qué protocolo usa la app? HTTPS (HTTP cifrado con TLS) y los métodos GET, POST, PATCH y DELETE según la operación.",
    "¿Qué formato tiene la información? JSON: objetos con data, total, título, contenido, autor, adjuntos, estado y prioridad.",
    "¿Qué función cumple JSON? Es un formato de texto ligero para intercambiar datos; la app lo convierte en mapas y listas que alimentan los widgets.",
    "¿Qué pasa si la URL no está disponible? La petición falla por timeout (30 s) o por error HTTP; ApiService reintenta dos veces con espera exponencial y luego muestra un mensaje claro.",
    "¿Por qué controlar los errores de conexión? Porque en móvil la red falla seguido. Sin control la app se queda cargando o se cierra; con control el usuario ve qué pasó y puede reintentar o leer la caché.",
    "¿Diferencia entre URL y API? La URL es la dirección de un recurso; la API es el conjunto de servicios, reglas y formatos que el servidor expone en varias URLs.",
    "¿Qué ventaja tiene separar la URL de la lógica? Cambiar de entorno (local, Render, otro dominio) toca un solo archivo y no la lógica de pantallas.",
    "¿Cómo se usa en una app real? Es lo que hace ROOMS4UMS: consume el foro real. La misma técnica sirve para inventarios, clima o cualquier app que muestre datos de un servidor.",
])
p("Un detalle que costó un defecto real: Dart interpreta rooms4ums://post/abc con “post” en el host, "
  "no en pathSegments; el parser anterior devolvía null. La prueba de ida y vuelta lo detectó y quedó "
  "corregido. Las URLs de imagen llevan un nonce para que la URL cambie en cada apertura.")
evidence("Evidencia P3-1.", "Pruebas de deep links: las cuatro rutas del manifiesto, formato https alterno, rutas desconocidas y generación/interpretación de la URL de un post (6 de 6).")

h2("7.4 Práctica 4: Almacenamiento estructurado")
lead("Aplicación en el proyecto: ", "la app usa SQLite mediante sqflite con un esquema declarado, "
     "índices y control de vigencia. Sustituye el almacenamiento clave-valor para el contenido del "
     "foro; el token de sesión se mantiene aparte en SharedPreferences.")
code_block("""
rooms_cache
  id TEXT PK, slug TEXT, name TEXT, description TEXT, icon TEXT,
  is_interactive INTEGER, fetched_at INTEGER

posts_cache
  id TEXT PK, room_id TEXT NULL, room_slug TEXT, title TEXT, content TEXT,
  author_name TEXT, image_url TEXT, comment_count INTEGER,
  view_count INTEGER, created_at TEXT, fetched_at INTEGER
  FOREIGN KEY (room_id) REFERENCES rooms_cache(id) ON DELETE CASCADE

idx_posts_room    (room_id, created_at DESC)
idx_posts_fetched (fetched_at)
""")
p("La versión 2 del esquema permite room_id NULL para los posts del feed global. La estrategia de "
  "lectura es **red primero, caché como respaldo**: se consulta la API, se guarda el resultado y, si "
  "la red falla, se lee la caché y se avisa en pantalla “SIN CONEXIÓN - MOSTRANDO CACHÉ LOCAL”. La "
  "caché de posts caduca a los 15 minutos y la de salas a las 6 horas; al arrancar se ejecuta "
  "purgeExpired() y, tras cada escritura, se podan los posts que ya no vienen del servidor para que "
  "un post eliminado en el backend no sobreviva en el teléfono.")
p("**Preguntas:**")
steps([
    "¿Qué es almacenamiento estructurado? Guardar los datos en tablas con columnas y tipos definidos, para consultarlos, filtrarlos y relacionarlos de forma ordenada.",
    "¿Diferencia con almacenamiento de texto? El estructurado separa cada dato en campos con tipo y permite consultas; el texto guarda todo en una cadena que hay que separar a mano.",
    "¿Qué es SQLite? Un motor relacional ligero que guarda todo en un archivo dentro del dispositivo, sin servidor; viene integrado en Android e iOS.",
    "¿Qué función cumple Room? Es la capa de Android que valida consultas al compilar y convierte filas en objetos. En Flutter se usa sqflite con el mismo propósito.",
    "¿Qué es una entidad? La clase o tabla que representa un registro; en el proyecto, PostCache y RoomCache con sus columnas.",
    "¿Qué función cumple un DAO? Reúne las operaciones sobre la tabla (insertar, consultar, actualizar, borrar) para que la interfaz no escriba SQL directamente. En el proyecto es LocalDatabase.",
    "¿Qué significa CRUD? Create, Read, Update y Delete: crear, leer, actualizar y eliminar.",
    "¿Diferencia entre INSERT, SELECT, UPDATE y DELETE? INSERT agrega, SELECT consulta, UPDATE modifica y DELETE borra.",
    "¿Qué pasa con los datos al cerrar la app? Permanecen en el archivo SQLite; solo se pierden si se desinstala la app o se borran sus datos.",
    "¿Qué ventajas tiene una base local? Funciona sin internet, responde rápido, ahorra datos y conserva información entre sesiones. La caché de ROOMS4UMS permite seguir leyendo el foro cuando Render tarda o la red falla.",
])
evidence("Evidencia P4-1.", "Esquema SQLite v2 con índices y TTL. Captura pendiente de la app mostrando el aviso de caché local con el servidor apagado.")

h2("7.5 Práctica 5: Código seguro en aplicaciones móviles")
p("La práctica pide una app “AccesoSeguro” en Kotlin. Se aplicó al inicio de sesión y al registro "
  "reales de ROOMS4UMS, escritos en Flutter, con los mismos requisitos.")
table([
    ["Requisito de la práctica", "Cómo se cumple en ROOMS4UMS"],
    ["Campos de usuario y contraseña", "login_screen.dart y register_screen.dart, con usuario o correo y contraseña."],
    ["Campos obligatorios", "SecurityValidators.validateIdentifier y validatePassword rechazan vacío y solo espacios."],
    ["Longitud máxima", "Usuario 32, identificador 64, correo 100, contraseña 64, título 120, mensaje 500; el campo se corta con maxLength."],
    ["Contraseña oculta", "obscureText con botón para mostrarla; sin autocorrección ni sugerencias."],
    ["Mensajes genéricos", "sanitizeAuthError convierte 401/403 en “Credenciales inválidas o acceso no autorizado” y 5xx en un mensaje de servicio no disponible."],
    ["Sin datos sensibles en consola", "No se imprimen tokens, contraseñas ni respuestas de autenticación; los servicios registran solo rutas y errores no sensibles."],
    ["Acceso con datos válidos", "Login real contra la API; el JWT se guarda y se restaura al abrir la app."],
    ["Usuario de solo espacios", "trim() antes de validar; si queda vacío se rechaza."],
    ["Contraseña de 8 a 64", "Mínimo 8 y máximo 64, igual en login y registro."],
], widths=[2.0, 4.6])
p("Se probaron entradas vacías y de solo espacios, longitudes en los límites y fuera de ellos, correo "
  "mal formado, ocultamiento de la contraseña, mensajes en pantalla y respuestas 401/500. La suite "
  "Flutter tiene 34 pruebas y todas pasan; flutter analyze no reporta incidencias.")
p("**Preguntas:**")
steps([
    "¿Por qué no deben registrarse contraseñas en Logcat? Porque el registro lo puede leer cualquiera con acceso al dispositivo por depuración, otras herramientas o un reporte de errores; una contraseña escrita ahí queda expuesta fuera de la app.",
    "¿Diferencia entre ocultar y cifrar una contraseña? Ocultar solo cambia lo que se ve (puntos); el valor sigue en memoria. Cifrar lo transforma para que no se lea sin la llave. En el servidor no se cifra: se guarda un hash bcrypt con 10 rondas.",
    "¿Por qué la validación del cliente no basta? Porque el cliente se puede modificar o saltar enviando peticiones directas a la API. La validación en la app mejora la experiencia; la autenticación real la hace el backend comparando el hash y firmando el JWT.",
])
evidence("Evidencia P5-1.", "Login real: identificador de solo espacios y contraseña corta rechazados; credenciales incorrectas con mensaje que no revela si el correo existe.")

h2("7.6 Práctica 6: Interacción entre dispositivos")
p("La práctica pide una app de mensajería entre dos dispositivos. ROOMS4UMS la resolvió con un panel "
  "real teléfono ↔ reloj: WearableScreen muestra los dos dispositivos, permite escribir un mensaje, lo "
  "envía por la Data Layer (/rooms4ums/chat), guarda emisor y hora, cuenta los envíos por dispositivo y "
  "permite limpiar el historial. En el reloj, WearDataLayerListener recibe el mensaje y lo muestra con "
  "una notificación local. El mismo enlace se amplió a llamadas: desde el reloj se puede silenciar o "
  "colgar, y el estado de la llamada regresa al reloj por /rooms4ums/call-state.")
table([
    ["Caso", "Qué se comprueba", "Estado"],
    ["TC-01", "Se muestran los nombres de los dos dispositivos conectados.", "Implementado"],
    ["TC-02", "Un mensaje válido viaja al otro dispositivo y aparece en el historial con emisor y hora.", "Implementado; BLE físico pendiente"],
    ["TC-03", "Un mensaje vacío o de solo espacios se rechaza.", "Aprobado en prueba automatizada"],
    ["TC-04", "Los contadores por dispositivo aumentan y el historial se puede limpiar.", "Aprobado en prueba automatizada"],
    ["TC-05", "Al recibir, el reloj muestra un aviso y el teléfono una SnackBar.", "Implementado"],
], widths=[0.8, 4.4, 1.5])
p("La conversación local y las pruebas demuestran la lógica y la interfaz, pero no sustituyen la "
  "prueba con un teléfono y un reloj emparejados. Esa evidencia queda pendiente y se declara como tal.")

h2("7.7 Práctica 7: Roles, atención de casos y archivos")
p("ROOMS4UMS modela las incidencias como posts con estado, prioridad y agente asignado. Participan "
  "cuatro actores: **administrador**, **agente de atención**, **usuario A** y **usuario B**. El usuario "
  "publica en una sala de soporte; el administrador asigna el caso a un agente; el agente cambia "
  "estado y prioridad; el usuario ve el avance. La reasignación solo la puede hacer el administrador.")
table([
    ["Paso", "Actor", "Operación", "Dónde"],
    ["1", "Usuario A", "Publica un caso con título, contenido y hasta 5 imágenes.", "POST /api/forum/posts (multipart, campo files)"],
    ["2", "Administrador", "Ve el caso y lo asigna a un agente.", "POST /api/forum/posts/:id/assign"],
    ["3", "Agente", "Cambia estado a EN_PROCESO y prioridad a ALTA.", "PATCH /api/forum/posts/:id"],
    ["4", "Usuario A", "Abre el caso desde un enlace y comenta.", "GET /post/:id + POST /comments"],
    ["5", "Agente / Admin", "Marca RESUELTO; el usuario lo ve en el feed.", "PATCH /posts/:id"],
    ["6", "Usuario B", "Intenta modificar el caso ajeno: recibe 403.", "PATCH /posts/:id"],
], widths=[0.6, 1.3, 3.0, 2.2])
p("Los enlaces profundos rooms4ums://room/soporte y rooms4ums://post/<id> permiten saltar directo al "
  "caso desde una notificación o un mensaje. La app adjunta imágenes con multipart/form-data en el "
  "campo files, que es el que espera FilesInterceptor('files', 5) en el backend.")
note("La matriz con cuatro cuentas reales y reasignación en un entorno activo aún debe documentarse con "
     "capturas. El contrato multipart y los permisos sí tienen prueba automatizada.")

h2("7.8 Práctica 8: Pruebas de caja negra")
p("Se definieron 12 requisitos verificables y se comprobaron por entradas y salidas, sin mirar el "
  "código. La evidencia viene de las 34 pruebas Flutter, las 29 del backend y las 12 de la web. "
  "Cuando un caso depende de un dispositivo o de una cuenta real, se marca como parcial o pendiente.")
table([
    ["ID", "Requisito", "Criterio de aceptación", "Resultado", "Evidencia"],
    ["BB-01", "Iniciar sesión con datos válidos", "Devuelve token y la app entra al foro.", "Aprobado", "Prueba de contrato + uso real"],
    ["BB-02", "Listar salas", "Solo salas activas, con slug y nombre.", "Aprobado", "rooms.service.spec"],
    ["BB-03", "Publicar un post de texto", "201 y el post aparece en el feed.", "Aprobado", "posts.service.spec"],
    ["BB-04", "Comentar un post", "201 y commentCount aumenta.", "Parcial", "Endpoint implementado; falta prueba específica"],
    ["BB-05", "Adjuntar imágenes", "multipart con campo files; se rechaza lo que no sea imagen.", "Aprobado", "Pruebas multipart (2)"],
    ["BB-06", "Rechazar vacíos y espacios", "Mensaje de validación, sin petición.", "Aprobado", "security_and_resilience"],
    ["BB-07", "Contraseña de 8 a 64", "Fuera de rango se rechaza.", "Aprobado", "security_and_resilience"],
    ["BB-08", "Correo mal formado", "Se rechaza antes de enviar.", "Aprobado", "security_and_resilience"],
    ["BB-09", "Sesión persistente y 401", "Restaura sesión; ante 401 la borra.", "Aprobado", "widget_test (3)"],
    ["BB-10", "Lectura sin conexión", "Muestra caché con aviso, sin éxito falso.", "Parcial", "Implementado; falta prueba de TTL"],
    ["BB-11", "Abrir un deep link", "Abre la pantalla exacta del post o sala.", "Aprobado", "widget_test (6)"],
    ["BB-12", "Permisos y errores 5xx", "403 en lo ajeno; 5xx con mensaje genérico.", "Aprobado", "posts.service.spec + validador"],
], widths=[0.6, 1.6, 2.3, 0.9, 1.5])
p("Resultado: 10 casos aprobados con prueba automatizada o de contrato y 2 parciales. Los parciales "
  "no se presentan como aprobados: BB-04 necesita una prueba de comentarios y BB-10 una prueba de "
  "caducidad de la caché. El aviso reflejado en el reloj se declara en la sección 12.")

h2("7.9 Práctica 9: Base de datos compartida entre dispositivos")
p("La práctica usa Firestore; ROOMS4UMS usa un backend común con PostgreSQL, MongoDB y Redis. Ningún "
  "cliente se conecta a las bases: todos pasan por la misma API, que es la única que conoce las llaves. "
  "SQLite es solo caché local del teléfono.")
table([
    ["ID", "Prueba", "Resultado", "Evidencia u observación"],
    ["DB-01", "Conexión compartida", "Aprobado", "App, web y reloj apuntan a la misma API (baseUrl y /api)."],
    ["DB-02", "Escritura desde un cliente", "Aprobado", "POST /forum/posts guarda en MongoDB (posts.service.spec)."],
    ["DB-03", "Lectura desde otro cliente", "Parcial", "Arquitectura lista; falta prueba cruzada con dos sesiones."],
    ["DB-04", "Escritura desde el segundo cliente", "Parcial", "Misma API; falta captura con dos cuentas."],
    ["DB-05", "Lectura cruzada", "Parcial", "Falta registrar el cambio hecho por B y visto por A."],
    ["DB-06", "Actualización visible en el otro cliente", "Parcial", "Se ve al abrir la pantalla; falta evidencia."],
    ["DB-07", "Modificación concurrente", "Aprobado", "Control de versión __v: la segunda escritura recibe 409."],
    ["DB-08", "Persistencia al cerrar y abrir", "Aprobado", "El post sigue en MongoDB; la caché en SQLite."],
    ["DB-09", "Pérdida de conexión", "Aprobado", "X-Idempotency-Key evita duplicar al reintentar."],
], widths=[0.6, 1.7, 1.0, 3.3])
p("Política de conflictos: MongoDB usa el campo __v como versión. El cliente envía expectedVersion; si "
  "no coincide, el backend responde 409 y no pisa el cambio del otro. Los posts repetidos se resuelven "
  "con un índice único disperso sobre idempotencyKey: la misma llave devuelve el post original en lugar "
  "de crear otro. Redis se usa para caché y sesiones, no como fuente de verdad.")
p("**Preguntas:**")
steps([
    "¿Cómo demuestras que dos dispositivos usan la misma base? Porque ninguno se conecta directo: todos usan la misma URL de la API y un post creado por un usuario aparece en las consultas con su authorId.",
    "¿Diferencia entre persistencia local y remota? La local vive en el teléfono (SQLite: salas y posts cacheados) y solo la ve ese teléfono; la remota vive en el servidor (PostgreSQL, MongoDB y Redis) y la comparten todos.",
    "¿Consulta manual o suscripción en tiempo real? ROOMS4UMS usa consulta manual al abrir la pantalla y notificaciones push para avisar; el feed no se suscribe a cambios.",
    "¿Qué pasa si dos dispositivos modifican lo mismo? Sin control, el último borra el cambio del otro. Aquí la versión __v lo detecta y responde 409.",
    "¿Cómo detectar y resolver conflictos? Con versión optimista, operaciones atómicas e idempotencia; si hace falta, el cliente recarga y vuelve a intentar.",
    "¿Qué hacer si se pierde la conexión durante una escritura? No mostrar éxito, conservar los datos y reintentar con la misma llave de idempotencia.",
    "¿Por qué ver el dato en pantalla no prueba que el servidor lo confirmó? Porque la interfaz puede actualizarse antes de la respuesta; el post solo se confirma cuando llega 201.",
])

h2("7.10 Práctica 10: Seguridad, autenticación y control de acceso")
p("La práctica configura reglas de Firestore. En ROOMS4UMS la base solo la toca el backend, así que "
  "las reglas son los guards de NestJS (AuthGuard('jwt'), AdminGuard), el ValidationPipe global con "
  "whitelist y forbidNonWhitelisted, la comprobación de propiedad en cada operación y las URLs "
  "firmadas del almacenamiento.")
table([
    ["ID", "Acción", "Esperado y obtenido", "Resultado"],
    ["SEG-01", "A y B inician sesión", "Tokens válidos con identidades distintas.", "Implementado (manual)"],
    ["SEG-02", "Contraseña incorrecta", "401 con mensaje genérico, sin hash en la respuesta.", "Implementado"],
    ["SEG-03", "A crea un post", "El authorId sale del token, no del cuerpo.", "Implementado"],
    ["SEG-04", "A envía authorId de B", "Rechazado por campo no permitido (400).", "Implementado (whitelist)"],
    ["SEG-05", "A modifica el post de B", "403; no se guarda nada.", "Aprobado (prueba)"],
    ["SEG-06", "A elimina el post de B", "403; el post sigue.", "Aprobado (prueba)"],
    ["SEG-07", "A elimina su post", "Permitido; solo desaparece el suyo.", "Aprobado (prueba)"],
    ["SEG-08", "A cambia authorId en su post", "Se ignora el campo; el dueño no cambia.", "Aprobado (prueba)"],
    ["SEG-09", "Dos versiones del mismo post", "La segunda recibe 409, no pisa.", "Aprobado (prueba)"],
    ["SEG-10", "Operar sin JWT", "401 en rutas protegidas; las salas y posts públicos se leen sin sesión.", "Implementado (guard)"],
], widths=[0.7, 2.1, 2.6, 1.2])
p("Resultado: 5 controles con prueba automatizada y 5 verificados por la configuración de guards y "
  "DTOs. La suite del backend queda en 29 de 29. Además, los adjuntos ya no se guardan con URL "
  "permanente: el post guarda path y el servicio genera una URL firmada de una hora en cada lectura.")
p("**Preguntas:**")
steps([
    "¿Por qué no basta ocultar los botones? Porque cualquiera puede llamar la API sin usar la app; el servidor es el único lugar donde la regla se hace cumplir.",
    "¿Diferencia entre autenticación y autorización? Autenticación comprueba quién eres (401 sin sesión); autorización comprueba qué puedes hacer (403 sin permiso).",
    "¿Qué riesgo hay si el cliente manda el dueño? Podría crear o modificar registros a nombre de otro. Aquí el authorId sale del token y un authorId enviado por el cliente se rechaza o se ignora.",
    "¿Por qué usar el UID del token y no un correo del cuerpo? Porque el token va firmado por el servidor y no se puede alterar sin invalidarlo; el cuerpo lo escribe cualquiera.",
    "¿Qué pruebas harías para tipos y campos inesperados? Enviar campos extra, tipos incorrectos, textos vacíos y valores fuera de rango; el ValidationPipe responde 400.",
    "¿Cómo cambiaría con un administrador que ve todo? Ya existe: /api/admin solo acepta rol de administrador y el rol viene del token.",
    "¿Diferencia entre fallo de conectividad y denegación? El fallo no llega al servidor (timeout, sin respuesta) y se reintenta; la denegación sí llega y responde 401 o 403, y reintentar no la cambia.",
])

h2("7.11 Práctica 11: Pruebas White Box")
p("Se auditó el código de la app, la API y la web. El análisis estático quedó limpio: flutter analyze "
  "no reporta incidencias; npm run build compila NestJS y ng build compila Angular; gradlew test y "
  "lint pasan en el reloj.")
table([
    ["Método crítico", "Decisiones principales", "Pruebas que lo cubren"],
    ["SecurityValidators.validatePassword", "nulo/vacío, solo espacios, menor a 8, mayor a 64 (4 caminos)", "4 pruebas de validadores + widget de login"],
    ["DeepLinkService.parse", "esquema web/propio, segmentos vacíos, room, post, image, popular, home, ruta desconocida (8 caminos)", "6 pruebas de deep links"],
    ["ApiService._guard", "timeout, error de red, reintento con backoff, excepción final (4 caminos)", "pruebas de idempotencia y reintento"],
    ["LocalDatabase", "insertar, consultar por sala, purgar por TTL, borrar posts obsoletos", "Prueba parcial; falta cobertura dedicada"],
], widths=[1.9, 3.3, 1.7])
p("Cobertura medida con flutter test --coverage: **519 de 2098 líneas (24.7 % global)**. La cobertura "
  "global es baja porque las pantallas grandes se prueban por widgets y no por líneas; en los módulos "
  "concentrados la cifra es mejor: security_validators 79.5 %, app_theme 91.7 %, landing 75.4 %, "
  "wearable 69.4 %, login 57.1 %, deep_link_service 50.0 % y api_service 45.0 %. El informe completo "
  "de cobertura queda en coverage/lcov.info.")
p("Defectos reales encontrados y corregidos:")
bullets([
    "El parser de deep links devolvía null para rooms4ums://post/<id> porque “post” llega en el host; se corrigió y quedó una prueba de regresión.",
    "La app enviaba los posts como JSON y el backend esperaba archivos en files; se agregó la rama multipart y pruebas de contrato.",
    "Los adjuntos se servían con URL pública permanente; se cambió a path + URL firmada de una hora.",
    "La subida de fotos y documentos se restauró con validación de MIME, limpieza de archivos si falla la base y pruebas nuevas de forum.controller.spec; post.schema.spec cubre el casteo de adjuntos.",
    "Cinco specs del backend seguían con el andamiaje viejo y fallaban; se reescribieron y hoy son 29 de 29.",
    "Los specs de Angular no tenían HttpClient ni Router; se corrigieron y hoy son 12 de 12.",
])
evidence("Evidencia P11-1.", "Salida de flutter analyze (sin incidencias), npm test (29/29), ng test (12/12) y gradlew test. Captura pendiente del reporte de cobertura en el navegador.")

h2("7.12 Práctica 12: Optimización, estrés y resiliencia")
p("Las optimizaciones aplicadas atacan los tres cuellos de botella del foro: escrituras duplicadas, "
  "respuestas pesadas y redes inestables.")
bullets([
    "**Idempotencia:** createPost y createComment generan X-Idempotency-Key; el backend tiene un índice único disperso y devuelve el registro original si la llave se repite.",
    "**Reintentos con backoff:** ApiService reintenta 2 veces con esperas de 1 s y 2 s ante timeout o error de red; el timeout es de 30 s para tolerar el arranque en frío de Render.",
    "**Proyecciones y lean():** los listados seleccionan solo los campos que la app usa y evitan hidratar documentos completos.",
    "**Índices:** roomId + createdAt, índice de texto en título y contenido e índice único de idempotencia.",
    "**Caché local:** SQLite responde de inmediato y evita volver a pedir lo mismo; TTL de 15 minutos para posts y 6 horas para salas.",
    "**PWA:** el service worker precarga la aplicación y sirve el foro desde caché con estrategia freshness.",
])
p("La medición formal de carga (RPS, P50/P95, porcentaje de error y profiling de CPU/RAM) no se "
  "ejecutó en esta entrega. No se inventan cifras: la tabla queda como plantilla para correrla en un "
  "entorno propio con k6 o autocannon, sin apuntar a producción.")
table([
    ["Métrica", "Antes", "Después", "Cómo se medirá"],
    ["Latencia de POST /forum/posts", "Por medir", "Por medir", "k6, 1/5/10 usuarios, 20+ requests"],
    ["RPS sostenido de lectura", "Por medir", "Por medir", "autocannon contra entorno local"],
    ["P95 del feed de una sala", "Por medir", "Por medir", "k6 con 20 posts por página"],
    ["Tamaño de respuesta del feed", "Por medir", "Proyección + lean()", "Content-Length antes/después"],
    ["Errores HTTP en estrés", "Por medir", "Objetivo 0 %", "Reporte de k6"],
], widths=[2.1, 1.2, 1.3, 2.3])
p("Resiliencia implementada:")
table([
    ["Escenario", "Comportamiento"],
    ["Se pierde internet durante una consulta", "Reintenta 2 veces con backoff (1 s y 2 s); si sigue sin red, muestra el error y conserva la caché."],
    ["El servidor no responde", "Timeout a los 30 s; no muestra éxito falso."],
    ["Error 500", "Mensaje controlado; la siguiente consulta funciona normal."],
    ["401 / 403", "401 borra el token y regresa al login; 403 conserva la sesión y avisa que no hay permiso."],
    ["Se pierde la respuesta de una publicación", "Reintenta con la misma X-Idempotency-Key: una sola publicación."],
    ["Dos ediciones del mismo post", "La versión __v detecta el conflicto y responde 409."],
    ["Servidor apagado y luego encendido", "La siguiente acción se recupera sola; la caché cubre la lectura."],
    ["Sin conexión al abrir la app", "Salas y posts cacheados con aviso explícito de modo local."],
], widths=[2.3, 4.3])

h2("7.13 Prácticas 13 y 14: Automatización e integración continua")
p("Las pruebas se ejecutan solas en GitHub Actions en cada push y pull request. El pipeline tiene "
  "cuatro jobs independientes, uno por proyecto:")
table([
    ["Job", "Qué ejecuta", "Resultado local"],
    ["flutter_mobile", "flutter pub get, flutter analyze, flutter test --coverage", "34/34; analyze sin incidencias"],
    ["wearos_app", "chmod +x gradlew, ./gradlew test lint", "2/2; build y lint correctos"],
    ["backend_api", "npm ci, npm run build, npm test", "29/29; build correcto"],
    ["web_pwa", "npm ci, npm run build, ng test --watch=false --browsers=ChromeHeadless", "12/12; build y PWA correctos"],
], widths=[1.4, 3.9, 1.4])
p("La matriz AUT-01 a AUT-08 queda cubierta así: entrada válida, vacía, fuera de rango, salida "
  "esperada y excepción en validadores (AUT-01 a AUT-05); integración cliente-API con códigos HTTP y "
  "backoff (AUT-06); persistencia de token y caché (AUT-07); y ejecución automática en CI (AUT-08).")
evidence("Evidencia P13-1.", "Archivo .github/workflows/ci.yml con los cuatro jobs. La primera corrida remota queda pendiente hasta subir los cambios; no se presenta como verde algo que aún no se ejecutó en GitHub.")

# ---------------------------------------------------------------------------
# 8. PWA
# ---------------------------------------------------------------------------
h1("8. Aplicación web progresiva (PWA)")
p("Además de la app Flutter, la web de ROOMS4UMS (Angular 19, desplegada en Vercel) se convirtió en "
  "aplicación web progresiva con el paquete oficial @angular/service-worker 19.2.18. Así el foro se "
  "puede instalar desde el navegador, abrir como una app y seguir mostrando contenido sin conexión. "
  "Usa la misma API y las mismas cuentas que la web y el móvil.")

h2("8.1 Manifiesto y configuración PWA")
p("El archivo public/manifest.webmanifest describe la aplicación y se enlaza desde index.html.")
table([
    ["Campo", "Valor", "Para qué sirve"],
    ["name / short_name", "ROOMS4UMS — Foros retro en tiempo real / ROOMS4UMS", "Nombre al instalar y bajo el ícono."],
    ["display", "standalone", "Se abre en su propia ventana, sin barra del navegador."],
    ["start_url / scope / id", "/?source=pwa · / · /", "Página de arranque y rutas que pertenecen a la app."],
    ["theme_color / background_color", "#FF8C00 / #000000", "Barra del sistema y pantalla de carga con la identidad naranja sobre negro."],
    ["lang", "es-MX", "Idioma de la aplicación."],
    ["icons", "192×192, 512×512 y maskable 512×512", "Íconos generados para Android, escritorio y el recorte circular."],
    ["shortcuts", "Salas y Populares", "Accesos directos al mantener presionado el ícono."],
], widths=[1.7, 2.2, 2.7])
bullets([
    "**angular.json:** serviceWorker apunta a ngsw-config.json en la configuración de producción, para que el build genere ngsw-worker.js y ngsw.json.",
    "**main.ts:** provideServiceWorker('ngsw-worker.js') con registro cuando la app está estable, para no competir con la carga inicial.",
    "**index.html:** meta theme-color, apple-touch-icon y apple-mobile-web-app-capable para que también se vea como app en iPhone.",
    "**vercel.json:** ngsw-worker.js, ngsw.json y el manifiesto se sirven con Cache-Control: no-cache para que las versiones nuevas lleguen.",
])

h2("8.2 Service Worker y funcionamiento offline")
p("El service worker intercepta las peticiones y aplica una estrategia distinta según el recurso. Las "
  "reglas están en ngsw-config.json:")
table([
    ["Recurso", "Estrategia", "Resultado"],
    ["Aplicación (index.html, JS, CSS, manifiesto, favicon)", "Prefetch: se descarga completa al instalar.", "La app abre aunque no haya internet."],
    ["Imágenes y fuentes propias", "Lazy: se guardan la primera vez que se ven.", "Se ven sin conexión después de la primera visita."],
    ["API del foro: /api/rooms, /api/rooms/**, /api/forum/**", "Freshness: primero la red; si tarda más de 5 s o falla, usa la caché (100 respuestas, 1 día).", "Contenido al día con internet y lectura disponible sin conexión."],
    ["Login, administración, push y escrituras", "Sin caché: siempre van a la red.", "Nunca se muestran datos personales ni se confirma una escritura falsa."],
], widths=[2.5, 2.5, 1.7])
p("Por qué: el foro público puede mostrarse desde caché, pero una publicación o un cambio de perfil "
  "exige validar la sesión y el servidor; por eso las escrituras nunca se guardan. Cuando se publica "
  "una versión nueva, el service worker la descarga en segundo plano y la aplica la siguiente vez que "
  "se abre la app.")

h2("8.3 Diseño responsivo e instalabilidad")
bullets([
    "**Responsivo:** viewport width=device-width, initial-scale=1 y estilos con variables CSS que adaptan la barra lateral, la cuadrícula de salas y los formularios al ancho de pantalla.",
    "**Instalable:** cumple los requisitos del navegador: HTTPS en Vercel, manifiesto con name, start_url, display standalone e íconos de 192 y 512, y un service worker que responde.",
    "**Cómo se instala:** en Chrome para Android, menú ⋮ → “Instalar app”; en computadora, el ícono de instalar en la barra de direcciones; en iPhone (Safari), Compartir → “Agregar a inicio”.",
])

h2("8.4 Pruebas de la PWA")
table([
    ["Prueba", "Resultado"],
    ["Build de producción (npm run build)", "Correcto; emite ngsw-worker.js, ngsw.json, manifest.webmanifest e íconos."],
    ["Manifiesto y configuración", "name, start_url, display, colores e íconos presentes; ngsw.json generado."],
    ["Pruebas automatizadas del sitio", "12 de 12 aprobadas (componente raíz, sidebar, armazón, salas, home, voz y páginas de administración y términos)."],
    ["Service worker en navegador", "Registro configurado; falta captura de la pestaña Application con la caché activa."],
    ["Instalación desde Vercel", "Pendiente de comprobar el botón “Instalar app” en el despliegue."],
], widths=[2.4, 4.2])
note("La PWA está construida y el build genera todos los artefactos, pero la evidencia visual de "
     "instalación y de navegación sin conexión se toma en el navegador y aún no está capturada.")

# ---------------------------------------------------------------------------
# 9. Seguridad y calidad
# ---------------------------------------------------------------------------
h1("9. Seguridad y calidad del software")
p("La seguridad y la calidad se trabajaron sobre los cuatro proyectos: app Flutter, API NestJS, sitio "
  "Angular/PWA y app Wear OS. Esta sección resume las medidas, las pruebas y los riesgos abiertos.")

h2("9.1 Protección de información y autenticación")
table([
    ["Aspecto", "Medida", "Detalle"],
    ["Contraseñas", "Hash bcrypt", "10 rondas de sal; nunca se guardan ni se devuelven en texto plano."],
    ["Sesión", "JWT firmado", "Expira en 1 día y viaja en Authorization: Bearer. Ante 401 la app borra el token."],
    ["Acceso sin contraseña", "Passkeys WebAuthn", "Inicio con huella, rostro o PIN mediante @simplewebauthn/server; la llave privada no sale del dispositivo."],
    ["Fuerza bruta", "Bloqueo por intentos", "Los intentos fallidos y los bloqueos quedan en la bitácora; el administrador los consulta."],
    ["Autorización", "Guards y propiedad", "AuthGuard('jwt') en lo privado; AdminGuard en /api/admin; el authorId sale del token."],
    ["Datos de entrada", "Validación global", "ValidationPipe con whitelist y forbidNonWhitelisted; DTOs para posts y comentarios."],
    ["Transporte", "HTTPS", "Render y Vercel sirven por HTTPS; las llaves de Supabase solo viven en variables de entorno."],
    ["Archivos", "URL firmada con caducidad", "Se guarda path y se firma 3600 s en cada lectura; una URL filtrada caduca."],
    ["Concurrencia", "Versión optimista", "El campo __v evita pisar cambios ajenos; la segunda escritura recibe 409."],
    ["Auditoría", "Bitácora", "Acciones de administración y eventos de seguridad registrados con usuario, fecha e IP."],
], widths=[1.3, 1.7, 3.6])
p("Pendientes conocidos: el token se guarda en SharedPreferences (texto plano) y no en "
  "flutter_secure_storage; las dependencias del backend y del sitio no se actualizaron a versiones "
  "mayores para no romper la API compartida; y la verificación de correo y el bloqueo por intentos "
  "dependen de la configuración del entorno de producción.")

h2("9.2 Pruebas y validación")
table([
    ["Proyecto", "Pruebas", "Herramienta", "Resultado"],
    ["App Flutter", "34: validadores, widgets, contrato HTTP, deep links, multipart, idempotencia y persistencia de token", "flutter test y flutter analyze", "34/34; analyze sin incidencias"],
    ["API NestJS", "29: salas, posts, propiedad, versión, idempotencia, URLs firmadas, adjuntos, esquema, admin, voz y TURN", "Jest y nest build", "29/29; build correcto"],
    ["Sitio Angular", "12: componente raíz, sidebar, armazón, servicio de salas, home, voz, administración y términos", "ng test (Karma/ChromeHeadless) y ng build", "12/12; build y PWA correctos"],
    ["App Wear OS", "2: magnitud y umbral de rotación; serialización del mensaje", "gradlew test y lint", "2/2; lint correcto"],
], widths=[1.3, 3.0, 1.5, 1.5])
p("Cobertura de líneas de la app: 519/2098 (24.7 % global). Módulos con mayor cobertura: theme 91.7 %, "
  "validadores 79.5 %, landing 75.4 %, panel del reloj 69.4 %, login 57.1 %, deep links 50.0 % y "
  "ApiService 45.0 %. El resto son pantallas grandes cuyo comportamiento se prueba por widgets; la "
  "cobertura de líneas no refleja bien ese tipo de prueba.")
p("Cómo se usaron las pruebas:")
bullets([
    "**Detección de defectos:** el parser de deep links, la subida multipart y los specs de Angular se corrigieron a partir de pruebas que fallaban.",
    "**Regresión:** cada defecto corregido dejó una prueba que lo vuelve a comprobar (deep links, multipart, 403/409, idempotencia).",
    "**Prueba de punta a punta:** las pruebas de widget manejan la app como usuario (login, landing, panel del reloj) sin depender de un servidor real.",
    "**PWA y reloj:** se valida el build con service worker y la lógica del reloj con señales simuladas.",
])

h2("9.3 Rendimiento, estabilidad y recuperación")
p("Las mejoras aplicadas son de diseño y todavía no tienen una medición formal de carga. Lo que sí está "
  "verificado es el comportamiento ante fallas: reintentos, timeout, idempotencia, versión optimista y "
  "caché local. La tabla de métricas de la sección 7.12 queda como plantilla para la medición.")
table([
    ["Riesgo", "Estado", "Mitigación"],
    ["Arranque en frío de Render", "Conocido", "Timeout de 30 s y 2 reintentos con backoff; la caché local cubre la lectura."],
    ["Dos ediciones simultáneas", "Controlado", "Versión __v y respuesta 409; el cliente recarga."],
    ["Publicación duplicada por reintento", "Controlado", "X-Idempotency-Key e índice único disperso."],
    ["Enlace de adjunto filtrado", "Controlado", "URL firmada de una hora; se guarda path, no la URL."],
    ["Sin conexión", "Controlado", "Caché SQLite con aviso explícito; las escrituras no se fingen."],
    ["Carga alta", "Sin medir", "Pendiente prueba de estrés en entorno propio; no se apunta a producción."],
], widths=[2.0, 1.2, 3.4])

# ---------------------------------------------------------------------------
# 10. Arquitectura
# ---------------------------------------------------------------------------
h1("10. Diseño y arquitectura de la solución")

h2("10.1 Diseño de arquitectura")
p("ROOMS4UMS sigue una arquitectura cliente-servidor en tres capas: tres clientes (app Flutter, web "
  "Angular/PWA y app Wear OS) consumen un único backend NestJS por HTTPS, y el backend es el único que "
  "habla con PostgreSQL, MongoDB, Redis y Supabase Storage. Así hay una sola fuente de verdad: un post "
  "publicado en el móvil aparece en la web y una cuenta creada en la web sirve en el reloj.")
figure("figura1_arquitectura.png", 6.45)
caption("Figura 1.", "Arquitectura de ROOMS4UMS: clientes, API única, bases de datos y almacenamiento.")
table([
    ["Capa", "Tecnología", "Responsabilidad"],
    ["Presentación móvil", "Flutter 3, Material 3 con tema retro, WebRTC", "Landing, login, registro, salas, feed, post, comentarios, populares, panel del reloj y llamadas de voz."],
    ["Estado móvil", "Servicios estáticos y setState", "ApiService, LocalDatabase y DeepLinkService; la sesión y la caché se comparten entre pantallas."],
    ["Comunicación", "http + ApiService", "Agrega el JWT, normaliza errores, reintenta con backoff y envía la llave de idempotencia."],
    ["Persistencia local", "SQLite (sqflite) y SharedPreferences", "Salas y posts con TTL; el token como valor simple."],
    ["Cliente web", "Angular 19, standalone, signals y service worker", "Foro completo, administración, chat de voz e instalación como PWA."],
    ["Wearable", "Kotlin, Wear OS, Data Layer", "Telemetría de sensores, avisos, chat y deep links."],
    ["API", "NestJS en Render", "Autenticación, foro, salas, búsqueda, administración, push, almacenamiento y voz con TURN. Sin estado: cada petición se valida con JWT."],
    ["Datos", "PostgreSQL, MongoDB y Redis", "Relacional para cuentas y salas; documental para posts; caché y sesiones."],
    ["Archivos", "Supabase Storage", "Adjuntos con URL firmada y caducidad."],
], widths=[1.4, 2.1, 3.1])
p("Decisiones de arquitectura:")
bullets([
    "**Un solo backend para los tres clientes:** se reutiliza la API que ya estaba en producción; las reglas de negocio viven en un solo lugar.",
    "**API sin estado con JWT:** permite desplegarla en Render y escalar sin sesiones en memoria.",
    "**URL de la API en una constante:** cambiar de entorno toca un solo archivo.",
    "**Caché solo de contenido público:** el token y las escrituras nunca se guardan en SQLite.",
    "**Reloj independiente:** no necesita una app en el teléfono para funcionar; se comunica por Data Layer y por la API cuando hace falta.",
])
p("Flujo de publicación de un post con imagen:")
steps([
    "El usuario toca PUBLICAR en la sala; la app valida título, contenido y hasta 5 imágenes (JPG, PNG o WebP de 3 MB).",
    "ApiService genera una X-Idempotency-Key y envía multipart/form-data al campo files con el JWT.",
    "El backend valida el token y el DTO, sube cada imagen a Supabase Storage, guarda la ruta en MongoDB y responde 201.",
    "La app inserta el post en el feed y en la caché local; si la respuesta se pierde, reintenta con la misma llave y recibe el post original.",
])

h2("10.2 Diseño de interfaz y experiencia de usuario")
p("La app usa la misma identidad visual que la web: paleta retro tomada de la hoja de estilos del "
  "proyecto Angular y aplicada en un tema Material 3 (app_theme.dart).")
table([
    ["Elemento", "Valor", "Uso"],
    ["Naranja ROOMS4UMS", "#FF8C00", "Color primario: botones, enlaces y estados activos."],
    ["Negro", "#000000", "Fondo del foro y de la pantalla de bienvenida."],
    ["Gris azulado", "#23313D", "Texto principal y superficies."],
    ["Azul de acento", "#2D6784", "Títulos, encabezados y detalles."],
    ["Formas", "Bordes biselados y radios pequeños", "Estética Windows 95: puertas, botones y tarjetas."],
], widths=[1.8, 1.8, 3.0])
p("Navegación: al abrir, la app verifica la sesión. Si existe, entra al armazón con barra inferior "
  "(Salas, Populares, Perfil); si no, muestra la landing con login, registro y acceso como invitado. "
  "El recorrido principal es: Landing → Salas → Sala → Post → Comentario. El detalle del post permite "
  "copiar el enlace, abrir adjuntos y comentar.")
p("Principios de experiencia aplicados:")
bullets([
    "**Estados claros:** indicador mientras carga; mensaje cuando no hay posts; aviso de caché local cuando falla la red.",
    "**Retroalimentación inmediata:** el contador de comentarios cambia al publicar; los errores se muestran en un banner y las confirmaciones en SnackBar.",
    "**Prevención de errores:** las imágenes se validan antes de subir; el botón de publicar se deshabilita mientras envía; los campos tienen límites visibles.",
    "**Mensajes comprensibles:** los errores técnicos se traducen a español y no revelan detalles del servidor.",
    "**Accesibilidad:** textos con contraste alto, objetivos táctiles grandes y contenido del reloj dentro del área segura del círculo.",
])
placeholders(["Landing", "Salas", "Feed de sala", "Detalle del post", "Panel del reloj", "Modo sin conexión"])
caption("Figura 2.", "Pantallas principales de la app. Las capturas se toman en el emulador Pixel 7 "
        "(Android 14) y se insertan en este espacio antes de la entrega.")

# ---------------------------------------------------------------------------
# 11. Seguimiento
# ---------------------------------------------------------------------------
h1("11. Seguimiento del proyecto")
p("Esta sección registra el avance real y las decisiones tomadas. El estado corresponde al 30 de "
  "noviembre de 2026; las fechas salen del historial de Git del repositorio.")

h2("11.1 Avance de los entregables")
table([
    ["Parcial", "Entregable", "Estado", "Evidencia"],
    ["Primero", "Proyecto Flutter con identidad retro", "Completado", "app_theme.dart; sección 10.2"],
    ["Primero", "Login, registro y sesión JWT", "Completado", "login_screen.dart, register_screen.dart"],
    ["Primero", "Salas, feed y detalle con comentarios", "Completado", "home_screen.dart, room_screen.dart, post_detail_screen.dart"],
    ["Primero", "SQLite con TTL y modo offline", "Completado", "local_database.dart; sección 7.4"],
    ["Primero", "URLs preasignadas y deep links", "Completado", "deep_link_service.dart; 6 pruebas"],
    ["Segundo", "Publicación con adjuntos multipart", "Completado", "api_service.dart, room_screen.dart; 2 pruebas"],
    ["Segundo", "Roles, estados, prioridad y asignación", "Completado", "forum.controller.ts, posts.service.ts"],
    ["Segundo", "Panel teléfono ↔ reloj", "Completado en lógica e interfaz", "wearable_screen.dart; falta par físico"],
    ["Tercero", "App Wear OS con sensores y Data Layer", "Completado", "wearos/; sección 12"],
    ["Tercero", "Web como PWA instalable", "Completado el build; falta captura de instalación", "ngsw-config.json; sección 8"],
    ["Tercero", "Seguridad y URLs firmadas", "Completado", "storage.service.ts; SEG-05 a SEG-09"],
    ["Tercero", "Pruebas y CI", "Completado en local; primera corrida remota pendiente", ".github/workflows/ci.yml"],
    ["Tercero", "Documento final y presentación", "En curso", "Este documento"],
], widths=[0.8, 2.6, 1.8, 1.7])

p("Bitácora de avances:")
table([
    ["Fecha", "Avance"],
    ["8 oct 2026", "Reestructuración del repositorio para integrar la app móvil; primera versión Flutter."],
    ["9 oct 2026", "Login funcional integrado contra el backend compartido."],
    ["16 oct 2026", "Prácticas de laboratorio: wearable, IoT, URLs preasignadas y almacenamiento SQLite."],
    ["22 oct 2026", "Navbar inferior, vinculación del reloj por Data Layer, push al wearable y login del reloj."],
    ["22 oct 2026", "Despliegue en Vercel, visor de imágenes y diagnóstico de Storage."],
    ["26 nov 2026", "Migración a material_ui, corrección del lint del reloj y actualización de herramientas de Android."],
    ["30 nov 2026", "Cierre de prácticas 5 a 14: adjuntos multipart, URLs firmadas, idempotencia, versión optimista, PWA, pruebas y CI."],
], widths=[1.1, 5.5])

h2("11.2 Decisiones y cambios")
table([
    ["Decisión", "Motivo", "Dónde se explica"],
    ["Reutilizar el backend NestJS existente", "Una sola fuente de verdad; no se duplican reglas ni cuentas.", "Secciones 3 y 10.1"],
    ["Flutter para la app móvil", "Una base de código y acceso a SQLite, cámara y notificaciones.", "Sección 1"],
    ["Smartphone Android como dispositivo central", "Es el único con pantalla, internet, cámara y base local.", "Sección 4"],
    ["Reloj Wear OS como complemento", "Aporta sensores y avisos sin exigir hardware instalado en un local.", "Secciones 4 y 12"],
    ["SQLite para el contenido público", "Permite leer sin conexión; el token se separa en SharedPreferences.", "Secciones 5.2 y 7.4"],
    ["MongoDB para posts y PostgreSQL para cuentas", "Cada dato tiene una necesidad distinta de integridad y flexibilidad.", "Sección 5.2"],
    ["URL firmada en lugar de URL pública", "Un enlace filtrado no debe quedar válido para siempre.", "Secciones 5.3 y 9.1"],
    ["PWA con Angular y no con Flutter web", "La web ya existía, era responsiva y Angular tiene service worker oficial.", "Sección 8"],
], widths=[2.1, 3.1, 1.4])
p("Cambios hechos durante el cuatrimestre:")
table([
    ["Cambio", "Por qué", "Resultado"],
    ["Adjuntos por multipart/form-data", "El backend esperaba archivos en files y el móvil enviaba JSON.", "Subida real de hasta 5 imágenes."],
    ["URL firmada de una hora", "Las imágenes quedaban públicas y permanentes.", "El enlace caduca; se guarda path."],
    ["Idempotencia y versión __v", "Un reintento duplicaba posts y dos ediciones se pisaban.", "Una publicación por intento y 409 ante conflicto."],
    ["PWA en la web", "La rúbrica pide una aplicación tipo PWA.", "Build con service worker, manifiesto e íconos."],
    ["Job web en CI", "La web no se validaba en el pipeline.", "Cuatro jobs: Flutter, Wear, backend y web."],
    ["Corrección de specs", "Cinco specs del backend y tres de Angular fallaban por andamiaje viejo.", "29/29 y 12/12."],
], widths=[2.2, 2.5, 1.9])
p("Decisiones pospuestas: medir carga y profiling con k6/DevTools en un entorno propio; probar el "
  "enlace BLE con teléfono y reloj físicos; capturar la instalación de la PWA en Vercel; y mover el "
  "token a flutter_secure_storage en una versión futura.")

# ---------------------------------------------------------------------------
# 12. Wear OS
# ---------------------------------------------------------------------------
h1("12. Integración con el dispositivo inteligente (reloj Wear OS)")
p("El smart device complementario es un reloj con Wear OS. La app (proyecto wearos/, Kotlin) funciona "
  "sola en el reloj, lee los sensores de la muñeca, publica telemetría al teléfono por la Data Layer, "
  "recibe avisos y deep links y controla las llamadas de voz (silenciar y colgar). Su lógica sigue la "
  "estructura de la Práctica 1: configuración una vez, lectura continua y decisiones por umbrales.")

h2("12.1 Comunicación con el dispositivo inteligente")
table([
    ["Canal", "De → a", "Qué viaja"],
    ["SensorManager de Android", "Acelerómetro y giroscopio → app", "Lecturas x, y, z; la magnitud se calcula en el servicio."],
    ["Data Layer (DataClient)", "Reloj → teléfono", "Telemetría en /rooms4ums/telemetry con timestamp, aceleración y rotación."],
    ["Data Layer (MessageClient)", "Teléfono ↔ reloj", "Chat en /rooms4ums/chat, enlaces en /rooms4ums/link, apertura de sala, aviso de post y acciones de llamada (silenciar/colgar)."],
    ["Data Layer (call-state)", "Teléfono → reloj", "Estado de la llamada en /rooms4ums/call-state: activa y silenciada; el reloj muestra u oculta los controles."],
    ["Notificaciones del sistema", "Teléfono → reloj", "Aviso reflejado con título, imagen y vibración; al tocar abre el deep link."],
    ["HTTPS", "Reloj → API", "Consulta de salas o posts cuando el reloj necesita datos del foro."],
], widths=[1.9, 1.9, 2.8])
p("El reloj no tiene un servidor aparte: usa la misma API y las mismas cuentas. La sesión del reloj se "
  "vincula desde el teléfono por Data Layer, de modo que el usuario no escribe credenciales en una "
  "pantalla de 1.4 pulgadas.")

h2("12.2 Uso de capacidades y sensores")
table([
    ["Sensor o capacidad", "Para qué se usa", "Si no está disponible"],
    ["Acelerómetro (obligatorio)", "Detectar movimiento y calcular la magnitud de la aceleración.", "El manifiesto lo declara requisito; sin él la app no se instala."],
    ["Giroscopio (opcional)", "Complementar la detección de rotación.", "Se usa solo el acelerómetro."],
    ["Vibración", "Avisar sin mirar la pantalla.", "Solo cambia el estado en pantalla."],
    ["Pantalla redonda", "Estado, conexión y mensajes dentro del área segura.", "Se adapta a pantallas cuadradas."],
    ["Wi-Fi o LTE", "Consultar la API y recibir push.", "Mensaje de sin conexión; la app no se cierra."],
    ["Bluetooth", "Data Layer con el teléfono.", "Se avisa que el teléfono no está conectado."],
], widths=[2.0, 2.7, 2.0])

h2("12.3 Intercambio y procesamiento de la información")
p("El servicio TelemetryService es el “firmware” de la app. Se registra una sola vez en onCreate y "
  "recibe lecturas a 1 Hz. En cada lectura:")
steps([
    "**Lectura:** toma x, y, z del acelerómetro y calcula la magnitud √(x² + y² + z²).",
    "**Umbral:** compara la magnitud con ROTATION_THRESHOLD = 12.5 m/s² para decidir si hubo movimiento o rotación.",
    "**Publicación:** arma un DataMap con timestamp, aceleración y bandera de rotación, y lo envía por DataClient a /rooms4ums/telemetry.",
    "**Avisos:** si el teléfono envía /rooms4ums/post-created o /rooms4ums/link, el reloj muestra una notificación y vibra.",
    "**Deep link:** al tocar el aviso, MainActivity recibe el Intent y abre la pantalla del post o la sala.",
    "**Sesión:** la vinculación con el teléfono se guarda en SharedPreferences del reloj; no se piden credenciales en el reloj.",
])
p("La conversación del panel móvil usa el mismo canal: el teléfono envía /rooms4ums/chat y el reloj "
  "responde con Notify; el historial muestra emisor y hora. Sobre ese enlace también viajan las "
  "acciones de una llamada de voz: el reloj manda silenciar o colgar y el teléfono publica el estado "
  "en /rooms4ums/call-state. La lógica de magnitud y serialización está en WearLogicTest, que se "
  "ejecuta sin necesidad de un reloj.")

h2("12.4 Manejo de permisos y compatibilidad")
bullets([
    "**POST_NOTIFICATIONS:** se pide en Android 13+ para poder mostrar avisos; si se niega, la app sigue midiendo pero no avisa.",
    "**BLUETOOTH_CONNECT y BLUETOOTH_SCAN:** se declaran para la Data Layer; sin ellos no hay canal con el teléfono.",
    "**FOREGROUND_SERVICE y WAKE_LOCK:** mantienen la telemetría activa con la pantalla apagada.",
    "**Solo para relojes:** el manifiesto declara android.hardware.type.watch, el acelerómetro como requisito y el ritmo cardiaco como opcional.",
    "**App independiente:** com.google.android.wearable.standalone = true; no necesita una app en el teléfono para arrancar.",
    "**Versión mínima:** Wear OS 3 (API 30); probado en el emulador Wear OS 5 (API 34).",
])

h2("12.5 Pruebas y despliegue")
table([
    ["Prueba", "Resultado"],
    ["Pruebas unitarias del reloj (gradlew test)", "2 de 2: magnitud/umbral y serialización del mensaje."],
    ["Compilación y lint (gradlew test lint)", "Correctos después de corregir el lint de watch feature."],
    ["Instalación en el emulador Wear OS 5", "Pendiente de captura; el APK de depuración compila."],
    ["Telemetría con sensores reales", "Pendiente: el emulador no reproduce el movimiento del brazo."],
    ["Controles de llamada del reloj", "Implementados: silenciar y colgar envían la acción al teléfono y el estado regresa por /rooms4ums/call-state."],
    ["Data Layer con teléfono emparejado", "Pendiente de par físico; la interfaz y la lógica están probadas."],
    ["Deep link desde una notificación", "Implementado; falta captura en el reloj."],
], widths=[2.6, 4.0])
placeholders(["Reloj: inicio", "Telemetría", "Chat del reloj", "Aviso con imagen", "Deep link abierto"])
caption("Figura 3.", "App de ROOMS4UMS en Wear OS. Las capturas se toman en el emulador Wear OS 5 y en "
        "un reloj físico antes de la entrega.")
p("**Cómo desplegarla:**")
code_block("""
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n com.rooms4ums.wear/.MainActivity
""")
p("Pendiente: probar en un reloj físico, donde el acelerómetro registra el movimiento real, y firmar el "
  "release con una llave propia. Las instrucciones completas están en el README del proyecto.")

doc.core_properties.title = "Formato de Avances — ROOMS4UMS Mobile"
doc.core_properties.author = "David Eduardo Quiroz Rivera"
doc.core_properties.subject = "Comprehensive Mobile Development — 10.º cuatrimestre"
doc.core_properties.comments = "Documento generado a partir del repositorio ROOMS4UMS."

doc.save(str(SALIDA))
print("Documento generado:", SALIDA)
