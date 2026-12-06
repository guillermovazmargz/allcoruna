"""Equipamientos y zonas verdes de As Mariñas desde OpenStreetMap, y proximidad por sección censal.

Uso: python equipamientos.py data/  (necesita data/secciones.geojson y data/viviendas.csv)
Escribe:
  data/equipamientos.geojson  puntos (centro de cada edificio o recinto) con categoría
  data/zonas_verdes.geojson   parques públicos de 0,5 ha o más
  data/proximidad.json        por sección: % de viviendas con cada servicio básico cerca
                              (distancias en línea recta) y número medio de servicios a mano
Necesita: pyproj, shapely. Reutiliza overpass() y accesibilidad() de movilidad.py.
"""
import json, os, re, sys
from pyproj import Transformer
from shapely.geometry import LineString, Point, Polygon, mapping
from shapely.ops import polygonize, transform, unary_union
from movilidad import BBOX, accesibilidad, overpass

PUBLICA = re.compile(r'centro de sa[úu]de|centro de salud|punto de atenci[óo]n continuada|\bPAC\b|ambulatorio', re.I)

def categoria(t):
    """(categoría, tipo legible) o None si no interesa."""
    am, le = t.get('amenity'), t.get('leisure')
    if am == 'kindergarten': return 'infantil', 'Escuela infantil'
    if am == 'school': return 'educacion', 'Colegio o instituto'
    if am in ('college', 'university'): return 'educacion', 'Universidad o FP' if am == 'university' else 'Formación profesional / otros estudios'
    if am == 'hospital': return 'salud', 'Hospital'
    if am in ('clinic', 'doctors') or t.get('healthcare') == 'centre':
        return ('salud', 'Centro de salud público') if PUBLICA.search(t.get('name', '')) else ('clinica', 'Clínica o consulta')
    if am == 'pharmacy': return 'farmacia', 'Farmacia'
    if am == 'social_facility':
        return 'social', {'nursing_home': 'Residencia de mayores', 'day_care': 'Centro de día', 'day_centre': 'Centro de día',
                          'group_home': 'Vivienda tutelada / residencia', 'food_bank': 'Banco de alimentos'}.get(t.get('social_facility'), 'Servicio social')
    if am == 'library': return 'cultura', 'Biblioteca'
    if am in ('community_centre', 'social_centre'): return 'cultura', 'Centro cívico o social'
    if am in ('arts_centre', 'theatre'): return 'cultura', 'Teatro o centro cultural'
    if t.get('tourism') == 'museum': return 'cultura', 'Museo'
    if am == 'marketplace': return 'mercado', 'Mercado'
    if le in ('sports_centre', 'stadium'): return 'deporte', 'Instalación deportiva' if le == 'sports_centre' else 'Estadio'
    if le == 'swimming_pool' and t.get('name') and t.get('access') not in ('private', 'customers'):
        return 'deporte', 'Piscina'
    return None

def main(d):
    q = (f'[out:json][timeout:240];('
         f'nwr["amenity"~"^(kindergarten|school|college|university|hospital|clinic|doctors|pharmacy|library|community_centre|social_centre|arts_centre|theatre|social_facility|marketplace)$"]({BBOX});'
         f'nwr["healthcare"="centre"]({BBOX});nwr["tourism"="museum"]({BBOX});'
         f'nwr["leisure"~"^(sports_centre|stadium|swimming_pool)$"]({BBOX}););out center tags;')
    feats, vistos = [], set()
    for e in overpass(q)['elements']:
        t = e.get('tags', {})
        c = categoria(t)
        lon, lat = (e['lon'], e['lat']) if 'lon' in e else (e.get('center', {}).get('lon'), e.get('center', {}).get('lat'))
        if not c or lon is None:
            continue
        clave = (c[0], t.get('name', '').lower(), round(lon, 3), round(lat, 3))   # mismo sitio mapeado como punto y como recinto
        if t.get('name') and clave in vistos:
            continue
        vistos.add(clave)
        feats.append({'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [round(lon, 6), round(lat, 6)]},
                      'properties': {'cat': c[0], 'tipo': c[1], 'nombre': t.get('name', ''),
                                     'operador': t.get('operator', ''), 'osm': f"{e['type'][0]}{e['id']}"}})
    json.dump({'type': 'FeatureCollection', 'features': feats}, open(os.path.join(d, 'equipamientos.geojson'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    from collections import Counter
    print(len(feats), 'equipamientos', dict(Counter(f['properties']['cat'] for f in feats)), flush=True)

    # Parques: polígonos de vías cerradas y de relaciones multipolígono (anillos exteriores)
    a_utm = Transformer.from_crs('EPSG:4326', 'EPSG:25829', always_xy=True).transform
    verdes, verdes_utm = [], []
    for e in overpass(f'[out:json][timeout:240];nwr["leisure"="park"]({BBOX});out geom;')['elements']:
        t = e.get('tags', {})
        if t.get('access') in ('private', 'no'):
            continue
        if e['type'] == 'way' and len(e.get('geometry', [])) >= 4:
            g = Polygon([(p['lon'], p['lat']) for p in e['geometry']])
        elif e['type'] == 'relation':
            lineas = [LineString([(p['lon'], p['lat']) for p in m['geometry']]) for m in e.get('members', [])
                      if m['type'] == 'way' and m.get('role', 'outer') in ('outer', '') and len(m.get('geometry', [])) >= 2]
            g = unary_union(list(polygonize(unary_union(lineas)))) if lineas else None
        else:
            continue
        if g is None or g.is_empty:
            continue
        g = g.buffer(0)
        gu = transform(a_utm, g)
        if gu.area < 5000:
            continue
        verdes_utm.append(gu)
        gs = json.loads(json.dumps(mapping(g.simplify(0.00002, preserve_topology=True))), parse_float=lambda x: round(float(x), 6))
        verdes.append({'type': 'Feature', 'geometry': gs, 'properties': {'nombre': t.get('name', ''), 'ha': round(gu.area / 1e4, 1)}})
    json.dump({'type': 'FeatureCollection', 'features': verdes}, open(os.path.join(d, 'zonas_verdes.geojson'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print(len(verdes), 'parques de 0,5 ha o más', flush=True)

    def pts(*cats, tipo=None):
        return [Point(a_utm(*f['geometry']['coordinates'])) for f in feats
                if f['properties']['cat'] in cats and (tipo is None or f['properties']['tipo'] == tipo)]
    # Los siete servicios básicos de la «ciudad de proximidad», con distancias habituales a pie
    prox = accesibilidad(d, {
        'px_inf': (pts('infantil'), 500),
        'px_esc': (pts('educacion', tipo='Colegio o instituto'), 500),
        'px_sal': (pts('salud'), 1000),
        'px_far': (pts('farmacia'), 500),
        'px_ver': (verdes_utm, 300),
        'px_dep': (pts('deporte'), 1000),
        'px_cul': (pts('cultura'), 1000),
    }, media='px_n')
    json.dump(prox, open(os.path.join(d, 'proximidad.json'), 'w', encoding='utf-8'), separators=(',', ':'))

if __name__ == '__main__':
    main(sys.argv[1])
