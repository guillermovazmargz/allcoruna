// Catálogo de capas de AllCoruña.
// Cada capa: id, nombre, grupo, tipo (wmts | wms | xyz), url, opciones, fuente, licencia, notas.
// Para añadir una capa nueva basta con añadir un objeto aquí.
window.CAPAS = [
  // ---------- Base ----------
  {
    id: 'pnoa', nombre: 'Ortofoto PNOA actual', grupo: 'Base', base: true,
    tipo: 'xyz',
    url: 'https://www.ign.es/wmts/pnoa-ma?request=GetTile&service=WMTS&VERSION=1.0.0&Layer=OI.OrthoimageCoverage&Style=default&Format=image/jpeg&TileMatrixSet=GoogleMapsCompatible&TileMatrix={z}&TileRow={y}&TileCol={x}',
    opciones: { maxZoom: 20, maxNativeZoom: 19 },
    fuente: 'IGN · PNOA máxima actualidad', licencia: 'CC BY 4.0 scne.es'
  },
  {
    id: 'ignbase', nombre: 'Mapa base IGN', grupo: 'Base', base: true,
    tipo: 'xyz',
    url: 'https://www.ign.es/wmts/ign-base?request=GetTile&service=WMTS&VERSION=1.0.0&Layer=IGNBaseTodo&Style=default&Format=image/png&TileMatrixSet=GoogleMapsCompatible&TileMatrix={z}&TileRow={y}&TileCol={x}',
    opciones: { maxZoom: 20, maxNativeZoom: 17 },
    fuente: 'IGN · Mapa base', licencia: 'CC BY 4.0 scne.es'
  },
  {
    id: 'osm', nombre: 'OpenStreetMap', grupo: 'Base', base: true,
    tipo: 'xyz', url: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
    opciones: { maxZoom: 20, maxNativeZoom: 19 },
    fuente: 'OpenStreetMap', licencia: 'ODbL © colaboradores de OSM'
  },

  // ---------- Vuelos históricos ----------
  {
    id: 'ams1956', nombre: 'Vuelo americano 1956-57', grupo: 'Vuelos históricos',
    tipo: 'wms', url: 'https://www.ign.es/wms/pnoa-historico',
    opciones: { layers: 'AMS_1956-1957', format: 'image/jpeg', maxZoom: 20 },
    fuente: 'IGN · PNOA histórico (vuelo AMS serie B)', licencia: 'CC BY 4.0 scne.es'
  },
  {
    id: 'inter7386', nombre: 'Interministerial 1973-86', grupo: 'Vuelos históricos',
    tipo: 'wms', url: 'https://www.ign.es/wms/pnoa-historico',
    opciones: { layers: 'Interministerial_1973-1986', format: 'image/jpeg', maxZoom: 20 },
    fuente: 'IGN · PNOA histórico', licencia: 'CC BY 4.0 scne.es'
  },
  {
    id: 'nac8186', nombre: 'Nacional 1981-86', grupo: 'Vuelos históricos',
    tipo: 'wms', url: 'https://www.ign.es/wms/pnoa-historico',
    opciones: { layers: 'Nacional_1981-1986', format: 'image/jpeg', maxZoom: 20 },
    fuente: 'IGN · PNOA histórico', licencia: 'CC BY 4.0 scne.es'
  },
  ...['2004', '2008', '2014', '2020', '2023'].map(a => ({
    id: 'pnoa' + a, nombre: 'PNOA ' + a, grupo: 'Vuelos históricos',
    tipo: 'wms', url: 'https://www.ign.es/wms/pnoa-historico',
    opciones: { layers: 'PNOA' + a, format: 'image/jpeg', maxZoom: 20 },
    fuente: 'IGN · PNOA histórico', licencia: 'CC BY 4.0 scne.es'
  })),

  // ---------- Catastro ----------
  {
    id: 'parcelas', nombre: 'Parcelas catastrales', grupo: 'Catastro', overlay: true,
    tipo: 'wms', url: 'https://ovc.catastro.meh.es/cartografia/INSPIRE/spadgcwms.aspx',
    opciones: { layers: 'CP.CadastralParcel', format: 'image/png', transparent: true, tileSize: 512, zoomOffset: -1, minZoom: 15, maxZoom: 20 },
    fuente: 'Dirección General del Catastro · INSPIRE', licencia: 'Uso libre citando la fuente'
  },
  {
    id: 'edificios', nombre: 'Edificios catastrales', grupo: 'Catastro', overlay: true,
    tipo: 'wms', url: 'https://ovc.catastro.meh.es/cartografia/INSPIRE/spadgcwms.aspx',
    opciones: { layers: 'BU.Building', format: 'image/png', transparent: true, tileSize: 512, zoomOffset: -1, opacity: 0.6, minZoom: 15, maxZoom: 20 },
    fuente: 'Dirección General del Catastro · INSPIRE', licencia: 'Uso libre citando la fuente'
  },

  {
    id: 'edad', nombre: 'Edad de la edificación', grupo: 'Catastro', overlay: true, leyenda: 'edad',
    tipo: 'pmtiles', url: 'data/edificios.pmtiles',
    opciones: { opacity: 0.85, minZoom: 12, maxZoom: 20 },
    fuente: 'Catastro · INSPIRE Edificios (descarga por concello), procesado en GitHub Actions', licencia: 'Uso libre citando la fuente'
  },

  // ---------- Planeamiento: PXOM A Coruña 2013 (solo término municipal de A Coruña) ----------
  {
    id: 'pxom_reg', nombre: 'A Coruña · Régimen del suelo', grupo: 'Planeamiento', overlay: true, consulta: true,
    tipo: 'arcgis', url: 'https://ide.coruna.gal/server/rest/services/Publica/PGM13_WMS_02REG/MapServer',
    opciones: { opacity: 0.7, minZoom: 12, maxZoom: 20 },
    fuente: 'Concello da Coruña · PXOM 2013 (IDE Coruña)', licencia: 'Uso libre citando la fuente'
  },
  {
    id: 'pxom_zon', nombre: 'A Coruña · Calificación y normas zonales', grupo: 'Planeamiento', overlay: true, consulta: true,
    tipo: 'arcgis', url: 'https://ide.coruna.gal/server/rest/services/Publica/PGM13_WMS_06ZON/MapServer',
    opciones: { opacity: 0.7, minZoom: 12, maxZoom: 20 },
    fuente: 'Concello da Coruña · PXOM 2013 (IDE Coruña)', licencia: 'Uso libre citando la fuente'
  },
  {
    id: 'pxom_ego', nombre: 'A Coruña · Estructura general y orgánica', grupo: 'Planeamiento', overlay: true, consulta: true,
    tipo: 'arcgis', url: 'https://ide.coruna.gal/server/rest/services/Publica/PGM13_WMS_01EGO/MapServer',
    opciones: { opacity: 0.7, minZoom: 12, maxZoom: 20 },
    fuente: 'Concello da Coruña · PXOM 2013 (IDE Coruña)', licencia: 'Uso libre citando la fuente'
  },
  {
    id: 'pxom_cat', nombre: 'A Coruña · Catálogo de patrimonio', grupo: 'Planeamiento', overlay: true, consulta: true,
    tipo: 'arcgis', url: 'https://ide.coruna.gal/server/rest/services/Publica/PGM13_WMS_10CATAL/MapServer',
    opciones: { opacity: 0.7, minZoom: 12, maxZoom: 20 },
    fuente: 'Concello da Coruña · PXOM 2013 (IDE Coruña)', licencia: 'Uso libre citando la fuente'
  },
  {
    id: 'pxom_serv', nombre: 'A Coruña · Servidumbres', grupo: 'Planeamiento', overlay: true, consulta: true,
    tipo: 'arcgis', url: 'https://ide.coruna.gal/server/rest/services/Publica/PGM13_WMS_08SERV/MapServer',
    opciones: { opacity: 0.7, minZoom: 12, maxZoom: 20 },
    fuente: 'Concello da Coruña · PXOM 2013 (IDE Coruña)', licencia: 'Uso libre citando la fuente'
  },

  // ---------- Planeamiento del resto de concellos: SIOTUGA (Xunta de Galicia) ----------
  {
    id: 'siot_clas', nombre: 'Resto de concellos · Clasificación del suelo', grupo: 'Planeamiento', overlay: true, leyenda: 'siotuga',
    tipo: 'siotuga', parte: 'clas',
    opciones: { opacity: 0.7, minZoom: 11, maxZoom: 20 },
    fuente: 'Xunta de Galicia · SIOTUGA, planeamiento vigente homogeneizado', licencia: 'Uso libre citando la fuente'
  },
  {
    id: 'siot_pord', nombre: 'Resto de concellos · Planos de ordenación (escaneados)', grupo: 'Planeamiento', overlay: true,
    tipo: 'siotuga', parte: 'pord',
    opciones: { opacity: 0.85, minZoom: 13, maxZoom: 20 },
    fuente: 'Xunta de Galicia · SIOTUGA, planos de ordenación aprobados', licencia: 'Uso libre citando la fuente'
  },

  // ---------- Sociedad ----------
  {
    id: 'renta', nombre: 'Secciones censales · indicadores (población, renta, transporte, servicios, actividad)', grupo: 'Sociedad', overlay: true, leyenda: 'renta',
    tipo: 'renta', url: 'data/secciones.geojson',
    opciones: { opacity: 0.75 },
    fuente: 'INE · Atlas de Distribución de Renta de los Hogares (renta, demografía y fuentes de ingreso) + contornos de secciones censales', licencia: 'Uso libre citando al INE'
  },

  // ---------- Movilidad ----------
  {
    id: 'bus_urb', nombre: 'Bus urbano · líneas de Tranvías', grupo: 'Movilidad', overlay: true,
    tipo: 'geojson', estilo: 'bus', filtro: 'urbano', url: 'data/bus_lineas.geojson',
    opciones: { opacity: 0.85 },
    fuente: 'OpenStreetMap · rutas de bus (actualizado cada semana)', licencia: 'ODbL'
  },
  {
    id: 'bus_met', nombre: 'Bus metropolitano · líneas', grupo: 'Movilidad', overlay: true,
    tipo: 'geojson', estilo: 'bus', filtro: 'metro', url: 'data/bus_lineas.geojson',
    opciones: { opacity: 0.8 },
    fuente: 'OpenStreetMap · rutas de bus (actualizado cada semana)', licencia: 'ODbL'
  },
  {
    id: 'paradas', nombre: 'Paradas de bus', grupo: 'Movilidad', overlay: true,
    tipo: 'geojson', estilo: 'parada', url: 'data/paradas.geojson',
    opciones: { opacity: 1, minZoom: 15 },
    fuente: 'OpenStreetMap · paradas de bus', licencia: 'ODbL'
  },
  {
    id: 'tren', nombre: 'Estaciones de tren', grupo: 'Movilidad', overlay: true,
    tipo: 'geojson', estilo: 'tren', url: 'data/tren.geojson',
    opciones: { opacity: 1 },
    fuente: 'OpenStreetMap · estaciones y apeaderos', licencia: 'ODbL'
  },
  {
    id: 'bici', nombre: 'BiciCoruña · bicis libres ahora', grupo: 'Movilidad', overlay: true, leyenda: 'bici',
    tipo: 'gbfs', url: 'https://acoruna.publicbikesystem.net/customer/gbfs/v2/gl/',
    opciones: { opacity: 1 },
    fuente: 'BiciCoruña · datos abiertos GBFS en tiempo real', licencia: 'Datos abiertos del Concello da Coruña'
  },
  {
    id: 'ciclo', nombre: 'A Coruña · Red ciclable', grupo: 'Movilidad', overlay: true,
    tipo: 'arcgis', capas: '4,5,6,7,8', consulta: false,
    url: 'https://ide.coruna.gal/server/rest/services/Publica/MOV_WMS_REDCICLABLEEXISTENTE/MapServer',
    opciones: { opacity: 0.9, maxZoom: 20 },
    fuente: 'Concello da Coruña · IDE, red ciclable existente y en ejecución', licencia: 'Datos abiertos del Concello da Coruña'
  },

  // ---------- Equipamientos ----------
  {
    id: 'equip', nombre: 'Equipamientos y servicios', grupo: 'Equipamientos', overlay: true,
    tipo: 'geojson', categorias: 'EQUIP', url: 'data/equipamientos.geojson',
    opciones: { opacity: 1 },
    fuente: 'OpenStreetMap · colegios, salud, farmacias, cultura, deporte, servicios sociales (actualizado cada semana)', licencia: 'ODbL'
  },
  {
    id: 'verdes', nombre: 'Parques y zonas verdes públicas (≥ 0,5 ha)', grupo: 'Equipamientos', overlay: true,
    tipo: 'geojson', estilo: 'verde', url: 'data/zonas_verdes.geojson',
    opciones: { opacity: 0.8 },
    fuente: 'OpenStreetMap · parques (leisure=park)', licencia: 'ODbL'
  },

  // ---------- Actividad económica ----------
  {
    id: 'activ', nombre: 'Locales: comercio, hostelería, oficinas', grupo: 'Actividad económica', overlay: true,
    tipo: 'geojson', categorias: 'ACTIV', radio: 4, url: 'data/actividad.geojson',
    opciones: { opacity: 0.95, minZoom: 13 },
    fuente: 'OpenStreetMap · comercios, bares y restaurantes, oficinas, talleres y hoteles (actualizado cada semana)', licencia: 'ODbL'
  },
  {
    id: 'areas', nombre: 'Polígonos industriales y áreas comerciales', grupo: 'Actividad económica', overlay: true, leyenda: 'area',
    tipo: 'geojson', estilo: 'area', url: 'data/areas_actividad.geojson',
    opciones: { opacity: 0.9 },
    fuente: 'OpenStreetMap · usos del suelo industrial, comercial y de grandes superficies (≥ 1 ha)', licencia: 'ODbL'
  },
  {
    id: 'usos', nombre: 'Uso principal de cada edificio', grupo: 'Actividad económica', overlay: true, leyenda: 'usos',
    tipo: 'pmtiles', colorear: 'uso', url: 'data/edificios.pmtiles',
    opciones: { opacity: 0.85, minZoom: 12, maxZoom: 20 },
    fuente: 'Catastro · INSPIRE Edificios, uso principal', licencia: 'Uso libre citando la fuente'
  },

  // ---------- Territorio ----------
  {
    id: 'limites', nombre: 'Límites municipales', grupo: 'Territorio', overlay: true, activa: true,
    tipo: 'wms', url: 'https://www.ign.es/wms-inspire/unidades-administrativas',
    opciones: { layers: 'AU.AdministrativeBoundary', format: 'image/png', transparent: true, maxZoom: 20 },
    fuente: 'IGN · Unidades administrativas', licencia: 'CC BY 4.0 scne.es'
  },
  {
    id: 'relieve', nombre: 'Relieve (MDT)', grupo: 'Territorio', overlay: true,
    tipo: 'wms', url: 'https://servicios.idee.es/wms-inspire/mdt',
    opciones: { layers: 'EL.ElevationGridCoverage', format: 'image/png', transparent: true, opacity: 0.55, maxZoom: 20 },
    fuente: 'IGN · MDT (IDEE)', licencia: 'CC BY 4.0 scne.es'
  },
  {
    id: 'curvas', nombre: 'Curvas de nivel', grupo: 'Territorio', overlay: true,
    tipo: 'wms', url: 'https://servicios.idee.es/wms-inspire/mdt',
    opciones: { layers: 'EL.ContourLine', format: 'image/png', transparent: true, minZoom: 13, maxZoom: 20 },
    fuente: 'IGN · MDT (IDEE)', licencia: 'CC BY 4.0 scne.es'
  }
];

