"""Transporte público de As Mariñas desde OpenStreetMap y accesibilidad por sección censal.

Uso: python movilidad.py data/  (necesita data/secciones.geojson y data/viviendas.csv)
Escribe:
  data/bus_lineas.geojson  rutas de bus (urbanas de Tranvías y metropolitanas) con su geometría
  data/paradas.geojson     paradas de bus
  data/tren.geojson        estaciones y apeaderos de tren
  data/cobertura.json      por sección: % de viviendas a menos de 300 m de una parada de bus
                           (cualquiera y solo urbano) y a menos de 800 m de una estación de tren
Distancias en línea recta (no por la red de calles). Necesita: pyproj, shapely.
"""
import csv, json, os, sys, time, urllib.parse, urllib.request
from pyproj import Transformer
from shapely.geometry import Point, shape
from shapely.strtree import STRtree

BBOX = '43.17,-8.62,43.43,-8.17'
OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter',
            'https://overpass.kumi.systems/api/interpreter', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter']
UA = {'User-Agent': 'allcoruna-atlas (GitHub Actions)'}

def overpass(q):
    for intento in range(5):
        for url in OVERPASS:
            try:
                req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': q}).encode(), headers=UA)
                d = json.load(urllib.request.urlopen(req, timeout=300))
                if 'error' in d.get('remark', '').lower():   # respuesta cortada por tiempo o memoria
                    raise RuntimeError(d['remark'])
                return d
            except Exception as e:
                print('Overpass falló:', url, e, flush=True)
        time.sleep(20 * 2 ** intento)
    raise SystemExit('Overpass no responde')

def es_urbano(t):
    return 'tranv' in (t.get('operator', '') + t.get('network', '')).lower()

def main(d):
    rutas = overpass(f'[out:json][timeout:240];rel["type"="route"]["route"="bus"]({BBOX});out geom tags;')
    feats = []
    for r in rutas['elements']:
        t = r.get('tags', {})
        lineas = [[[p['lon'], p['lat']] for p in m['geometry']] for m in r.get('members', [])
                  if m['type'] == 'way' and m.get('geometry')]
        if not lineas:
            continue
        feats.append({'type': 'Feature', 'geometry': {'type': 'MultiLineString', 'coordinates': [[[round(x, 5), round(y, 5)] for x, y in l] for l in lineas]},
                      'properties': {'ref': t.get('ref', ''), 'nombre': t.get('name', ''), 'operador': t.get('operator', ''),
                                     'desde': t.get('from', ''), 'hasta': t.get('to', ''), 'color': t.get('colour', ''),
                                     'urbano': es_urbano(t)}})
    json.dump({'type': 'FeatureCollection', 'features': feats}, open(os.path.join(d, 'bus_lineas.geojson'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(feats), 'rutas de bus', flush=True)

    # Paradas: con qué rutas (urbanas o no) están relacionadas
    pq = overpass(f'[out:json][timeout:240];(node["highway"="bus_stop"]({BBOX});node["public_transport"="platform"]["bus"="yes"]({BBOX}););out body;')
    urb_nodos, lineas_nodo = set(), {}
    for r in rutas['elements']:
        t = r.get('tags', {})
        for m in r.get('members', []):
            if m['type'] == 'node':
                lineas_nodo.setdefault(m['ref'], set()).add(t.get('ref', '?'))
                if es_urbano(t):
                    urb_nodos.add(m['ref'])
    paradas = []
    for n in pq['elements']:
        if n['type'] != 'node':
            continue
        t = n.get('tags', {})
        paradas.append({'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [round(n['lon'], 6), round(n['lat'], 6)]},
                        'properties': {'nombre': t.get('name', ''), 'urbano': n['id'] in urb_nodos,
                                       'lineas': ' · '.join(sorted(lineas_nodo.get(n['id'], []), key=lambda s: (len(s), s)))}})
    json.dump({'type': 'FeatureCollection', 'features': paradas}, open(os.path.join(d, 'paradas.geojson'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(paradas), 'paradas,', sum(p['properties']['urbano'] for p in paradas), 'de bus urbano', flush=True)

    tq = overpass(f'[out:json][timeout:120];(node["railway"~"^(station|halt)$"]({BBOX});node["public_transport"="station"]["train"="yes"]({BBOX}););out body;')
    tren, vistos = [], set()
    for n in tq['elements']:
        t = n.get('tags', {})
        if t.get('station') in ('subway', 'light_rail') or t.get('usage') == 'tourism' or t.get('railway') == 'disused_station':
            continue
        nombre = t.get('name', '')
        if nombre in vistos:
            continue
        vistos.add(nombre)
        tren.append({'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [n['lon'], n['lat']]},
                     'properties': {'nombre': nombre, 'tipo': 'apeadero' if t.get('railway') == 'halt' else 'estación'}})
    json.dump({'type': 'FeatureCollection', 'features': tren}, open(os.path.join(d, 'tren.geojson'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(tren), 'estaciones de tren', flush=True)

    # Accesibilidad: viviendas de cada sección cerca de una parada / estación
    a_utm = Transformer.from_crs('EPSG:4326', 'EPSG:25829', always_xy=True).transform
    def pts(fs, filtro=lambda p: True):
        return [Point(a_utm(*f['geometry']['coordinates'])) for f in fs if filtro(f['properties'])]
    capas = {'bus': (pts(paradas), 300), 'urb': (pts(paradas, lambda p: p['urbano']), 300), 'tren': (pts(tren), 800)}
    arboles = {k: (STRtree(v[0]), v[1]) for k, v in capas.items() if v[0]}
    print({k: len(v[0]) for k, v in capas.items()}, 'puntos para accesibilidad', flush=True)
    secc = json.load(open(os.path.join(d, 'secciones.geojson'), encoding='utf-8'))['features']
    from shapely.ops import transform as tr
    polis = [tr(a_utm, shape(f['geometry'])) for f in secc]
    arbol_secc = STRtree(polis)
    acum = {f['properties']['cusec']: {'viv': 0, 'bus': 0, 'urb': 0, 'tren': 0} for f in secc}
    with open(os.path.join(d, 'viviendas.csv'), encoding='utf-8') as fh:
        for lon, lat, viv in csv.reader(fh):
            pt = Point(a_utm(float(lon), float(lat))); viv = int(viv)
            idx = [i for i in arbol_secc.query(pt) if polis[i].contains(pt)]
            if not idx:
                continue
            a = acum[secc[idx[0]]['properties']['cusec']]
            a['viv'] += viv
            for k, (arbol, dist) in arboles.items():
                if len(arbol.query(pt, predicate='dwithin', distance=dist)):
                    a[k] += viv
    cob = {c: {'viv_cat': a['viv'], 'cob_bus': round(100 * a['bus'] / a['viv'], 1), 'cob_urb': round(100 * a['urb'] / a['viv'], 1),
               'cob_tren': round(100 * a['tren'] / a['viv'], 1)} for c, a in acum.items() if a['viv']}
    json.dump(cob, open(os.path.join(d, 'cobertura.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    tot = sum(a['viv'] for a in acum.values())
    print(f"Cobertura: {len(cob)} secciones; viviendas a <300 m de bus {100 * sum(a['bus'] for a in acum.values()) / tot:.1f} %, "
          f"a <800 m de tren {100 * sum(a['tren'] for a in acum.values()) / tot:.1f} %", flush=True)

if __name__ == '__main__':
    main(sys.argv[1])
