# Solo para GitHub Actions: actualiza una V0.3.14 instalada, con datos inventados, y abre el programa.
$ErrorActionPreference = 'Stop'
$t = Join-Path $env:RUNNER_TEMP 'actualizar'
New-Item -ItemType Directory -Force "$t\viejo", "$t\fuente" | Out-Null
Expand-Archive 'entregas\Contabilidad_Casa_V0.3.14_INSTALADOR_WINDOWS.zip' "$t\viejo" -Force
git fetch --quiet --depth 1 origin version/v0.3.14-windows
if ($LASTEXITCODE -ne 0) { throw 'No se pudo leer V0.3.14' }
git archive --format=zip -o "$t\fuente.zip" FETCH_HEAD Contabilidad_Casa.py perfiles.py Plantilla_Cuentas.xlsx web
Expand-Archive "$t\fuente.zip" "$t\fuente" -Force

function Instalar($exe) {
  $p = Start-Process $exe -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART' -Wait -PassThru
  if ($p.ExitCode -ne 0) { throw "El instalador $exe terminó con código $($p.ExitCode)" }
}
Instalar "$t\viejo\Instalar_Contabilidad_Casa_V0.3.14.exe"

@'
import Contabilidad_Casa as a
from perfiles import Profiles
a.PROFILES = Profiles(a.ROOT)
p = a.PROFILES.create('Inventada'); a.PROFILES.select(p['id']); a._activate_profile(p)
a.save_data({'year': 2026, 'month': 12, 'edits': {'expense:9': '12,34', 'bank:7': '100', 'bank:8': '200'}})
a.modify_detail({'action': 'add', 'year': 2027, 'month': 1, 'categoryId': 'base-31', 'date': '2027-01-02', 'description': 'Inventada', 'amount': '5'})
print(p['location'])
'@ | Set-Content "$t\fuente\crear.py" -Encoding UTF8
$carpeta = (python "$t\fuente\crear.py" | Select-Object -Last 1).Trim()
if (-not (Test-Path "$carpeta\Cuentas.xlsx")) { throw 'No se crearon los datos inventados' }
$config = "$env:LOCALAPPDATA\ContabilidadCasaV031"
$huella = { (Get-ChildItem $carpeta, $config -Recurse -File | Sort-Object FullName | Get-FileHash).Hash -join ',' }
$antes = & $huella

Instalar (Resolve-Path 'Salida\Instalar_Contabilidad_Casa_V0.3.15.exe').Path
if ((& $huella) -ne $antes) { throw 'La actualización ha cambiado los datos' }
$inst = @(Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*' | Where-Object { $_.DisplayName -like 'Contabilidad Casa*' })
if ($inst.Count -ne 1 -or $inst[0].DisplayVersion -ne '0.3.15') { throw 'La versión anterior no ha quedado sustituida' }

$exe = "$env:LOCALAPPDATA\Programs\Contabilidad Casa\ContabilidadCasa.exe"
$app = Start-Process $exe -PassThru
$pagina = $null; $titulo = ''
foreach ($i in 1..60) {
  Start-Sleep 1; $app.Refresh()
  if ($app.HasExited) { throw 'El programa se ha cerrado al abrir' }
  $titulo = $app.MainWindowTitle
  $c = Get-NetTCPConnection -OwningProcess $app.Id -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($c) { $url = "http://127.0.0.1:$($c.LocalPort)"; $pagina = (Invoke-WebRequest "$url/" -UseBasicParsing).Content }
  if ($pagina -and $titulo -like '*V0.3.15*') { break }
}
if ($pagina -notlike '*V0.3.15*') { throw 'El programa no muestra V0.3.15' }
if ($titulo -notlike '*V0.3.15*') { throw "Ventana inesperada: '$titulo'" }
$perfil = (Invoke-RestMethod "$url/api/profiles").profiles[0]
$dic = Invoke-RestMethod "$url/api/info?year=2026&month=12&profile=$($perfil.id)"
$ene = Invoke-RestMethod "$url/api/info?year=2027&month=1&profile=$($perfil.id)"
if ($perfil.name -ne 'Inventada' -or $dic.monthExpense -ne 12.34 -or $dic.banks[1].value -ne 200 -or $ene.monthExpense -ne 5) { throw 'Los importes no coinciden tras actualizar' }
Stop-Process -Id $app.Id -Force
Write-Host 'Actualización V0.3.14 -> V0.3.15 correcta: datos intactos, programa abierto e importes iguales.'
