from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path('/Users/ricardoespinoza/agua-gdl')
OUT = ROOT / 'deliverables' / 'mc-volunteer' / 'ricardo-espinoza-voluntariado-mc.pdf'
OUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = HexColor('#18344B')
TEAL = HexColor('#25666B')
TEXT = HexColor('#30383D')
MUTED = HexColor('#657078')
RULE = HexColor('#B8C2C7')
LIGHT = HexColor('#E8ECEE')

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name='Eyebrow', fontName='Helvetica-Bold', fontSize=7.4, leading=9,
    textColor=TEAL, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name='Name', fontName='Helvetica-Bold', fontSize=23, leading=25,
    textColor=NAVY, spaceAfter=2,
))
styles.add(ParagraphStyle(
    name='Role', fontName='Helvetica', fontSize=10.4, leading=13,
    textColor=TEXT, spaceAfter=1,
))
styles.add(ParagraphStyle(
    name='Location', fontName='Helvetica', fontSize=8.3, leading=10.5,
    textColor=MUTED,
))
styles.add(ParagraphStyle(
    name='Section', fontName='Helvetica-Bold', fontSize=8.9, leading=11,
    textColor=NAVY, spaceBefore=9, spaceAfter=4, keepWithNext=True,
))
styles.add(ParagraphStyle(
    name='Subhead', fontName='Helvetica-Bold', fontSize=10.8, leading=13.3,
    textColor=TEXT, spaceAfter=3, keepWithNext=True,
))
styles.add(ParagraphStyle(
    name='BodyCustom', fontName='Helvetica', fontSize=9.15, leading=12.2,
    textColor=TEXT, alignment=TA_LEFT, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name='Small', fontName='Helvetica', fontSize=8.2, leading=10.8,
    textColor=MUTED, spaceAfter=3,
))
styles.add(ParagraphStyle(
    name='BulletCustom', fontName='Helvetica', fontSize=8.95, leading=11.8,
    textColor=TEXT, leftIndent=10, firstLineIndent=-8, spaceAfter=3.2,
))
styles.add(ParagraphStyle(
    name='Numbered', fontName='Helvetica', fontSize=8.9, leading=11.7,
    textColor=TEXT, leftIndent=13, firstLineIndent=-13, spaceAfter=3.2,
))
styles.add(ParagraphStyle(
    name='Skill', fontName='Helvetica', fontSize=8.65, leading=11.35,
    textColor=TEXT, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name='Footer', fontName='Helvetica', fontSize=6.9, leading=8.8,
    textColor=MUTED,
))


def P(text, style='BodyCustom'):
    return Paragraph(text, styles[style])


def section(title):
    header = Table([[P(title.upper(), 'Section')]], hAlign='LEFT')
    header.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 0.45, RULE),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    return header


def bullet(text):
    return P('• ' + text, 'BulletCustom')


def numbered(n, text):
    return P(f'<b>{n}.</b> ' + text, 'Numbered')


def skill(title, text):
    return P(f'<b><font color="#18344B">{title}</font></b><br/>{text}', 'Skill')


def page_footer(canvas, doc):
    canvas.saveState()
    width, _ = A4
    canvas.setStrokeColor(LIGHT)
    canvas.setLineWidth(0.5)
    canvas.line(14 * mm, 10.5 * mm, width - 14 * mm, 10.5 * mm)
    canvas.setFont('Helvetica', 6.7)
    canvas.setFillColor(MUTED)
    canvas.drawString(14 * mm, 6.8 * mm, 'Presentación personal para voluntariado · No constituye respaldo institucional de Agua GDL')
    canvas.drawRightString(width - 14 * mm, 6.8 * mm, 'Página 1 de 1')
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUT), pagesize=A4,
    leftMargin=14 * mm, rightMargin=14 * mm,
    topMargin=12 * mm, bottomMargin=14 * mm,
    title='Ricardo Espinoza · Voluntariado electoral y calidad de datos',
    author='Ricardo Espinoza',
    subject='Presentación personal para colaborar con Movimiento Ciudadano Jalisco',
)

story = []
story.append(P('VOLUNTARIADO ELECTORAL · JALISCO', 'Eyebrow'))
story.append(P('Ricardo Espinoza', 'Name'))
story.append(P('Ingeniero y desarrollador · Tecnología, calidad de datos, operación y capacitación', 'Role'))
story.append(P('Guadalajara, Jalisco · Contacto por el correo de presentación', 'Location'))
story.append(Spacer(1, 4))
story.append(HRFlowable(width='100%', thickness=1.35, color=TEAL, spaceAfter=3))

story.append(section('Objetivo'))
story.append(P(
    'Conocer las necesidades actuales de Movimiento Ciudadano Jalisco y colaborar <b>a título personal</b> '
    'donde mi experiencia sea útil: organización electoral, documentación operativa, capacitación o calidad '
    'de datos. Antes de proponer una solución, quiero entender qué tareas generan hoy más errores, '
    'duplicados o retrabajo.'
))

