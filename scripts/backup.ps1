# Guarda un backup SQL de la base en la carpeta backups/
if (-not (Test-Path ".env")) {
    Write-Host "Falta crear el archivo .env (copiar desde .env.example)."
    exit 1
}

$envVars = @{}
foreach ($linea in Get-Content ".env") {
    if ($linea -and -not $linea.StartsWith("#")) {
        $partes = $linea.Split("=", 2)
        $envVars[$partes[0].Trim()] = $partes[1].Trim()
    }
}

$usuario = $envVars["POSTGRES_USER"]
$base = $envVars["POSTGRES_DB"]
$fecha = Get-Date -Format "yyyyMMdd_HHmmss"
$archivo = "backup_$fecha.sql"

Write-Host "Creando backup en backups/$archivo ..."
docker compose exec -T db pg_dump -U $usuario --clean --if-exists $base -f "/backups/$archivo"

if ($LASTEXITCODE -ne 0) {
    Write-Host "Hubo un error al crear el backup."
    exit 1
}

$cantidad = (docker compose exec -T db psql -U $usuario -d $base -tA -c "SELECT count(*) FROM visitas").Trim()
Set-Content -Path "backups\$archivo.txt" -Value $cantidad

Write-Host "Listo. Mensajes guardados en el backup: $cantidad"
