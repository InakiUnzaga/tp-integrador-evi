# Bitácora

## Decisión 1 - Iñaki Unzaga

- **Herramienta y fuentes:** Apuntes de clase, documentación de Docker/PostgreSQL y una consulta en ChatGPT.
- **Consulta:** `"como pasar un archivo .sql a psql dentro de docker compose desde powershell porque < me tira error"`

### Respuesta recibida
Me dio dos formas:
1. Pasar el archivo con pipe desde PowerShell: `Get-Content backup.sql | docker compose exec -T db psql ...`
2. Montar la carpeta `./backups:/backups` en el servicio `db` y ejecutar `psql -f /backups/archivo.sql`.

### Qué acepté y qué descarté
Probé primero la opción 1 (`Get-Content` con pipe) porque no había que tocar el `compose.yaml`, pero los mensajes que tenían tildes o `ñ` quedaban con caracteres rotos por la codificación de la consola de PowerShell. Descarté esa opción y usé la opción 2 montando `./backups` en `db` con `-f`, que lee el archivo directo adentro del contenedor y respeta el UTF-8.

### Prueba propia

| Acción | Esperado | Observado | Conclusión |
|---|---|---|---|
| Cargar 3 mensajes (con tildes y `ñ`), correr `.\scripts\backup.ps1`, borrar volumen con `docker compose down -v` y correr `.\scripts\restore.ps1` | Que después de `down -v` quede vacío y al restaurar vuelvan los 3 mensajes bien escritos | Tras `down -v` mostró 0 mensajes. Al correr `restore.ps1` dio `Esperados: 3 \| Restaurados: 3 \| Tiempo: 2 seg` y en la web se vieron bien los acentos | Con `-f /backups/...` anda bien en Windows y el script comprueba solo si coincide la cantidad de filas |
