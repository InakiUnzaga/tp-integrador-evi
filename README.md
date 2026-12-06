# Libro de visitas - TP Integrador EVI 2026

**Integrantes:** Iñaki Unzaga

## Propuesta

Aplicación web simple en Python (Flask + Gunicorn) conectada a una base de datos PostgreSQL. Permite cargar un nombre y un mensaje desde el navegador y ver el listado guardado en la base, para probar persistencia con volúmenes y recuperación mediante backups.

## Requisitos

- Git
- Docker Desktop con Docker Compose v2

## Cómo desplegarlo

1. Clonar el repositorio:
```powershell
git clone https://github.com/InakiUnzaga/tp-integrador-evi.git
cd tp-integrador-evi
```

2. Crear el archivo `.env` copiando el ejemplo:
```powershell
Copy-Item .env.example .env
```
*(Los valores de `.env.example` son de prueba; `.env` está en `.gitignore` para no subir credenciales).*

3. Construir y levantar:
```powershell
docker compose up -d --build
```

4. Entrar a `http://localhost:8080` (si el puerto está ocupado se puede cambiar `APP_PORT` en `.env`).

Comprobación rápida:
```powershell
docker compose ps
curl.exe http://localhost:8080/health
```

- Usamos versiones fijas en las imágenes (`python:3.12.16-slim`, `postgres:16.16`) y en `app/requirements.txt`, usuario sin root (`appuser`) en el `Dockerfile`, y `healthcheck` en PostgreSQL para que `web` inicie cuando la base ya responde.

## Persistencia y recuperación

- **Volumen nombrado `datos_pg`**: guarda los datos de PostgreSQL. Al hacer `docker compose down` y `docker compose up -d`, los mensajes cargados se conservan.
- **Carpeta `./backups`**: montada en `db` para guardar los archivos `.sql` en el host y poder llevarlos a otra PC.

Para probar el backup y la restauración borrando el volumen:

```powershell
.\scripts\backup.ps1
docker compose down -v
docker compose up -d
.\scripts\restore.ps1
```
*(Si PowerShell bloquea los scripts, correr con `powershell -ExecutionPolicy Bypass -File .\scripts\backup.ps1`).*

`restore.ps1` carga el último `.sql`, mide cuánto tardó y compara la cantidad de mensajes restaurados contra los que había al momento del backup. Como es un backup puntual a demanda, ante una falla se perdería lo cargado después del último dump (se podría mejorar agendándolo con una tarea automática).

## Documentación

- [docs/evidencias.md](docs/evidencias.md)
- [docs/bitacora.md](docs/bitacora.md)
- [docs/autoevaluacion.md](docs/autoevaluacion.md)