left = []
left.append(section('Experiencia cívica relevante'))
left.append(P('Agua GDL · Creador y mantenedor · 2026', 'Subhead'))
left.append(P(
    'Servicio ciudadano gratuito, no oficial y no partidista que apoya a vecinos de Guadalajara '
    'durante la rotación del agua.', 'Small'
))
left.append(bullet(
    'Avisos por Telegram en dos momentos, calendarios por zona, mapas y reportes vecinales anónimos.'
))
left.append(bullet(
    '<b>621 colonias y 7 zonas del SIAPA</b>: alcance geográfico documentado, no una medida de impacto en el suministro.'
))
left.append(bullet(
    'Implementación con Go, PostgreSQL, Python y web estática; operación documentada con Fly.io, Neon y Cloudflare Pages.'
))
left.append(bullet(
    'Controles de idempotencia, topes de envío, heartbeat, recuperación mediante WAL y monitoreo de fuentes oficiales.'
))
left.append(bullet(
    'Afirmaciones con fuente, límites explícitos, correcciones trazables y protección de datos personales.'
))
left.append(section('Ejemplo opcional · si resulta útil'))
left.append(P('Calidad y trazabilidad de un proceso autorizado', 'Subhead'))
left.append(P(
    'Ejemplo orientativo para definir después de escuchar al equipo; no presupone una necesidad actual de MC. '
    'Duración posible: dos semanas.', 'Small'
))
left.append(numbered(1, 'Documentar fuente, responsable, validaciones, excepciones y correcciones de un flujo operativo.'))
left.append(numbered(2, 'Entregar un checklist y un prototipo de control con datos exclusivamente sintéticos.'))
left.append(numbered(3, 'Facilitar una sesión de traspaso para voluntarios y dejar criterios de revisión.'))
left.append(P('No requiero acceso a datos personales para demostrar el enfoque.', 'Small'))

right = []
right.append(section('Competencias transferibles'))
right.append(skill('Calidad de datos', 'Validación, procedencia, detección de cambios, excepciones y correcciones.'))
right.append(skill('Operación confiable', 'Reintentos seguros, prevención de duplicados, monitoreo y recuperación.'))
right.append(skill('Documentación y capacitación', 'Runbooks, instrucciones claras y materiales para personas no técnicas.'))
right.append(skill('Comunicación pública', 'Fuentes, fechas, límites y accesibilidad; diferencia entre hechos, testimonios y resultados.'))
right.append(section('Disponibilidad y modalidad'))
right.append(P(
    'Guadalajara · remota o presencial según ubicación. Primera contribución acotada, con entregables '
    'y fecha de revisión; disponibilidad semanal por acordar con el equipo.', 'Small'
))
right.append(section('Preguntas para la primera conversación'))
right.append(bullet('¿Qué tareas administrativas generan más errores, duplicados o retrabajo?'))
right.append(bullet('¿Dónde sería más útil apoyar: capacitación, logística, documentación o calidad de datos?'))
right.append(bullet('¿Cuál es el proceso oficial de participación y qué reglas de conducta y privacidad aplican?'))
right.append(section('Enlaces públicos'))
right.append(P('<b>Proyecto</b><br/><link href="https://aguagdl.com" color="#25666B">aguagdl.com</link>', 'Small'))
right.append(P('<b>Código</b><br/><link href="https://github.com/Ricardope3/agua-gdl" color="#25666B">github.com/Ricardope3/agua-gdl</link>', 'Small'))
right.append(P('<b>Contacto</b><br/>Responder al correo que acompaña esta presentación.', 'Small'))
right.append(Spacer(1, 3))
right.append(P(
    '<b>Nota metodológica.</b> No se incluyen cifras de usuarios, participación o resultados sin un corte verificado. '
    'Las capacidades descritas corresponden al diseño y la documentación pública del proyecto.', 'Small'
))

main = Table([[left, '', right]], colWidths=[102 * mm, 6 * mm, 74 * mm], hAlign='LEFT')
main.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('LEFTPADDING', (0, 0), (-1, -1), 0),
    ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ('TOPPADDING', (0, 0), (-1, -1), 0),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
]))
story.append(main)
story.append(Spacer(1, 2))
story.append(section('Separación institucional y de datos'))
story.append(P(
    'Mi participación sería personal y no implicaría respaldo de Agua GDL a Movimiento Ciudadano. '
    'No pondré a disposición sus datos, canales, comunidad, infraestructura o marca; tampoco usaré información '
    'vecinal para selección de audiencias, perfiles o contacto político. Para contenidos de Agua GDL relacionados '
    'con MC o la elección, propongo declarar el vínculo y establecer revisión independiente.', 'Small'
))

now = datetime.now(ZoneInfo('America/Mexico_City'))
months = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
date_es = f'{now.day} de {months[now.month - 1]} de {now.year}'
story.append(Spacer(1, 3))
story.append(P(
    f'Actualizado el {date_es} · Fuentes públicas del proyecto: '
    '<link href="https://aguagdl.com" color="#25666B">aguagdl.com</link> y '
    '<link href="https://github.com/Ricardope3/agua-gdl" color="#25666B">repositorio público</link>.', 'Footer'
))

doc.build(story, onFirstPage=page_footer, onLaterPages=page_footer)
print(OUT)
