# Monte l'équipe d'agents de PC-NVIDIA : chef (profil par défaut) + chercheur, redacteur, ecran.
# Peut être relancé : chaque étape vérifie ce qui est déjà fait. Ne télécharge rien, ne supprime rien.
$ErrorActionPreference = "Stop"
$Ici = $PSScriptRoot
$env:USERDOMAIN = $env:COMPUTERNAME   # en SSH, Windows donne WORKGROUP
$Hermes = "$env:LOCALAPPDATA\hermes\bin\hermes.exe"
$Accueil = "$env:LOCALAPPDATA\hermes"
function Invoke-Hermes { $ErrorActionPreference = "Continue"; $s = & $Hermes @args 2>&1 | Out-String; $c = $LASTEXITCODE; $ErrorActionPreference = "Stop"; if ($c -ne 0) { throw "hermes $($args -join ' ') : $s" }; $s }
function Ajouter-Role([string]$Soul, [string]$Role) {
    $texte = [IO.File]::ReadAllText((Join-Path $Ici $Role), [Text.Encoding]::UTF8)
    $actuel = [IO.File]::ReadAllText($Soul, [Text.Encoding]::UTF8)
    $titre = ($texte -split "`n" | Where-Object { $_ -like "## *" } | Select-Object -First 1).Trim()
    if (-not $actuel.Contains($titre)) { [IO.File]::WriteAllText($Soul, $actuel.TrimEnd() + "`n" + $texte, (New-Object Text.UTF8Encoding $false)); "  rôle ajouté" } else { "  rôle déjà présent" }
}
$agents = [ordered]@{
    chercheur = @{ Role = "role-chercheur.md"; Desc = "Recherches web, offres d'emploi, résumés de pages et de documents, avec sources." }
    redacteur = @{ Role = "role-redacteur.md"; Desc = "Lettres, documents, rapports et mises en forme, sans rien inventer." }
    ecran     = @{ Role = "role-ecran.md";     Desc = "Seul agent qui voit l'écran de PC-NVIDIA et clique ou tape dans les applications." }
}
foreach ($nom in $agents.Keys) {
    $dossier = Join-Path $Accueil "profiles\$nom"
    Write-Host "Agent $nom" -ForegroundColor Cyan
    if (-not (Test-Path $dossier)) { Invoke-Hermes profile create $nom --clone --no-alias --description $agents[$nom].Desc | Out-Null; "  créé (copie des règles du chef)" } else { "  existe déjà" }
    Ajouter-Role (Join-Path $dossier "SOUL.md") $agents[$nom].Role
    if ($nom -eq "ecran") {
        # Ollama ignore la taille de contexte demandée par Hermes : variante 64K (Hermes exige 64K minimum)
        if (-not (ollama list | Select-String -SimpleMatch "qwen3.5-9b-64k")) {
            $mf = Join-Path $env:TEMP "Modelfile-ecran"; [IO.File]::WriteAllText($mf, "FROM qwen3.5:9b`nPARAMETER num_ctx 65536`n")
            $ErrorActionPreference = "Continue"; ollama create qwen3.5-9b-64k -f $mf | Out-Null; $ErrorActionPreference = "Stop"
        }
        Invoke-Hermes -p ecran config set model.default "qwen4-uncensored" | Out-Null   # testé le 16/12 : bien plus fiable que qwen3.5 9B, lit les fenêtres par leur structure
        Invoke-Hermes -p ecran config set model.context_length 65536 | Out-Null
        "  cerveau : qwen4-uncensored (lit la structure des fenêtres), écran autorisé"
    } else {
        Invoke-Hermes -p $nom tools disable computer_use | Out-Null
        "  écran interdit"
    }
}
Write-Host "Chef (profil par défaut)" -ForegroundColor Cyan
Ajouter-Role (Join-Path $Accueil "SOUL.md") "role-chef.md"
foreach ($p in "cli", "discord") {
    Invoke-Hermes tools disable computer_use --platform $p | Out-Null
    Invoke-Hermes tools enable kanban --platform $p | Out-Null
}
"  écran interdit, tableau d'équipe autorisé (terminal et Discord)"
Invoke-Hermes kanban init | Out-Null
Invoke-Hermes profile list