// Concellos del Consorcio As Mariñas (centro aproximado y zoom).
window.CONCELLOS = [
  { n: 'A Coruña', c: [43.3623, -8.4115], z: 13 },
  { n: 'Arteixo', c: [43.3045, -8.5075], z: 13 },
  { n: 'Culleredo', c: [43.2885, -8.3885], z: 13 },
  { n: 'Cambre', c: [43.2935, -8.3435], z: 13 },
  { n: 'Oleiros', c: [43.3335, -8.3155], z: 13 },
  { n: 'Sada', c: [43.3565, -8.2575], z: 14 },
  { n: 'Bergondo', c: [43.3165, -8.2335], z: 13 },
  { n: 'Abegondo', c: [43.2135, -8.2875], z: 13 },
  { n: 'Carral', c: [43.2285, -8.3555], z: 13 }
];

// Clases de año de construcción para la capa «Edad de la edificación».
window.EDAD = [
  { hasta: 1899, color: '#4a1942', txt: 'Antes de 1900' },
  { hasta: 1939, color: '#8e2c50', txt: '1900–1939' },
  { hasta: 1959, color: '#c8463d', txt: '1940–1959' },
  { hasta: 1979, color: '#ec8a33', txt: '1960–1979' },
  { hasta: 1999, color: '#f6cf4f', txt: '1980–1999' },
  { hasta: 2009, color: '#7fcdbb', txt: '2000–2009' },
  { hasta: 9999, color: '#2c7fb8', txt: 'Desde 2010' }
];
window.USOS = { residential: 'Residencial', agriculture: 'Agrario', industrial: 'Industrial', publicServices: 'Equipamiento público', retail: 'Comercial', office: 'Oficinas' };

