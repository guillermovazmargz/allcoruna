"""Renta por sección censal (INE · Atlas de Distribución de Renta de los Hogares) para As Mariñas.

Uso: python renta.py seccionado.zip salida.geojson
Descarga los indicadores del último año de la tabla INE 30989 (provincia de A Coruña),
los une con los contornos de secciones censales del INE y escribe un GeoJSON en WGS84.
Necesita: pyshp, pyproj, shapely.
"""
import io, json, sys, urllib.request, zipfile
import shapefile  # pyshp
from pyproj import CRS, Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform

TABLA = 30989
MUNICIPIOS = {'15030': 'A Coruña', '15005': 'Arteixo', '15031': 'Culleredo', '15017': 'Cambre', '15058': 'Oleiros',
              '15075': 'Sada', '15008': 'Bergondo', '15001': 'Abegondo', '15021': 'Carral'}
CAMPOS = {
    'Renta neta media por persona': 'rnp',
    'Renta neta media por hogar': 'rnh',
    'Media de la renta por unidad de consumo': 'muc',
    'Mediana de la renta por unidad de consumo': 'meduc',
    'Renta bruta media por persona': 'rbp',
    'Renta bruta media por hogar': 'rbh',
}

def renta():
    url = f'https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/{TABLA}?nult=1&tip=AM'
    datos = json.load(urllib.request.urlopen(url, timeout=120))
    res, anio = {}, None
    for s in datos:
        meta = {m['T3_Variable']: m for m in s['MetaData']}
        sec = meta.get('Secciones')
        ind = next((m['Nombre'] for m in s['MetaData'] if m['Nombre'] in CAMPOS), None)
        if not sec or not ind or sec['Codigo'][:5] not in MUNICIPIOS or not s['Data']:
            continue
        d = s['Data'][0]
        anio = d['Anyo']
        if d['Valor'] is not None:
            res.setdefault(sec['Codigo'], {})[CAMPOS[ind]] = round(d['Valor'])
    return res, anio

def main(zip_path, salida):
    valores, anio = renta()
    print(f'INE: {len(valores)} secciones con renta, año {anio}', flush=True)
    z = zipfile.ZipFile(zip_path)
    shp = next(n for n in z.namelist() if n.lower().endswith('.shp') and 'canarias' not in n.lower() and '_cnr' not in n.lower())
    base = shp[:-4]
    r = shapefile.Reader(shp=io.BytesIO(z.read(shp)), dbf=io.BytesIO(z.read(base + '.dbf')), encoding='latin-1')
    prj = z.read(base + '.prj').decode('latin-1')
    tr = Transformer.from_crs(CRS.from_wkt(prj), 'EPSG:4326', always_xy=True).transform
    campos = [f[0] for f in r.fields[1:]]
    print('Campos del seccionado:', campos, flush=True)
    feats, sin = [], 0
    for rec in r.iterShapeRecords():
        p = dict(zip(campos, rec.record))
        cusec = str(p.get('CUSEC', ''))
        if cusec[:5] not in MUNICIPIOS:
            continue
        g = transform(tr, shape(rec.shape.__geo_interface__)).simplify(0.00003, preserve_topology=True)
        v = valores.get(cusec)
        if not v:
            sin += 1
        props = {'cusec': cusec, 'mun': MUNICIPIOS[cusec[:5]], 'dist': cusec[5:7], 'sec': cusec[7:], 'anio': anio}
        props.update(v or {})
        gm = json.loads(json.dumps(mapping(g)), parse_float=lambda x: round(float(x), 5))
        feats.append({'type': 'Feature', 'properties': props, 'geometry': gm})
    with open(salida, 'w', encoding='utf-8') as f:
        json.dump({'type': 'FeatureCollection', 'anio': anio, 'features': feats}, f, ensure_ascii=False, separators=(',', ':'))
    print(f'{len(feats)} secciones escritas, {sin} sin dato de renta', flush=True)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
