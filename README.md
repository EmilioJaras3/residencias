# RedResidencias UPCH

Entorno local de F0 para preparar PostgreSQL, MongoDB y Neo4j en un proyecto Docker Compose aislado. Esta fase contiene únicamente estructura y configuración: no incluye datos, modelos, API ni interfaz. El [estado y la evidencia](docs/estado.md) distinguen la configuración de las comprobaciones ejecutadas.

## Inicio local en Windows PowerShell

1. Si todavía no existe `.env`, copie el archivo de ejemplo y reemplace los tres marcadores por contraseñas locales distintas. No sobrescriba un `.env` que ya corresponde a volúmenes inicializados:

   ```powershell
   if (-not (Test-Path .env)) { Copy-Item .env.example .env }
   notepad .env
   ```

2. Con Docker Desktop local, valide y levante solo este proyecto, sin compilación ni descargas:

   ```powershell
   docker compose config --quiet
   docker compose up -d --no-build --pull never --wait --wait-timeout 180
   docker compose ps
   ```

   `pull_policy: never` impide que Compose descargue una imagen ausente; cada servicio usa una referencia fijada por tag y digest. Si una imagen no está en la caché local, el inicio falla en lugar de acceder al registro.

3. Cuando necesite detener los servicios sin eliminar los contenedores ni sus datos:

   ```powershell
   docker compose stop
   ```

## Aislamiento y credenciales

- Compose usa el nombre de proyecto `redresidencias-upch` y volúmenes propios para los tres motores.
- Los puertos se publican solo en `127.0.0.1`: PostgreSQL `55433`, MongoDB `57018` y Neo4j `57688`. Se pueden cambiar con las variables del archivo `.env`.
- Las contraseñas se requieren en `.env`; `.gitignore` excluye ese archivo. `.env.example` contiene marcadores de posición, no credenciales operativas.
- Los healthchecks ejecutan consultas con los clientes de cada imagen y autenticación habilitada.
- `API_PORT=8001` queda reservado en el ejemplo para una fase posterior. F0 no declara ni inicia un servicio de API.

## Alcance y estado

F0 prepara el esqueleto y el entorno local. No crea esquemas ni lógica de negocio. Consulte [el plan](implementation_plan.md), [las tareas](task.md) y [los supuestos](docs/supuestos.md).

La guía §7.7 pide una interfaz funcional para los usuarios definidos. El encargo propone `/docs` y una colección de peticiones como demostración sin GUI propia; la guía no acredita esa equivalencia. No se inicia F1 sin aprobación explícita.
