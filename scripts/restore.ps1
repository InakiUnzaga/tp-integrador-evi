# Restaura el ultimo backup de backups/ y comprueba la cantidad de mensajes
param([string]$NombreArchivo)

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

if (-not $NombreArchivo) {
    $ultimo = Get-ChildItem "backups\*.sql" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $ultimo) {
        Write-Host "No hay archivos .sql en la carpeta backups."
        exit 1
    }
    $NombreArchivo = $ultimo.Name
} else {
    $NombreArchivo = Split-Path $NombreArchivo -Leaf
}

$esperados = "?"
if (Test-Path "backups\$NombreArchivo.txt") {
    $esperados = (Get-Content "backups\$NombreArchivo.txt").Trim()
}

$inicio = Get-Date
Write-Host "Restaurando $NombreArchivo ..."

docker compose up -d --wait db
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U $usuario -d $base -f "/backups/$NombreArchivo"

if ($LASTEXITCODE -ne 0) {
    Write-Host "Error al restaurar la base."
    exit 1
}

$actuales = (docker compose exec -T db psql -U $usuario -d $base -tA -c "SELECT count(*) FROM visitas").Trim()
$tiempo = [int]((Get-Date) - $inicio).TotalSeconds

Write-Host "Esperados: $esperados | Restaurados: $actuales | Tiempo: $tiempo seg"

if ($esperados -eq $actuales) {
    Write-Host "Restauracion correcta."
} else {
    Write-Host "Error: no coincide la cantidad de mensajes."
    exit 1
}
