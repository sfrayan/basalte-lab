# Branche chaque agent de la Ruche sur son bot Discord.
# Colle le token quand on te le demande : rien ne s'affiche, c'est normal. Le token reste sur ce PC.
$ErrorActionPreference = "Stop"
$Ici = $PSScriptRoot
$Accueil = "$env:LOCALAPPDATA\hermes"
$Python = (Get-ChildItem "$Accueil\tools" -Directory -Filter "python-*" | Sort-Object Name -Descending | Select-Object -First 1).FullName + "\python.exe"
$equipe = Get-Content "$Ici\equipe.json" -Raw -Encoding UTF8 | ConvertFrom-Json
function Get-Dossier($p) { if ($p -eq "default") { $Accueil } else { "$Accueil\profiles\$p" } }
function Get-Jeton($p) {
    $f = Join-Path (Get-Dossier $p) ".env"
    if (Test-Path $f) { $l = Select-String -Path $f -Pattern '^DISCORD_BOT_TOKEN=(.+)$' | Select-Object -First 1; if ($l) { return $l.Matches[0].Groups[1].Value.Trim().Trim('"') } }
    ""
}
function Test-Jeton($t) {
    try { Invoke-RestMethod -Uri "https://discord.com/api/v10/users/@me" -Headers @{ Authorization = "Bot $t" } } catch { $null }
}
$pris = @{}
foreach ($a in $equipe.agents) { $t = Get-Jeton $a.profil; if ($t) { $pris[$t] = $a.nom } }
foreach ($a in $equipe.agents) {
    $actuel = Get-Jeton $a.profil
    if ($actuel) {
        $moi = Test-Jeton $actuel
        if ($moi) { Write-Host "$($a.nom) : déjà branché (bot $($moi.username))" -ForegroundColor Green; continue }
        Write-Host "$($a.nom) : Discord refuse le token enregistré (il a été changé). Colle le nouveau." -ForegroundColor Yellow
        $pris.Remove($actuel)
    }
    if (-not (Test-Path (Get-Dossier $a.profil))) { Write-Host "$($a.nom) : agent pas encore créé" -ForegroundColor Yellow; continue }
    while ($true) {
        $s = Read-Host "Token du bot $($a.nom) (Entrée vide = plus tard)" -AsSecureString
        $t = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)).Trim()
        if (-not $t) { break }
        if ($pris.ContainsKey($t)) { Write-Host "  Ce token est déjà celui de $($pris[$t]) : il faut un bot différent par agent." -ForegroundColor Red; continue }
        $moi = Test-Jeton $t
        if (-not $moi) { Write-Host "  Discord refuse ce token. Reprends-le (bouton Reset Token) et recolle-le." -ForegroundColor Red; continue }
        $f = Join-Path (Get-Dossier $a.profil) ".env"
        $lignes = @(); if (Test-Path $f) { $lignes = @(Get-Content $f -Encoding UTF8 | Where-Object { $_ -notmatch '^DISCORD_BOT_TOKEN=' }) }
        $lignes += "DISCORD_BOT_TOKEN=$t"
        [IO.File]::WriteAllLines($f, $lignes, (New-Object Text.UTF8Encoding $false))
        $pris[$t] = $a.nom
        Write-Host "  $($a.nom) branché sur le bot $($moi.username)" -ForegroundColor Green
        break
    }
}
Remove-Variable t, s -ErrorAction SilentlyContinue
Write-Host ""
& $Python -I -X utf8 "$Ici\basalte.py" identites
Write-Host "`nC'est bon. Reviens dire à Claude que les tokens sont collés." -ForegroundColor Cyan
