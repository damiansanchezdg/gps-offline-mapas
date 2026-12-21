# Contrato de datos para la app (`version.json`)

Este documento define el esquema exacto del manifiesto `version.json` publicado en el repositorio `damiansanchezdg/gps-offline-mapas` y la lógica que debe seguir la app cliente para descargar y validar los mapas offline.

## Ubicación de los archivos

- **Manifiesto en el repositorio:** `version.json` (en la raíz de la rama principal).
- **Manifiesto y binarios en Releases:** último release (`latest`), etiquetado como `maps-YYYY.MM.DD`.
  - `map.pmtiles`
  - `search.db`
  - `graph.zip`
  - `version.json`

## Esquema de `version.json`

Ejemplo real basado en la publicación `2026.12.21`:

```json
{
  "version": "2026.12.21",
  "updated_at": "2026-12-21T19:03:33Z",
  "files": {
    "map": {
      "filename": "map.pmtiles",
      "size_bytes": 745119221,
      "sha256": "379046e3ab5eb55d243e32d2271b5b524066eb17abc488031dfa9ed4b74799f4"
    },
    "search": {
      "filename": "search.db",
      "size_bytes": 300900352,
      "sha256": "2ee6d508bc5f5c4afadacd49329080e633e5668ceab6835097e1c21320335f84"
    },
    "graph": {
      "filename": "graph.zip",
      "size_bytes": 194714732,
      "sha256": "520b8c95517ebe15fbcd9d07685a44542c5980f4b2d9ea0fad2eec6a4ade434d"
    }
  }
}
