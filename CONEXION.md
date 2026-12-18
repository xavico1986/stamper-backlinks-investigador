# Conexión con STAMPER Worker v0.4

Subir los archivos del proyecto al repositorio independiente en la rama main, conservando tests/test_motor.py y .github/workflows/investigar.yml. No subir secretos. El archivo de workflow de esta entrega sustituye al de v0.3.

En GitHub: Settings > Secrets and variables > Actions. Crear la variable de repositorio STAMPER_URL con la URL HTTPS del Worker, sin ruta. Crear el secreto INGEST_TOKEN con una cadena aleatoria larga, distinta de la contraseña del administrador.

En Cloudflare, Worker > Settings > Variables and Secrets: GITHUB_REPO (texto, propietario/repositorio), GITHUB_TOKEN (secreto, token de acceso de alcance mínimo limitado al repositorio, Actions: Read and write), INGEST_TOKEN (secreto, exactamente el mismo valor que en GitHub). GITHUB_REF es opcional y su valor por defecto es main.

El panel lanza investigar.yml con config_json y run_id. El investigador procesa Common Crawl y devuelve el informe al Worker por HTTPS. Una ejecución manual sin run_id genera artefactos descargables, no modifica el panel; importar informe.json manualmente si hace falta.

Un repositorio público expone el código y puede exponer los datos y registros de las investigaciones, pero los secretos se almacenan aparte. No incluir datos privados en la configuración ni publicar informes privados. En repositorios privados controlar minutos gratuitos y deshabilitar gasto adicional. La ejecución real de Common Crawl y el envío real al Worker siguen pendientes de validación.
