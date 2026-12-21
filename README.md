# gps-offline-mapas

Pipeline automatizado en GitHub Actions para generar y publicar los paquetes de mapas offline de Argentina para la app GPS.

## Último release y contrato de archivos

Los artefactos se publican en **Releases** bajo el tag `maps-YYYY.MM.DD` (marcado como `latest`) y el manifiesto se sincroniza en `version.json` en la rama principal.

| Archivo | Propósito | Uso esperado en la app |
| :--- | :--- | :--- |
| `map.pmtiles` | Teselas vectoriales offline (Planetiler) | Renderizado de mapa sin conexión |
| `search.db` | Base SQLite FTS5 | Búsqueda offline de localidades, calles y POIs |
| `graph.zip` | Grafo de ruteo comprimido (GraphHopper 9.1) | Descomprimir y apuntar el motor a `graph-cache/` |
| `version.json` | Manifiesto de versión, `size_bytes` y `sha256` | Detectar actualizaciones y verificar integridad |

## Reglas de actualización para el cliente

1. Descargar `version.json` desde el release `latest` (o la URL raw correspondiente).
2. Comparar `version` con la versión local instalada.
3. Descargar los archivos cuyo `sha256` difiera y validar tamaño y hash antes de reemplazar los activos.
4. Para `graph.zip`, verificar el ZIP antes de extraerlo sobre el directorio de caché del motor.

## Automatización

- Workflow: `.github/workflows/build-maps.yml`
- Ejecución manual (`workflow_dispatch`) y programada mensual (`0 6 1 * *`).
