# F0 — Evidencia de entorno y versiones

24 de noviembre de 2026 · Docker Desktop local · RedResidencias UPCH.

Los bloques contienen resultados observados. No incluyen valores de credenciales. Estas comprobaciones son de entorno, no de lógica de negocio ni integración.

## Docker CLI

Comando:

```powershell
docker --version
```

Salida (código 0):

```text
Docker version 29.6.2, build dfc4efb
```

## Docker Compose

Comando:

```powershell
docker compose version
```

Salida (código 0):

```text
Docker Compose version v5.3.1
```

## Python

Comando:

```powershell
python --version
```

Salida (código 0):

```text
Python 3.13.7
```

## Git

Comando:

```powershell
git --version
```

Salida (código 0):

```text
git version 2.51.0.windows.1
```

## Motor Docker local

Comando:

```powershell
docker --host npipe:////./pipe/docker_engine version --format '{{.Server.Version}} {{.Server.Os}}/{{.Server.Arch}}'
```

Salida (código 0):

```text
29.6.2 linux/amd64
```

## Puertos de loopback antes del arranque

Comando:

```powershell
foreach ($port in 55433,57018,57688,8001) { $listener=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,$port); try { $listener.Start(); "127.0.0.1:${port}: libre antes del arranque" } finally { $listener.Stop() } }
```

Salida (código 0):

```text
127.0.0.1:55433: libre antes del arranque
127.0.0.1:57018: libre antes del arranque
127.0.0.1:57688: libre antes del arranque
127.0.0.1:8001: libre antes del arranque
```

## Validación de Compose

Comando:

```powershell
docker --host npipe:////./pipe/docker_engine compose --project-name redresidencias-upch --file docker-compose.yml --env-file .env config --quiet
```

Salida (código 0):

```text
(sin salida)
```

## Arranque local sin build ni descarga

Comando:

```powershell
docker --host npipe:////./pipe/docker_engine compose --project-name redresidencias-upch --file docker-compose.yml --env-file .env up -d --no-build --pull never --wait --wait-timeout 180
```

Salida (código 0):

```text
 Network redresidencias-upch_default Creating
 Network redresidencias-upch_default Created
 Volume redresidencias-upch_mongodb_data Creating
 Volume redresidencias-upch_mongodb_data Created
 Volume redresidencias-upch_neo4j_data Creating
 Volume redresidencias-upch_neo4j_data Created
 Volume redresidencias-upch_postgres_data Creating
 Volume redresidencias-upch_postgres_data Created
 Container redresidencias-upch-postgres-1 Creating
 Container redresidencias-upch-mongodb-1 Creating
 Container redresidencias-upch-neo4j-1 Creating
 Container redresidencias-upch-neo4j-1 Created
 Container redresidencias-upch-mongodb-1 Created
 Container redresidencias-upch-postgres-1 Created
 Container redresidencias-upch-neo4j-1 Starting
 Container redresidencias-upch-postgres-1 Starting
 Container redresidencias-upch-mongodb-1 Starting
 Container redresidencias-upch-mongodb-1 Started
 Container redresidencias-upch-postgres-1 Started
 Container redresidencias-upch-neo4j-1 Started
 Container redresidencias-upch-postgres-1 Waiting
 Container redresidencias-upch-mongodb-1 Waiting
 Container redresidencias-upch-neo4j-1 Waiting
 Container redresidencias-upch-postgres-1 Healthy
 Container redresidencias-upch-mongodb-1 Healthy
 Container redresidencias-upch-neo4j-1 Healthy
```

## Salud de los servicios

Comando:

```powershell
docker --host npipe:////./pipe/docker_engine compose --project-name redresidencias-upch --file docker-compose.yml --env-file .env ps --format '{{.Service}} {{.State}} {{.Health}}'
```

Salida (código 0):

```text
mongodb running healthy
neo4j running healthy
postgres running healthy
```

## Versión real de PostgreSQL

Comando:

```powershell
docker --host npipe:////./pipe/docker_engine compose --project-name redresidencias-upch --file docker-compose.yml --env-file .env exec -T postgres sh -ec 'export PGPASSWORD="$POSTGRES_PASSWORD"; exec psql -h 127.0.0.1 -XAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SHOW server_version;"'
```

Salida (código 0):

```text
16.13
```

## Versión real de MongoDB

Comando:

```powershell
docker --host npipe:////./pipe/docker_engine compose --project-name redresidencias-upch --file docker-compose.yml --env-file .env exec -T mongodb sh -ec 'exec mongosh --quiet --host 127.0.0.1 --username "$MONGO_INITDB_ROOT_USERNAME" --password "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin --eval "db.version()"'
```

Salida (código 0):

```text
8.0.38
```

## Versión y edición reales de Neo4j

Comando:

```powershell
docker --host npipe:////./pipe/docker_engine compose --project-name redresidencias-upch --file docker-compose.yml --env-file .env exec -T neo4j sh -ec 'exec cypher-shell -a bolt://127.0.0.1:7687 -u neo4j -p "${NEO4J_AUTH#neo4j/}" --non-interactive --format plain -d neo4j "CALL dbms.components() YIELD name, versions, edition RETURN name, versions, edition;"'
```

Salida (código 0):

```text
name, versions, edition
"Neo4j Kernel", ["2026.10.2"], "community"
"Cypher", ["5", "25"], ""
```

**Resultado:** tres servicios saludables y tres consultas de versión autenticadas.