// Indicadores por sección censal (INE ADRH). g = grupo, u = unidad.
window.IND = {
  pob:  { n: 'Población', g: 'Población', u: 'hab' },
  dens: { n: 'Densidad', g: 'Población', u: 'hab/km²' },
  edad: { n: 'Edad media', g: 'Población', u: 'años' },
  p18:  { n: 'Menores de 18 años', g: 'Población', u: '%' },
  p65:  { n: 'Mayores de 65 años', g: 'Población', u: '%' },
  pesp: { n: 'Población de nacionalidad española', g: 'Población', u: '%' },
  hog:  { n: 'Tamaño medio del hogar', g: 'Población', u: 'pers.' },
  unip: { n: 'Hogares unipersonales', g: 'Población', u: '%' },
  rnp:  { n: 'Renta neta media por persona', g: 'Renta', u: '€' },
  rnh:  { n: 'Renta neta media por hogar', g: 'Renta', u: '€' },
  muc:  { n: 'Renta media por unidad de consumo', g: 'Renta', u: '€' },
  meduc:{ n: 'Mediana por unidad de consumo', g: 'Renta', u: '€' },
  rbp:  { n: 'Renta bruta media por persona', g: 'Renta', u: '€' },
  rbh:  { n: 'Renta bruta media por hogar', g: 'Renta', u: '€' },
  fsal: { n: 'Ingresos por salarios', g: 'Fuentes de ingreso', u: '%' },
  fpen: { n: 'Ingresos por pensiones', g: 'Fuentes de ingreso', u: '%' },
  fdes: { n: 'Ingresos por prestaciones de desempleo', g: 'Fuentes de ingreso', u: '%' },
  fotp: { n: 'Ingresos por otras prestaciones', g: 'Fuentes de ingreso', u: '%' },
  foti: { n: 'Otros ingresos (capital, actividad…)', g: 'Fuentes de ingreso', u: '%' },
  cob_bus: { n: 'Viviendas a menos de 300 m de una parada de bus', g: 'Transporte público', u: '%' },
  cob_urb: { n: 'Viviendas a menos de 300 m de una parada de bus urbano', g: 'Transporte público', u: '%' },
  cob_tren:{ n: 'Viviendas a menos de 800 m de una estación de tren', g: 'Transporte público', u: '%' },
  px_n:    { n: 'Servicios básicos a mano (de 7)', g: 'Proximidad a servicios', u: 'de 7' },
  px_inf:  { n: 'Viviendas a menos de 500 m de una escuela infantil', g: 'Proximidad a servicios', u: '%' },
  px_esc:  { n: 'Viviendas a menos de 500 m de un colegio o instituto', g: 'Proximidad a servicios', u: '%' },
  px_sal:  { n: 'Viviendas a menos de 1 km de un centro de salud u hospital', g: 'Proximidad a servicios', u: '%' },
  px_far:  { n: 'Viviendas a menos de 500 m de una farmacia', g: 'Proximidad a servicios', u: '%' },
  px_ver:  { n: 'Viviendas a menos de 300 m de un parque', g: 'Proximidad a servicios', u: '%' },
  px_dep:  { n: 'Viviendas a menos de 1 km de una instalación deportiva', g: 'Proximidad a servicios', u: '%' },
  px_cul:  { n: 'Viviendas a menos de 1 km de biblioteca o centro cívico', g: 'Proximidad a servicios', u: '%' },
  act_n:   { n: 'Locales (comercio, hostelería, oficinas…)', g: 'Actividad económica', u: 'locales' },
  act_km2: { n: 'Locales por km²', g: 'Actividad económica', u: 'loc/km²' },
  act_hab: { n: 'Locales por 1.000 habitantes', g: 'Actividad económica', u: 'loc/1000 hab' },
  act_host:{ n: 'Peso de la hostelería entre los locales', g: 'Actividad económica', u: '%' },
  px_ali:  { n: 'Viviendas a menos de 300 m de una tienda de alimentación', g: 'Actividad económica', u: '%' }
};
// Categorías de equipamientos (scripts/equipamientos.py)
window.EQUIP = {
  educacion: { n: 'Colegios, institutos, universidad', color: '#377eb8' },
  infantil:  { n: 'Escuelas infantiles', color: '#f781bf' },
  salud:     { n: 'Centros de salud públicos y hospitales', color: '#e41a1c' },
  clinica:   { n: 'Clínicas y consultas privadas', color: '#6d6d6d' },
  farmacia:  { n: 'Farmacias', color: '#00a19a' },
  social:    { n: 'Residencias y servicios sociales', color: '#984ea3' },
  cultura:   { n: 'Bibliotecas, centros cívicos, cultura', color: '#ff7f00' },
  deporte:   { n: 'Instalaciones deportivas', color: '#a65628' },
  mercado:   { n: 'Mercados', color: '#ffd92f' }
};
window.ACTIV = {
  alimentacion: { n: 'Alimentación (súper, panadería, frutería…)', color: '#2ca02c' },
  comercio:     { n: 'Otro comercio', color: '#1f77b4' },
  hosteleria:   { n: 'Bares, cafeterías y restaurantes', color: '#ff7f0e' },
  alojamiento:  { n: 'Hoteles y pensiones', color: '#e377c2' },
  oficinas:     { n: 'Oficinas, bancos y servicios', color: '#9467bd' },
  taller:       { n: 'Talleres y oficios', color: '#8c564b' },
  vacio:        { n: 'Locales vacíos (mapeados)', color: '#7f7f7f' }
};
window.USO_COL = { residential: '#f2d38a', retail: '#e41a1c', office: '#377eb8', industrial: '#6a3d9a', publicServices: '#33a02c', agriculture: '#b15928' };
window.AREA_COL = { industrial: '#6a3d9a', commercial: '#377eb8', retail: '#e41a1c' };
window.AREA_TXT = { industrial: 'Industrial', commercial: 'Oficinas y servicios', retail: 'Comercial / gran superficie' };
window.RAMPA_RENTA = ['#f1eef6', '#d0d1e6', '#a6bddb', '#74a9cf', '#3690c0', '#0570b0', '#034e7b'];

