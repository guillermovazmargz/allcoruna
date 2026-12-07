"""Actividad económica de As Mariñas desde OpenStreetMap: locales, áreas de actividad e indicadores por sección.

Uso: cd scripts && python actividad.py ../data/  (necesita data/secciones.geojson y data/viviendas.csv)
Escribe:
  data/actividad.geojson     locales (comercio, hostelería, oficinas, talleres, alojamiento) con categoría
  data/areas_actividad.geojson  polígonos industriales, comerciales y de grandes superficies (≥ 1 ha)
  data/actividad.json        por sección: nº de locales, por 1.000 hab y por km², % de hostelería,
                             % de viviendas a menos de 300 m de una tienda de alimentación
Necesita: pyproj, shapely. Reutiliza overpass() y accesibilidad() de movilidad.py.
"""
import json, os, sys
from collections import Counter
from pyproj import Transformer
from shapely.geometry import LineString, Point, Polygon, mapping, shape
from shapely.ops import polygonize, transform, unary_union
from shapely.strtree import STRtree
from movilidad import BBOX, accesibilidad, overpass

ALIMENTACION = {'supermarket', 'convenience', 'bakery', 'butcher', 'greengrocer', 'seafood', 'deli', 'pastry', 'dairy',
                'frozen_food', 'cheese', 'health_food', 'farm', 'food', 'general'}
HOSTELERIA = {'restaurant', 'cafe', 'bar', 'pub', 'fast_food', 'ice_cream', 'nightclub', 'biergarten'}
TALLER = {'car_repair', 'tyres', 'motorcycle_repair', 'car_parts'}

def categoria(t):
    s, am = t.get('shop'), t.get('amenity')
    if am in HOSTELERIA: return 'hosteleria'
    if t.get('tourism') in ('hotel', 'hostel', 'guest_house', 'motel'): return 'alojamiento'
    if s == 'vacant': return 'vacio'
    if s in ALIMENTACION: return 'alimentacion'
    if s in TALLER or t.get('craft'): return 'taller'
    if s: return 'comercio'
    if t.get('office') or am in ('bank', 'post_office'): return 'oficinas'
    return None

def main(d):
    q = (f'[out:json][timeout:240];(nwr["shop"]({BBOX});'
         f'nwr["amenity"~"^(restaurant|cafe|bar|pub|fast_food|ice_cream|nightclub|biergarten|bank|post_office)$"]({BBOX});'
         f'nwr["office"]({BBOX});nwr["craft"]({BBOX});nwr["tourism"~"^(hotel|hostel|guest_house|motel)$"]({BBOX}););out center tags;')
    feats = []
    for e in overpass(q)['elements']:
        t = e.get('tags', {})
        c = categoria(t)
        lon, lat = (e['lon'], e['lat']) if 'lon' in e else (e.get('center', {}).get('lon'), e.get('center', {}).get('lat'))
        if not c or lon is None:
            continue
        clase = next((f'{k}={t[k]}' for k in ('shop', 'amenity', 'tourism', 'office', 'craft') if k in t), '')
        feats.append({'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [round(lon, 6), round(lat, 6)]},
                      'properties': {'cat': c, 'clase': clase, 'nombre': t.get('name', ''), 'osm': f"{e['type'][0]}{e['id']}"}})
    json.dump({'type': 'FeatureCollection', 'features': feats}, open(os.path.join(d, 'actividad.geojson'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print(len(feats), 'locales', dict(Counter(f['properties']['cat'] for f in feats)), flush=True)

    # Áreas de actividad: suelo industrial, comercial y de grandes superficies
    a_utm = Transformer.from_crs('EPSG:4326', 'EPSG:25829', always_xy=True).transform
    areas = []
    for e in overpass(f'[out:json][timeout:240];nwr["landuse"~"^(industrial|commercial|retail)$"]({BBOX});out geom;')['elements']:
        t = e.get('tags', {})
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
        ha = transform(a_utm, g).area / 1e4
        if ha < 1:
            continue
        gs = json.loads(json.dumps(mapping(g.simplify(0.00002, preserve_topology=True))), parse_float=lambda x: round(float(x), 6))
        areas.append({'type': 'Feature', 'geometry': gs, 'properties': {'uso': t['landuse'], 'nombre': t.get('name', ''), 'ha': round(ha, 1)}})
    json.dump({'type': 'FeatureCollection', 'features': areas}, open(os.path.join(d, 'areas_actividad.geojson'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print(len(areas), 'áreas de actividad de 1 ha o más', dict(Counter(a['properties']['uso'] for a in areas)), flush=True)

    # Locales por sección censal (punto en polígono)
    secc = json.load(open(os.path.join(d, 'secciones.geojson'), encoding='utf-8'))['features']
    polis = [shape(f['geometry']) for f in secc]
    arbol = STRtree(polis)
    cuenta = {f['properties']['cusec']: Counter() for f in secc}
    for f in feats:
        pt = Point(f['geometry']['coordinates'])
        i = next((i for i in arbol.query(pt) if polis[i].contains(pt)), None)
        if i is not None:
            cuenta[secc[i]['properties']['cusec']][f['properties']['cat']] += 1
    pts = [Point(a_utm(*f['geometry']['coordinates'])) for f in feats if f['properties']['cat'] == 'alimentacion']
    acc = accesibilidad(d, {'px_ali': (pts, 300)})
    res = {}
    for f in secc:
        p, c = f['properties'], cuenta[f['properties']['cusec']]
        n = sum(v for k, v in c.items() if k != 'vacio')
        r = res[p['cusec']] = {'act_n': n, 'act_km2': round(n / p['km2']) if p.get('km2') else None}
        if p.get('pob'):
            r['act_hab'] = round(1000 * n / p['pob'], 1)
        if n:
            r['act_host'] = round(100 * c['hosteleria'] / n, 1)
        if p['cusec'] in acc:
            r['px_ali'] = acc[p['cusec']]['px_ali']
    json.dump(res, open(os.path.join(d, 'actividad.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    print(len(res), 'secciones con indicadores de actividad', flush=True)

if __name__ == '__main__':
    main(sys.argv[1])
