# Écrit la liste des applications que l'agent « ecran » peut piloter seul, et le passe en mode limité (bounded).
# Tout ce qui n'est pas dans la liste lui est refusé par le pilote d'écran lui-même, de jour comme de nuit.
# À relancer après une mise à jour du Bloc-notes ou de la Calculatrice (leur dossier change de nom).
$ErrorActionPreference = "Stop"
$Hermes = "$env:LOCALAPPDATA\hermes\bin\hermes.exe"
$Profil = "$env:LOCALAPPDATA\hermes\profiles\ecran"
$Bureau = "$HOME\Employe"
function Trouver-Appli([string]$Paquet, [string]$Exe) {
    $p = (Get-AppxPackage $Paquet -ErrorAction SilentlyContinue | Select-Object -First 1).InstallLocation
    if (-not $p) { return $null }
    Get-ChildItem $p -Recurse -Filter $Exe -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
}
$applis = [ordered]@{
    "Bloc-notes"   = Trouver-Appli "Microsoft.WindowsNotepad" "Notepad.exe"
    "Calculatrice" = Trouver-Appli "Microsoft.WindowsCalculator" "CalculatorApp.exe"
}
$lignes = @(
    "# Liste des applications que l'agent ecran peut piloter seul. Écrite par liste-applis.ps1, $(Get-Date -Format 'yyyy-MM-dd HH:mm')."
    "version: 3"
    "expires_after: 12h"
    "idle_timeout: 30m"
    "allow:"
    "  tools: [start_session, end_session, get_session, list_sessions, list_apps, list_windows, launch_app, bring_to_front, get_window_state, get_screen_size, get_desktop_state, parse_visual_regions, zoom, verify_state, click, double_click, right_click, type_text, set_value, press_key, hotkey, scroll, invoke_menu, run_steps, kill_app]"
    "resources:"
    "  apps:"
)
foreach ($nom in $applis.Keys) {
    if (-not $applis[$nom]) { Write-Host "$nom introuvable : laissé de côté" -ForegroundColor Yellow; continue }
    $lignes += "    - executable: '$($applis[$nom])'   # $nom"
    $lignes += "      launch: true"
    $lignes += "      windows: all"
    $lignes += "      terminate: driver_launched"
    Write-Host "$nom : autorisé" -ForegroundColor Green
}
# Accord du patron le 16/12 : les applis modernes (Calculatrice...) s'affichent dans un cadre commun,
# ApplicationFrameHost.exe, qui sert aussi aux Paramètres. L'agent peut y cliquer mais ne peut ni le lancer
# ni le fermer ; son rôle lui interdit les Paramètres.
$lignes += "    - executable: '$env:WINDIR\System32\ApplicationFrameHost.exe'   # cadre des applis modernes"
$lignes += "      launch: false"
$lignes += "      windows: all"
$lignes += "      terminate: driver_launched"
Write-Host "Cadre des applis modernes : autorisé" -ForegroundColor Green
$lignes += @(
    "  files:"
    "    read:"
    "      - dir: '$Bureau'"
    "        recursive: true"
    "    write:"
    "      - dir: '$Bureau'"
    "        recursive: true"
    "  desktop:"
    "    display: true   # accord du patron le 15/12 : Hermes doit voir la liste des fenêtres ; clics limités aux applis ci-dessus"
)
$fichier = Join-Path $Profil "cua-manifest.yaml"
[IO.File]::WriteAllText($fichier, ($lignes -join "`n") + "`n", (New-Object Text.UTF8Encoding $false))
$ErrorActionPreference = "Continue"
& $Hermes -p ecran config set computer_use.permission_mode bounded 2>&1 | Out-String
& $Hermes -p ecran config set computer_use.capability_manifest $fichier 2>&1 | Out-String
$ErrorActionPreference = "Stop"
Write-Host "Liste écrite : $fichier"