// Planeamiento vigente por concello en SIOTUGA (plan general + modificaciones posteriores).
// Generado el 2026-12-06 a partir de los GetCapabilities de https://siotuga.xunta.gal/siotuga/ws?codine=XXXXX.
// Si un concello aprueba un plan o una modificación nueva, hay que añadir aquí sus capas.
window.SIOTUGA = {
 "15005": {
  "nombre": "Arteixo",
  "plan": "NNSSPP 1995",
  "clas": [
   "_15005_NNSSPP_199503_AD_3CLAS_22209",
   "_15005_MP_202005_AD_3CLAS_28305"
  ],
  "pord": [
   "_15005_NNSSPP_199503_AD_PORD_02CL_22209",
   "_15005_MP_202005_AD_PORD_02CL_28305"
  ],
  "docs": [
   "NNSSPP 1995-03",
   "MP 2020-05"
  ]
 },
 "15031": {
  "nombre": "Culleredo",
  "plan": "PXOU 1987",
  "clas": [
   "_15031_PXOU_198707_AD_3CLAS_22310"
  ],
  "pord": [
   "_15031_PXOU_198707_AD_PORD_02CL_22310"
  ],
  "docs": [
   "PXOU 1987-07"
  ]
 },
 "15017": {
  "nombre": "Cambre",
  "plan": "NNSSPP 1994",
  "clas": [
   "_15017_NNSSPP_199407_AD_3CLAS_22252",
   "_15017_MP_202105_AD_3CLAS_28403",
   "_15017_MP_202210_AD_3CLAS_28623"
  ],
  "pord": [
   "_15017_NNSSPP_199407_AD_PORD_02CL_22252",
   "_15017_MP_202105_AD_PORD_02CL_28403",
   "_15017_MP_202210_AD_PORD_02CL_28623"
  ],
  "docs": [
   "NNSSPP 1994-07",
   "MP 2021-05",
   "MP 2022-10"
  ]
 },
 "15058": {
  "nombre": "Oleiros",
  "plan": "PXOM 2014",
  "clas": [
   "_15058_PXOM_201412_AD_3CLAS_27891",
   "_15058_MP_201707_AD_3CLAS_28080",
   "_15058_MP_202005_AD_3CLAS_28286"
  ],
  "pord": [
   "_15058_PXOM_201412_AD_PORD_02CL_27891",
   "_15058_MP_201707_AD_PORD_02CL_28080",
   "_15058_MP_202005_AD_PORD_02CL_28286"
  ],
  "docs": [
   "PXOM 2014-12",
   "MP 2017-07",
   "MP 2020-05"
  ]
 },
 "15075": {
  "nombre": "Sada",
  "plan": "PXOM 2017",
  "clas": [
   "_15075_PXOM_201710_AD_3CLAS_28089"
  ],
  "pord": [
   "_15075_PXOM_201710_AD_PORD_02CL_28089"
  ],
  "docs": [
   "PXOM 2017-10"
  ]
 },
 "15008": {
  "nombre": "Bergondo",
  "plan": "NNSSPP 1992",
  "clas": [
   "_15008_NNSSPP_199210_AD_3CLAS_23085"
  ],
  "pord": [
   "_15008_NNSSPP_199210_AD_PORD_02CL_23085"
  ],
  "docs": [
   "NNSSPP 1992-10"
  ]
 },
 "15001": {
  "nombre": "Abegondo",
  "plan": "PXOM 2023",
  "clas": [
   "_15001_PXOM_202310_AD_3CLAS_28592"
  ],
  "pord": [
   "_15001_PXOM_202310_AD_PORD_02CL_28592"
  ],
  "docs": [
   "PXOM 2023-10"
  ]
 },
 "15021": {
  "nombre": "Carral",
  "plan": "NNSSPP 1993",
  "clas": [
   "_15021_NNSSPP_199311_AD_3CLAS_22273"
  ],
  "pord": [
   "_15021_NNSSPP_199311_AD_PORD_02CL_22273"
  ],
  "docs": [
   "NNSSPP 1993-11"
  ]
 }
};
