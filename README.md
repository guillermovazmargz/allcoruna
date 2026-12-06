# AllCoruña

Atlas de trabajo de A Coruña y su área metropolitana (Consorcio As Mariñas).

**Visor:** https://guillermovazmargz.github.io/allcoruna/

## Cómo está hecho
- `index.html`: visor Leaflet. Panel de capas, cortina para comparar épocas, cuaderno de notas geolocalizadas, enlace a Catastro y Street View.
- `capas.js`: catálogo de capas. Para añadir una capa, añade un objeto con su servicio, fuente y licencia.
- Todas las capas se cargan **en directo** desde servicios oficiales (IGN, Catastro, IDEE, OSM). No se descarga nada.

## Fuentes
IGN / PNOA (CC BY 4.0 scne.es), Dirección General del Catastro, IDEE, OpenStreetMap (ODbL).
