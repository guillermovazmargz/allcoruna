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
