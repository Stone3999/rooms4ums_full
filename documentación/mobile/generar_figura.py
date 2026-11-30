# -*- coding: utf-8 -*-
"""Genera el diagrama de arquitectura de ROOMS4UMS con PIL."""
from PIL import Image, ImageDraw, ImageFont
import os

OUT = os.path.join(os.path.dirname(__file__), "assets")
os.makedirs(OUT, exist_ok=True)

W, H = 1800, 1080
BG = "#FFFFFF"
INK = "#19324A"
BLUE = "#2D6784"
ORANGE = "#FF8C00"
LIGHT = "#F6F8FA"
LIGHT2 = "#FFF3E0"
GRAY = "#5A6B7B"

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

def font(size, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(os.path.join("C:\\Windows\\Fonts", name), size)

def box(x1, y1, x2, y2, title, lines, fill=LIGHT, edge=BLUE, title_color=INK):
    d.rounded_rectangle([x1, y1, x2, y2], radius=18, fill=fill, outline=edge, width=4)
    f1 = font(34, True)
    f2 = font(24)
    tw = d.textlength(title, font=f1)
    d.text((x1 + (x2 - x1 - tw) / 2, y1 + 22), title, font=f1, fill=title_color)
    y = y1 + 78
    for line in lines:
        tw = d.textlength(line, font=f2)
        d.text((x1 + (x2 - x1 - tw) / 2, y), line, font=f2, fill=GRAY)
        y += 36

def arrow(x1, y1, x2, y2, color=BLUE, width=6):
    d.line([x1, y1, x2, y2], fill=color, width=width)
    # punta
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    size = 22
    for sign in (-0.5, 0.5):
        d.line([x2, y2,
                x2 - size * math.cos(ang + sign),
                y2 - size * math.sin(ang + sign)], fill=color, width=width)

# Título
t = "ROOMS4UMS — arquitectura cliente-servidor"
d.text(((W - d.textlength(t, font=font(44, True))) / 2, 26), t, font=font(44, True), fill=INK)
d.text(((W - d.textlength("Una sola API y una sola fuente de verdad para móvil, web y reloj", font=font(26))) / 2, 84),
       "Una sola API y una sola fuente de verdad para móvil, web y reloj", font=font(26), fill=GRAY)

# Clientes
box(60, 160, 470, 420, "App móvil Flutter", ["Android · Material retro", "Salas, feed, posts,", "comentarios, adjuntos", "SQLite + JWT"], fill=LIGHT2, edge=ORANGE)
box(540, 160, 950, 420, "Web Angular + PWA", ["Angular 19 · service worker", "Foro, popular, recientes,", "voz, administración", "Instalable y offline"])
box(1020, 160, 1430, 420, "Reloj Wear OS", ["Kotlin · sensores", "Telemetría y avisos", "Data Layer BLE", "Deep links"])
box(1500, 160, 1745, 420, "Avisos push", ["FCM + canales", "Reflejo en el reloj"], fill="#FFFFFF", edge=GRAY)
arrow(1400, 300, 1490, 300, GRAY)
arrow(1490, 340, 1400, 340, GRAY)

# API
box(420, 520, 1380, 720, "API NestJS  ·  https://rooms4ums.onrender.com/api",
    ["Auth JWT + WebAuthn · Forum · Rooms · Search · Admin · Push",
     "Validación global (whitelist) · Guards de rol y propiedad",
     "Prefijo /api · respuestas JSON y multipart"], fill="#E8F1F6", edge=INK)

arrow(265, 420, 620, 520)
arrow(745, 420, 830, 520)
arrow(1225, 420, 1080, 520)

# Servicios
box(60, 850, 430, 1010, "PostgreSQL", ["Usuarios, roles,", "salas y auditoría"], fill="#FFFFFF")
box(480, 850, 850, 1010, "MongoDB Atlas", ["Posts, comentarios,", "adjuntos e idempotencia"], fill="#FFFFFF")
box(900, 850, 1270, 1010, "Redis", ["Caché, búsqueda", "y sesiones WebAuthn"], fill="#FFFFFF")
box(1320, 850, 1690, 1010, "Supabase Storage", ["Imágenes con URL", "firmada y caducidad"], fill="#FFFFFF")

arrow(350, 720, 250, 845)
arrow(700, 720, 665, 845)
arrow(920, 720, 1080, 845)
arrow(1200, 720, 1500, 845)

# Leyenda
d.text((60, 760), "HTTPS", font=font(24, True), fill=BLUE)

img.save(os.path.join(OUT, "figura1_arquitectura.png"))
print("ok", os.path.join(OUT, "figura1_arquitectura.png"))
