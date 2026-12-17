# Monte la Ruche de Basalte Lab sur PC-NVIDIA : crée les agents qui manquent, règle leurs outils
# et écrit leurs âmes. Relançable : ce qui existe déjà est gardé. Ne télécharge rien, ne supprime rien.
$ErrorActionPreference = "Stop"
$Ici = $PSScriptRoot
$env:USERDOMAIN = $env:COMPUTERNAME   # en SSH, Windows donne WORKGROUP
$Hermes = "$env:LOCALAPPDATA\hermes\bin\hermes.exe"
$Accueil = "$env:LOCALAPPDATA\hermes"
$Python = (Get-ChildItem "$Accueil\tools" -Directory -Filter "python-*" | Sort-Object Name -Descending | Select-Object -First 1).FullName + "\python.exe"
function Invoke-Hermes { $ErrorActionPreference = "Continue"; $s = & $Hermes @args 2>&1 | Out-String; $c = $LASTEXITCODE; $ErrorActionPreference = "Stop"; if ($c -ne 0) { throw "hermes $($args -join ' ') : $s" }; $s }
$equipe = Get-Content "$Ici\equipe.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$actions = "list_guilds,server_info,list_channels,channel_info,list_roles,member_info,search_members,fetch_messages,list_pins,pin_message,unpin_message,create_thread"
foreach ($a in $equipe.agents) {
    $p = $a.profil
    Write-Host "$($a.nom) ($p)" -ForegroundColor Cyan
    $pp = @()
    if ($p -ne "default") {
        $pp = @("-p", $p)
        if (-not (Test-Path "$Accueil\profiles\$p")) {
            Invoke-Hermes profile create $p --clone --no-alias --description "$($a.nom) : $($a.titre)" | Out-Null
            "  créé (règles copiées du chef)"
            # le clone ne doit jamais emporter le bot du chef
            $env_f = "$Accueil\profiles\$p\.env"
            if ((Test-Path $env_f) -and (Select-String -Path $env_f -Pattern "^DISCORD_BOT_TOKEN=." -Quiet)) {
                [IO.File]::WriteAllLines($env_f, @(Get-Content $env_f -Encoding UTF8 | Where-Object { $_ -notmatch "^DISCORD_(BOT_TOKEN|HOME_CHANNEL)=" }), (New-Object Text.UTF8Encoding $false))
                "  bot du chef retiré de la copie"
            }
        }
    }
    if ($p -ne "ecran") { Invoke-Hermes @pp tools disable computer_use --platform discord | Out-Null; Invoke-Hermes @pp tools disable computer_use --platform cli | Out-Null }
    Invoke-Hermes @pp config set discord.server_actions $actions | Out-Null
    "  écran : " + $(if ($p -eq "ecran") { "autorisé" } else { "interdit" }) + " ; Discord : lecture, épingles et fils seulement"
}
& $Python -I -X utf8 "$Ici\basalte.py" ames
Invoke-Hermes profile list
