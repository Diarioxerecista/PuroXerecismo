# Página privada para publicar en X e Instagram desde el móvil: www.diarioxerecista.es/redes/ (noindex, sin enlaces).
# Coge los 8 últimos artículos de noticias-es.json, hace su imagen vertical (1080x1350) y escribe redes/index.html.
# Textos a medida (opcional): redes/textos.json → {"artNN": {"x": "...", "ig": "..."}}. Sin ellos usa titular y entradilla.
# Uso, desde la raíz y con Pillow: python3 scripts/pagina_redes.py [--rehacer]
import sys, os, re, json, glob
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from imagen_redes import AZUL, ORO, BLANCO, F_TIT, F_DIN, escudo_blanco, partir

CUANTOS = 8
WEB = 'https://www.diarioxerecista.es/'
leer = lambda p: json.load(open(p, encoding='utf-8'))

def posicion(css):
    """'22% 30%' o 'center 45%' → (0.22, 0.30). Sin dato: centro y algo arriba, como en la web."""
    if not css: return .5, .3
    v = {'center': .5, 'left': 0, 'right': 1, 'top': 0, 'bottom': 1}
    p = [v[t] if t in v else float(t.rstrip('%')) / 100 for t in css.split()]
    return p[0], (p[1] if len(p) > 1 else .5)

def vertical(foto, etiqueta, titulo, salida, pos):
    A, H, ALTO = 1080, 1350, 850
    im = Image.open(foto).convert('RGB')
    r = max(A / im.width, ALTO / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x, y = int((im.width - A) * pos[0]), int((im.height - ALTO) * pos[1])
    b = Image.new('RGB', (A, H), AZUL); b.paste(im.crop((x, y, x + A, y + ALTO)), (0, 0))
    m = Image.new('L', (1, H))
    for j in range(H): m.putpixel((0, j), int(255 * min(1, max(0, (j - ALTO * .78) / (ALTO * .2)))))
    b = Image.composite(Image.new('RGB', (A, H), AZUL), b, m.resize((A, H)))
    d = ImageDraw.Draw(b); mg = 64
    for tam in range(84, 44, -4):
        ft = ImageFont.truetype(F_TIT, tam); lin = partir(d, titulo, ft, A - 2 * mg)
        if len(lin) * tam * 1.14 <= 330 and all(d.textlength(l, font=ft) <= A - 2 * mg for l in lin): break
    al = int(tam * 1.14); yt = 870 + (330 - al * len(lin)) // 2
    fe = ImageFont.truetype(F_DIN, 30); et = etiqueta.upper()
    d.rectangle([mg, yt - 66, mg + d.textlength(et, font=fe) + 32, yt - 22], fill=ORO)
    d.text((mg + 16, yt - 60), et, font=fe, fill=AZUL)
    for i, l in enumerate(lin): d.text((mg, yt + i * al), l, font=ft, fill=BLANCO)
    d.rectangle([mg, H - 76, mg + 70, H - 72], fill=ORO)
    d.text((mg + 88, H - 91), 'DIARIOXERECISTA.ES', font=ImageFont.truetype(F_DIN, 30), fill=BLANCO)
    lg = escudo_blanco(Image.open('fotos/logo-diario-xerecista.png')); lg.thumbnail((84, 110))
    b.paste(lg, (A - mg - lg.width, H - 40 - lg.height), lg)
    b.save(salida, 'JPEG', quality=86, optimize=True, progressive=True)

def etiqueta(a):
    c = a['categoria'] if isinstance(a['categoria'], list) else [a['categoria']]
    if 'cronica' in c: return 'Crónica'
    if 'opinion' in c: return 'Opinión'
    if 'historias' in c: return 'Historias'
    return 'Análisis' if 'Análisis' in a['eyebrow'] else 'Noticia'

def main():
    es, slugs, fotos = leer('noticias-es.json'), leer('mapa-slugs.json'), leer('fotos-articulos.json')
    propios = leer('redes/textos.json') if os.path.exists('redes/textos.json') else {}
    os.makedirs('redes/img', exist_ok=True)
    limpio = lambda s: re.sub(r'<[^>]+>', '', s).strip()
    ult = sorted(es, key=lambda k: (es[k]['fecha'], int(k[3:])), reverse=True)[:CUANTOS]
    datos = []
    for k in ult:
        a, f = es[k], fotos[k]; t, l = limpio(a['title']), limpio(a['lead'])
        img = f'redes/img/{k}.jpg'
        if not os.path.exists(img) or '--rehacer' in sys.argv:
            vertical(f['foto'], etiqueta(a), t, img, posicion(f.get('objectPosition')))
        url = WEB + 'noticias/' + slugs[k].strip('/') + '/' + (f"?v={a['v']}" if a.get('v') else '')
        p = propios.get(k, {})
        datos.append(dict(id=k, fecha='/'.join(reversed(a['fecha'].split('-'))), tipo=etiqueta(a), titulo=t, url=url,
            v=int(os.path.getsize(img)),
            x=p.get('x', t) + f'\n\n{url}\n\n#XerezCD',
            ig=p.get('ig', f'{t}\n\n{l}') + '\n\n📲 La noticia completa, en diarioxerecista.es\n\n#XerezCD #DiarioXerecista #SegundaFederación #Jerez'))
    for g in glob.glob('redes/img/art*.jpg'):
        if os.path.basename(g)[:-4] not in ult: os.remove(g)
    h = open('scripts/plantilla-redes.html', encoding='utf-8').read()
    open('redes/index.html', 'w', encoding='utf-8').write(h.replace('/*DATOS*/[]', json.dumps(datos, ensure_ascii=False).replace('<', '\\u003c')))
    largo = lambda s: len(re.sub(r'https?://\S+', 'x' * 23, s))
    for d in datos: print(d['id'], 'X:', largo(d['x']), 'AVISO: pasa de 280' if largo(d['x']) > 280 else 'ok')
if __name__ == '__main__': main()
