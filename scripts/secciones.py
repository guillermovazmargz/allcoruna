"""Secciones censales de As Mariñas con indicadores del INE (Atlas de Distribución de Renta de los Hogares).

Uso: python secciones.py seccionado.zip salida.geojson
Une tres tablas del INE para la provincia de A Coruña (último año disponible) con los contornos
de secciones censales del INE, calcula superficie y densidad y escribe un GeoJSON en WGS84.
  30989 Indicadores de renta media y mediana
  30997 Indicadores demográficos
  30990 Distribución por fuente de ingresos
Necesita: pyshp, pyproj, shapely.
"""
import io, json, sys, urllib.request, zipfile
import shapefile  # pyshp
from pyproj import CRS, Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform

MUNICIPIOS = {'15030': 'A Coruña', '15005': 'Arteixo', '15031': 'Culleredo', '15017': 'Cambre', '15058': 'Oleiros',
              '15075': 'Sada', '15008': 'Bergondo', '15001': 'Abegondo', '15021': 'Carral'}
# tabla -> {texto del concepto en el INE: clave corta}
TABLAS = {
    30989: {'Renta neta media por persona': 'rnp', 'Renta neta media por hogar': 'rnh',
            'Media de la renta por unidad de consumo': 'muc', 'Mediana de la renta por unidad de consumo': 'meduc',
            'Renta bruta media por persona': 'rbp', 'Renta bruta media por hogar': 'rbh'},
    30997: {'Población': 'pob', 'Edad media de la población': 'edad', 'Porcentaje de población menor de 18 años': 'p18',
            'Porcentaje de población de 65 y más años': 'p65', 'Tamaño medio del hogar': 'hog',
            'Porcentaje de hogares unipersonales': 'unip', 'Porcentaje de población española': 'pesp'},
    30990: {'Fuente de ingreso: salario': 'fsal', 'Fuente de ingreso: pensiones': 'fpen',
            'Fuente de ingreso: prestaciones por desempleo': 'fdes', 'Fuente de ingreso: otras prestaciones': 'fotp',
            'Fuente de ingreso: otros ingresos': 'foti'},
}

def leer_tabla(tabla, conceptos, res):
    url = f'https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/{tabla}?nult=1&tip=AM'
    datos = json.load(urllib.request.urlopen(url, timeout=180))
    anio = None
    for s in datos:
        sec = next((m for m in s['MetaData'] if m['T3_Variable'] == 'Secciones'), None)
        clave = next((conceptos[m['Nombre']] for m in s['MetaData'] if m['Nombre'] in conceptos), None)
        if not sec or not clave or sec['Codigo'][:5] not in MUNICIPIOS or not s['Data']:
            continue
        d = s['Data'][0]
        anio = d['Anyo']
        if d['Valor'] is not None:
            v = d['Valor']
            res.setdefault(sec['Codigo'], {})[clave] = round(v) if abs(v) >= 100 else round(v, 1)
    print(f'INE tabla {tabla}: año {anio}', flush=True)
    return anio

def main(zip_path, salida):
    valores, anios = {}, {}
    for t, conceptos in TABLAS.items():
        anios[t] = leer_tabla(t, conceptos, valores)
    print(f'{len(valores)} secciones con datos', flush=True)
    z = zipfile.ZipFile(zip_path)
    shp = next(n for n in z.namelist() if n.lower().endswith('.shp') and 'canarias' not in n.lower() and '_cnr' not in n.lower())
    base = shp[:-4]
    r = shapefile.Reader(shp=io.BytesIO(z.read(shp)), dbf=io.BytesIO(z.read(base + '.dbf')), encoding='latin-1')
    crs = CRS.from_wkt(z.read(base + '.prj').decode('latin-1'))
    a_utm = Transformer.from_crs(crs, 'EPSG:25829', always_xy=True).transform   # para medir superficie
    a_geo = Transformer.from_crs(crs, 'EPSG:4326', always_xy=True).transform
    campos = [f[0] for f in r.fields[1:]]
    feats, sin = [], 0
    for rec in r.iterShapeRecords():
        p = dict(zip(campos, rec.record))
        cusec = str(p.get('CUSEC', ''))
        if cusec[:5] not in MUNICIPIOS:
            continue
        g0 = shape(rec.shape.__geo_interface__)
        km2 = transform(a_utm, g0).area / 1e6
        g = transform(a_geo, g0).simplify(0.00003, preserve_topology=True)
        v = valores.get(cusec, {})
        if not v:
            sin += 1
        props = {'cusec': cusec, 'mun': MUNICIPIOS[cusec[:5]], 'dist': cusec[5:7], 'sec': cusec[7:], 'km2': round(km2, 3)}
        props.update(v)
        if v.get('pob') and km2 > 0:
            props['dens'] = round(v['pob'] / km2)
        gm = json.loads(json.dumps(mapping(g)), parse_float=lambda x: round(float(x), 5))
        feats.append({'type': 'Feature', 'properties': props, 'geometry': gm})
    with open(salida, 'w', encoding='utf-8') as f:
        json.dump({'type': 'FeatureCollection', 'anio': max(a for a in anios.values() if a), 'anios': anios, 'features': feats},
                  f, ensure_ascii=False, separators=(',', ':'))
    print(f'{len(feats)} secciones escritas, {sin} sin datos', flush=True)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
