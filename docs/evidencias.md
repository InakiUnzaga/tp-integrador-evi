# Evidencias

## Pruebas realizadas (Iñaki Unzaga)

| # | Acción | Esperado | Observado | Conclusión |
|---|---|---|---|---|
| 1 | Copiar `.env.example` a `.env`, correr `docker compose up -d --build` y revisar `docker compose ps` | Levantan `db` y `web` sin errores | `db` figura `healthy` (sin puertos al host) y `web` queda corriendo en el puerto `8080` | El proyecto levanta bien desde cero respetando el `depends_on` |
| 2 | Entrar a `http://localhost:8080` y guardar 3 mensajes de prueba | Se guardan en PostgreSQL y aparecen listados | La página muestra `Mensajes cargados: 3` con nombre, texto y hora | Funciona la conexión entre Flask y PostgreSQL |
| 3 | Hacer `docker compose down` y luego `docker compose up -d` | Los mensajes se mantienen al recrear los contenedores | Al recargar `localhost:8080` siguen los 3 mensajes | Los datos persisten en el volumen `datos_pg` |
| 4 | Correr `.\scripts\backup.ps1` | Crea el `.sql` y el `.txt` con la cantidad de filas en `backups/` | Mostró `Listo. Mensajes guardados en el backup: 3` y generó el archivo en `backups/` | El backup se guarda en el host sin exponer el puerto 5432 |
| 5 | Correr `docker compose down -v`, `docker compose up -d` y después `.\scripts\restore.ps1` | Primero queda en 0 mensajes y luego recupera los 3 | Recién levantado mostró 0 mensajes; tras `restore.ps1` dio `Esperados: 3 \| Restaurados: 3` y volvieron a la página | Se recupera la base completa tras borrar el volumen |
