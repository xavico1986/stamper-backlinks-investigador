# STAMPER Backlinks FREE — Motor de investigación 0.3

Primera fase independiente. No requiere DataForSEO, API comercial, tarjeta, Cloudflare ni credenciales de ningún sitio. Usa archivos públicos de Common Crawl por HTTPS. No crea enlaces ni modifica sitios. La investigación web manual inicial se guarda aparte en `semillas_web.csv`, no se hace pasar por resultados del motor.

## Ejecutar desde GitHub (sin instalar nada en Windows)

1. Crear un repositorio **nuevo**, por ejemplo `stamper-backlinks-investigador`. No reutilizar los repositorios de producción. Un repositorio público permite utilizar ejecutores estándar gratuitos sujetos a las reglas de GitHub; en privado, revisar el cupo gratuito y desactivar gasto adicional. El código y los dominios investigados son públicos si se elige visibilidad pública. No subir contraseñas, credenciales, informes privados de Search Console ni datos de clientes.
2. Descomprimir el ZIP y subir `investigar.py`, `scan.cpp`, `config.json`, `LEEME.md`, `semillas_web.csv` y el archivo `tests/test_motor.py` conservando su ruta. En GitHub se puede usar **Add file > Create new file** para crear archivos con rutas, incluyendo los directorios ocultos.
3. Crear `.github/workflows/investigar.yml` con el contenido incluido. El workflow es manual; no arranca por subir el código.
4. Ir a Actions > STAMPER - Investigar backlinks > Run workflow. En la ejecución, revisar el progreso por número de filas. En caso de éxito descargar el artefacto `STAMPER-resultados` al pie de la ejecución. No se publica el informe en la rama.

## Qué produce

- `informe.json`: resumen, cobertura, recuentos y candidatos para futura importación a Cloudflare.
- `candidatos.csv`: dominios con enlaces observados hacia competidores y al menos un sitio propio presente en la muestra sin enlace observado.
- `todos_los_origenes.csv`: todos los orígenes detectados, incluso excluidos y los que ya enlazan a sitios propios.

La primera configuración contiene dos sitios propios, doce dominios agrupados en siete grupos de competidores. Los grupos son una propuesta de investigación, no una prueba de titularidad o independencia empresarial. Los antiguos dominios del usuario se excluyen como prospectos hasta aclarar su relación. Editar `config.json` para agregar dominios propios y grupos; introducir dominios registrables, sin subdominios. La ausencia de un dominio en el índice se expresa como null/no encontrado, no como cero enlaces.

## Fuente y procesamiento

https://blog.commoncrawl.org/blog/host--and-domain-level-web-graphs-september-october-and-november-2026

Edición inicial: cc-main-2026-sep-oct-nov. Los archivos comprimidos de vértices (~1 GiB) y aristas (6.6 GiB) se leen por flujo. Se buscan los IDs objetivo, se extraen las aristas entrantes de todos los dominios en una sola pasada y se resuelven los IDs de origen con una segunda lectura de vértices. No se carga el grafo entero en RAM. El volumen transferido es aproximadamente 8.6 GiB en la configuración inicial. El tiempo real y la posibilidad de terminar dentro del límite del runner aún deben comprobarse; si falla la descarga o descompresión, el flujo sale con error, sin producir un informe nuevo.

`incluir_rank` se deja en false para la primera ejecución; true añade una lectura de ~2.5 GiB del archivo de rankings. El parser de ranking se probó con un fixture del formato documentado; queda pendiente probarlo con los datos reales. La posición PageRank de Common Crawl es un dato independiente, no la autoridad de Google. Menor posición numérica implica mayor ranking. No se fabrican métricas faltantes.

## Interpretación

Una arista es una conexión histórica entre dominios, no una URL de backlink comprobada; puede representar un enlace técnico. El grafo no contiene anchor text, URL exacta ni atributos rel. El orden inicial usa número de grupos de competidores distintos, posición PageRank si disponible y número de dominios competidores enlazados. No es una puntuación de autoridad ni calidad editorial. Toda fila es PENDIENTE_VERIFICACION. La lista de semillas documenta vías públicas de registro o colaboración; no garantiza publicación, gratuidad, aceptación o transferencia de autoridad.

## Prueba local (Linux / WSL)

Requiere Python 3, g++ (C++17), gzip y curl. Ejecutar `python3 tests/test_motor.py` para un test pequeño sin red. Ejecutar `python3 investigar.py --out resultados` para la investigación real. En esta entrega pasaron las pruebas simuladas; no se pudo consultar el archivo real desde el entorno de desarrollo por falta de conectividad saliente. No se ha desplegado en GitHub ni conectado a Cloudflare. El motor todavía no implementa verificación de HTML, DENUE, extensión, clasificación semántica o automatización de altas.

## Criterio de avance

Revisar candidatos y semillas, identificar al menos 20 oportunidades relevantes con mecanismo de colaboración/registro real, sin contar múltiples dominios del mismo portal como oportunidades separadas. Si el resultado es insuficiente, ampliar competidores y complementar con DENUE y búsquedas asistidas antes de desarrollar el panel. Los pagos y envíos serán autorizados por el usuario; nunca se prometerá autoridad por una publicación pagada.
