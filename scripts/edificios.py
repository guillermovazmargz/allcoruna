"""Convierte los GML de edificios del Catastro (INSPIRE BU) a GeoJSONSeq en WGS84.

Uso: python edificios.py carpeta_con_gml salida.geojsonl [viviendas.csv]
Por cada edificio guarda: ref (referencia catastral), anio (año de construcción),
uso, viv (viviendas), plantas (máximo de plantas sobre rasante de sus partes), mun.
Sin dependencias: la proyección UTM 29N -> WGS84 se calcula aquí.
"""
import glob, json, math, os, re, sys
import xml.etree.ElementTree as ET

NS = {
    'gml': 'http://www.opengis.net/gml/3.2',
    'bu-core2d': 'http://inspire.jrc.ec.europa.eu/schemas/bu-core2d/2.0',
    'bu-ext2d': 'http://inspire.jrc.ec.europa.eu/schemas/bu-ext2d/2.0',
    'base': 'urn:x-inspire:specification:gmlas:BaseTypes:3.2',
}
Q = lambda p, t: '{%s}%s' % (NS[p], t)

# --- UTM (ETRS89 / GRS80) -> lon/lat ---
A, F = 6378137.0, 1 / 298.257222101
E2 = F * (2 - F); EP2 = E2 / (1 - E2); K0 = 0.9996
E1 = (1 - math.sqrt(1 - E2)) / (1 + math.sqrt(1 - E2))

def utm2ll(x, y, zona=29):
    x -= 500000.0
    m = y / K0
    mu = m / (A * (1 - E2 / 4 - 3 * E2**2 / 64 - 5 * E2**3 / 256))
    p = (mu + (3 * E1 / 2 - 27 * E1**3 / 32) * math.sin(2 * mu)
         + (21 * E1**2 / 16 - 55 * E1**4 / 32) * math.sin(4 * mu)
         + (151 * E1**3 / 96) * math.sin(6 * mu) + (1097 * E1**4 / 512) * math.sin(8 * mu))
    s, c, t = math.sin(p), math.cos(p), math.tan(p)
    n = A / math.sqrt(1 - E2 * s * s); tt = t * t; cc = EP2 * c * c
    r = A * (1 - E2) / (1 - E2 * s * s) ** 1.5; d = x / (n * K0)
    lat = p - (n * t / r) * (d**2 / 2 - (5 + 3 * tt + 10 * cc - 4 * cc**2 - 9 * EP2) * d**4 / 24
                             + (61 + 90 * tt + 298 * cc + 45 * tt**2 - 252 * EP2 - 3 * cc**2) * d**6 / 720)
    lon = (d - (1 + 2 * tt + cc) * d**3 / 6 + (5 - 2 * cc + 28 * tt - 3 * cc**2 + 8 * EP2 + 24 * tt**2) * d**5 / 120) / c
    return round(math.degrees(lon) + (zona * 6 - 183), 6), round(math.degrees(lat), 6)

def anillo(el):
    v = [float(n) for n in el.text.split()]
    return [list(utm2ll(v[i], v[i + 1])) for i in range(0, len(v), 2)]

def entero(el):
    try: return int(el.text) if el is not None and el.text else None
    except ValueError: return None

def plantas_por_edificio(carpeta):
    """Máximo de plantas sobre rasante de cada edificio, leído de buildingpart.gml."""
    res = {}
    for f in glob.glob(os.path.join(carpeta, '*buildingpart.gml')):
        for _, el in ET.iterparse(f):
            if el.tag == Q('bu-ext2d', 'BuildingPart'):
                lid = el.find('.//' + Q('base', 'localId'))
                n = entero(el.find(Q('bu-ext2d', 'numberOfFloorsAboveGround')))
                if lid is not None and n is not None:
                    ref = lid.text.split('_')[0]
                    res[ref] = max(res.get(ref, 0), n)
                el.clear()
    return res

def main(carpeta, salida, viviendas=None):
    plantas = plantas_por_edificio(carpeta)
    total = 0
    fviv = open(viviendas, 'a', encoding='utf-8') if viviendas else None
    with open(salida, 'a', encoding='utf-8') as out:
        for f in glob.glob(os.path.join(carpeta, '*building.gml')):
            mun = re.search(r'BU\.(\d+)\.building', f).group(1)
            for _, el in ET.iterparse(f):
                if el.tag != Q('bu-ext2d', 'Building'):
                    continue
                ref = el.find('.//' + Q('base', 'localId')).text
                ini = el.find('.//' + Q('bu-core2d', 'beginning'))
                m = re.match(r'(\d{4})', ini.text or '') if ini is not None else None
                anio = int(m.group(1)) if m else None
                uso = el.find(Q('bu-ext2d', 'currentUse'))
                uso = re.sub(r'^[\d_]+', '', uso.text) if uso is not None and uso.text else None
                viv = entero(el.find(Q('bu-ext2d', 'numberOfDwellings')))
                polis = []
                for pp in el.iter(Q('gml', 'PolygonPatch')):
                    ext = pp.find('.//' + Q('gml', 'exterior') + '//' + Q('gml', 'posList'))
                    ints = pp.findall('.//' + Q('gml', 'interior') + '//' + Q('gml', 'posList'))
                    if ext is not None:
                        polis.append([anillo(ext)] + [anillo(i) for i in ints])
                el.clear()
                if not polis:
                    continue
                geom = {'type': 'Polygon', 'coordinates': polis[0]} if len(polis) == 1 else {'type': 'MultiPolygon', 'coordinates': polis}
                props = {'ref': ref, 'anio': anio, 'uso': uso, 'viv': viv, 'plantas': plantas.get(ref), 'mun': mun}
                out.write(json.dumps({'type': 'Feature', 'properties': props, 'geometry': geom}, separators=(',', ':')) + '\n')
                total += 1
                if fviv and viv:
                    # Punto representativo (media del anillo exterior) y número de viviendas, para medir accesibilidad.
                    a0 = polis[0][0]
                    fviv.write(f"{sum(p[0] for p in a0) / len(a0):.6f},{sum(p[1] for p in a0) / len(a0):.6f},{viv}\n")
    if fviv:
        fviv.close()
    print(f'{carpeta}: {total} edificios', flush=True)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
