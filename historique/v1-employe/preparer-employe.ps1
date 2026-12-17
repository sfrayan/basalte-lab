# Fait de PC-NVIDIA un employé IA : bureau, contrat de travail, garde-fous, Discord, tâches planifiées.
# À lancer SUR PC-NVIDIA, en double-cliquant sur lancer-preparation.cmd (fenêtre normale, pas administrateur).
# Peut être relancé sans risque : chaque étape vérifie ce qui est déjà fait.
# Ne télécharge rien, ne supprime aucun modèle, ne touche ni à Docker ni à WSL.
# -Auto : sans questions (lancé à distance par Claude) ; garde la veille coupée, laisse Discord pour plus tard.
param([switch]$Auto)
$ErrorActionPreference = "Stop"
$Ici = $PSScriptRoot
if ($Auto) { Start-Transcript -Path (Join-Path $Ici "journal-preparation.txt") -Force | Out-Null }
$Lignes = New-Object System.Collections.Generic.List[string]
function Ajouter-Ligne([string]$Texte, [string]$Couleur = "Gray") { $Lignes.Add($Texte); Write-Host $Texte -ForegroundColor $Couleur }
function Demander-Accord([string]$Question) { (Read-Host "$Question (o/n)") -match '^[oOyY]' }
function Ecrire-Texte([string]$Chemin, [string]$Texte) { [IO.File]::WriteAllText($Chemin, $Texte, (New-Object Text.UTF8Encoding $false)) }
function Invoke-Hermes([string[]]$Arguments) {
    $ErrorActionPreference = "Continue"
    $sortie = (& $script:Hermes @Arguments 2>&1 | ForEach-Object { "$_" }) -join "`n"
    if ($LASTEXITCODE -ne 0) { throw "Échec de : hermes $($Arguments -join ' ')`n$sortie" }
    return $sortie
}
function Lire-Env([string]$Nom) {
    $f = Join-Path $script:HermesHome ".env"
    if (-not (Test-Path $f)) { return $null }
    $l = Select-String -Path $f -Pattern "^\s*$Nom\s*=\s*\S" | Select-Object -First 1
    if ($l) { return $true } else { return $null }
}

if (-not $Auto -and ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw "Fenêtre administrateur : fermez-la et double-cliquez sur lancer-preparation.cmd sans « Exécuter en tant qu'administrateur »."
}
Ajouter-Ligne "=== Préparation de l'employé IA, $(Get-Date -Format 'dd/MM/yyyy HH:mm')" Cyan

# --- 0. Le cerveau et Hermes sont là -------------------------------------------------------------
try { $tags = Invoke-RestMethod "http://127.0.0.1:11434/api/tags" -TimeoutSec 10 } catch { throw "Ollama ne répond pas : ouvrez l'application Ollama, puis relancez." }
if (-not ($tags.models.name -contains "qwen4-uncensored:latest")) { throw "Le modèle qwen4-uncensored n'est pas dans Ollama : prévenez Claude." }
$Hermes = (Get-Command hermes -ErrorAction SilentlyContinue).Source
foreach ($c in "$env:LOCALAPPDATA\hermes\bin\hermes.exe", "$env:LOCALAPPDATA\hermes\hermes-agent\venv\Scripts\hermes.exe") { if (-not $Hermes -and (Test-Path $c)) { $Hermes = $c } }
if (-not $Hermes) { throw "Hermes est introuvable : prévenez Claude." }
$HermesHome = if ($env:HERMES_HOME) { $env:HERMES_HOME } else { Join-Path $env:LOCALAPPDATA "hermes" }

# Garde-fou : depuis le 16/12/2026, SOUL.md est l'âme de Nestor, composée par lab\basalte.py, et la recherche
# d'offres est à Tirésias. Ce script écraserait les deux : il s'arrête avant de toucher à quoi que ce soit.
$soulActuel = Join-Path $HermesHome "SOUL.md"
if ((Test-Path $soulActuel) -and (Select-String -Path $soulActuel -Pattern "Basalte Lab|Basalte Lab" -Quiet)) {
    throw "La Ruche de Basalte Lab est en place : ce script écraserait l'âme de Nestor. Rien n'a été modifié. Pour changer une âme ou une tâche, voir lab\LISEZMOI.md."
}
Ajouter-Ligne "Cerveau : qwen4-uncensored dans Ollama. Hermes : $((Invoke-Hermes @('--version')).Split("`n")[0])" Green

# --- 1. Le bureau --------------------------------------------------------------------------------
$Bureau = Join-Path $HOME "Employe"
foreach ($d in "entree", "sortie", "offres", "rapports", "notes", "corbeille") { New-Item -ItemType Directory -Force (Join-Path $Bureau $d) | Out-Null }
Copy-Item (Join-Path $Ici "AGENTS.md") (Join-Path $Bureau "AGENTS.md") -Force
if (-not (Test-Path "$Bureau\notes\profil-recherche.md")) { Copy-Item (Join-Path $Ici "profil-recherche.md") "$Bureau\notes\profil-recherche.md" }
if (-not (Test-Path "$Bureau\notes\journal.md")) { Ecrire-Texte "$Bureau\notes\journal.md" "# Journal de l'employé`r`n" }
if (-not (Test-Path "$Bureau\offres\deja-vues.txt")) { Ecrire-Texte "$Bureau\offres\deja-vues.txt" "" }
Ajouter-Ligne "Bureau : $Bureau (entree, sortie, offres, rapports, notes, corbeille)" Green

# --- 2. Le contrat de travail (SOUL.md) ------------------------------------------------------------
$soul = Join-Path $HermesHome "SOUL.md"
if ((Test-Path $soul) -and ((Get-FileHash $soul).Hash -ne (Get-FileHash (Join-Path $Ici "SOUL.md")).Hash)) {
    $copie = Join-Path $HermesHome ("SOUL.avant-employe-{0}.md" -f (Get-Date -Format "yyyyMMdd-HHmmss"))
    Copy-Item $soul $copie
    Ajouter-Ligne "Ancien SOUL.md gardé sous $copie"
}
Copy-Item (Join-Path $Ici "SOUL.md") $soul -Force
Ajouter-Ligne "Contrat de travail : $soul" Green

# --- 3. Les garde-fous ---------------------------------------------------------------------------
$interdits = @('*diskpart*', '*bcdedit*', '*vssadmin*delete*', '*wbadmin*delete*', '*cipher*/w*', '*format-volume*', '*clear-disk*',
    '*Set-ExecutionPolicy*', '*Set-MpPreference*', '*Add-MpPreference*', '*netsh*firewall*', '*reg delete*', '*reg add*HKLM*',
    '*Remove-Item*\Windows*', '*shutdown*', '*Restart-Computer*', '*Stop-Computer*', '*runas*', '*-Verb RunAs*', '*net user*',
    '*net localgroup*', '*schtasks*', '*ollama rm*', '*ollama delete*', '*docker*', '*wsl*', '*opencode*', '*yolo*',
    '*hermes*config*set*', '*hermes*config*unset*', '*hermes*config.yaml*', '*Invoke-Expression*', '*iex*irm*', '*irm*|*iex*',
    '*iwr*|*iex*', '*curl*|*sh*', '*linkedin.com*', '*indeed.*', '*welcometothejungle*', '*apec.fr*', '*jooble*', '*fitly*')
$sites = @('linkedin.com', '*.linkedin.com', 'indeed.com', '*.indeed.com', 'indeed.fr', '*.indeed.fr', 'welcometothejungle.com',
    '*.welcometothejungle.com', 'apec.fr', '*.apec.fr', 'jooble.org', '*.jooble.org', '*jooble*', '*fitly*')
function Liste-Yaml([string[]]$Valeurs) { "[" + (($Valeurs | ForEach-Object { "'$_'" }) -join ", ") + "]" }
$reglages = [ordered]@{
    "approvals.mode"             = "manual"     # chaque commande à risque attend ton accord
    "approvals.timeout"          = "300"        # sans réponse en 5 minutes : refusé
    "approvals.cron_mode"        = "deny"       # la nuit, personne pour répondre : refusé
    "approvals.unattended_mode"  = "deny"
    "approvals.deny"             = (Liste-Yaml $interdits)
    "security.redact_secrets"    = "true"
    "security.website_blocklist.enabled" = "true"
    "security.website_blocklist.domains" = (Liste-Yaml $sites)
    "checkpoints.enabled"        = "true"       # copie avant chaque modification : /rollback pour annuler
    "terminal.cwd"               = $Bureau
    "HERMES_WRITE_SAFE_ROOT"     = "$Bureau;$HermesHome"
    "HERMES_TIMEZONE"            = "Europe/Paris"
}
foreach ($k in $reglages.Keys) { Invoke-Hermes @("config", "set", $k, $reglages[$k]) | Out-Null }
$config = Get-Content (Join-Path $HermesHome "config.yaml") -Raw -Encoding UTF8
foreach ($attendu in "mode:\s*['`"]?manual", "cron_mode:\s*['`"]?deny", "diskpart", "linkedin\.com", "Employe") {
    if ($config -notmatch $attendu) { throw "Un garde-fou n'a pas été enregistré ($attendu) : n'utilisez pas encore l'employé, prévenez Claude." }
}
Ajouter-Ligne "Garde-fous : accord demandé pour chaque commande à risque, $($interdits.Count) commandes interdites, $($sites.Count) sites bloqués, annulation possible, écriture limitée au bureau" Green

# --- 4. Toujours allumé --------------------------------------------------------------------------
if ($Auto -or (Demander-Accord "`nPC-NVIDIA ne se met plus jamais en veille quand il est branché ? (l'écran, lui, peut toujours s'éteindre)")) {
    powercfg /change standby-timeout-ac 0; powercfg /change hibernate-timeout-ac 0
    Ajouter-Ligne "Veille : désactivée sur secteur" Green
} else { Ajouter-Ligne "Veille : laissée telle quelle (l'employé s'arrête quand le PC dort)" Yellow }

# --- 5. Le gardien du PC -------------------------------------------------------------------------
$scripts = Join-Path $HermesHome "scripts"
New-Item -ItemType Directory -Force $scripts | Out-Null
Copy-Item (Join-Path $Ici "gardien.py") (Join-Path $scripts "gardien.py") -Force
$py = Get-ChildItem (Join-Path $HermesHome "installs"), (Join-Path $HermesHome "hermes-agent") -Recurse -Depth 6 -Filter python.exe -ErrorAction SilentlyContinue | Where-Object { $_.FullName -match '\\(venv|python)' } | Select-Object -First 1
if ($py) {
    $ErrorActionPreference = "Continue"; $ronde = & $py.FullName (Join-Path $scripts "gardien.py") 2>&1; $ErrorActionPreference = "Stop"
    $etat = Get-Content "$Bureau\notes\etat-pc.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    Ajouter-Ligne ("Gardien : carte {0} °C, C: {1} Go libres, Ollama {2}" -f $(if ($etat.carte_graphique) { $etat.carte_graphique.temperature } else { "?" }), $etat.disque_c_libre_go, $(if ($etat.ollama.repond) { "en marche" } else { "ARRÊTÉ" })) Green
    if ($ronde) { Ajouter-Ligne "  $($ronde -join ' ')" Yellow }
} else { Ajouter-Ligne "Gardien : installé (pas d'essai, Python de Hermes introuvable)" Yellow }

# --- 6. Le téléphone : Discord -------------------------------------------------------------------
if (-not $Auto -and -not (Lire-Env "DISCORD_BOT_TOKEN")) {
    Write-Host @"

=== Discord : crée le bot de ton employé (5 minutes, sur ce PC ou ton téléphone)
 1. Va sur https://discord.com/developers/applications et connecte-toi.
 2. New Application > donne-lui un nom (par exemple Employé) > Create.
 3. À gauche, Bot : mets « Public Bot » sur OFF.
 4. Toujours dans Bot, active « Server Members Intent » ET « Message Content Intent », puis Save Changes.
 5. Toujours dans Bot : Reset Token, puis Copy. Ne montre ce jeton à personne (ni à Claude).
 6. Dans Discord, il te faut un serveur à toi : sinon, crée-en un (bouton + à gauche > Créer le mien).
 7. Paramètres Discord > Avancés : active le « Mode développeur » (pour copier ton identifiant).
Ensuite, l'assistant de Hermes te demandera le jeton, te donnera le lien pour inviter le bot sur ton serveur,
et te demandera ton identifiant Discord (clic droit sur ton nom > Copier l'identifiant).
"@ -ForegroundColor Cyan
    if (Demander-Accord "Le bot est créé et son jeton copié ?") {
        Write-Host "`nDans l'assistant, choisis Discord." -ForegroundColor Cyan
        $ErrorActionPreference = "Continue"; & $Hermes gateway setup; $ErrorActionPreference = "Stop"
    }
}
$discord = Lire-Env "DISCORD_BOT_TOKEN"
if (-not $discord) { Ajouter-Ligne "Discord : pas encore relié. Relance ce script quand le bot est créé." Yellow }
elseif (-not (Lire-Env "DISCORD_ALLOWED_USERS")) { Ajouter-Ligne "Discord : relié, mais sans liste des personnes autorisées. Relance « hermes gateway setup » et donne ton identifiant Discord." Yellow; $discord = $null }
else { Ajouter-Ligne "Discord : relié, réservé à ton compte" Green }

# --- 7. Toujours en service : la passerelle démarre avec ta session ---------------------------------
if ($discord) {
    $statut = try { Invoke-Hermes @("gateway", "status") } catch { "$_" }
    if ($statut -match "Gateway process running|Running manually") { Invoke-Hermes @("gateway", "restart") | Out-Null }
    elseif ($statut -match "No gateway process detected") { Invoke-Hermes @("gateway", "start") | Out-Null }
    else {
        # Dans une connexion SSH, Windows donne « WORKGROUP » comme domaine : Hermes écrirait alors un compte introuvable dans la tâche
        if ($env:USERDOMAIN -ne $env:COMPUTERNAME) { $env:USERDOMAIN = $env:COMPUTERNAME }
        $ErrorActionPreference = "Continue"; & $Hermes gateway install --start-now --start-on-login; $ErrorActionPreference = "Stop" }
    Start-Sleep 5
    $statut = try { Invoke-Hermes @("gateway", "status") } catch { "$_" }
    Ajouter-Ligne "Passerelle : $(($statut -split "`n" | Where-Object { $_.Trim() } | Select-Object -First 2) -join ' / ')" Green

    if (-not $Auto -and -not (Lire-Env "DISCORD_HOME_CHANNEL")) {
        Write-Host "`nDans Discord, ouvre la conversation privée avec ton bot et écris : /sethome" -ForegroundColor Cyan
        Write-Host "C'est là qu'il t'enverra ses rapports et ses alertes." -ForegroundColor Cyan
        Read-Host "Puis appuie sur Entrée"
    }
}

# --- 8. L'agenda : les tâches planifiées --------------------------------------------------------
if ($discord -and (Lire-Env "DISCORD_HOME_CHANNEL")) {
    $offres = "Recherche d'offres du jour. Ton bureau est $Bureau. 1) Lis notes\profil-recherche.md : il donne les postes et la zone. 2) Fais 4 à 6 recherches web avec web_search, en combinant un poste et la zone, par exemple : offre emploi technicien helpdesk Île-de-France. 3) N'ouvre jamais une page de LinkedIn, Indeed, Welcome to the Jungle, Apec, Jooble ou Fitly : pour ces sites, garde seulement le titre et le lien donnés par la recherche. 4) Lis offres\deja-vues.txt et écarte les liens qui y sont déjà. 5) Écris les nouvelles offres dans offres\AAAA-MM-JJ.md avec la date du jour : titre, entreprise si elle est indiquée, ville, lien, site source. Puis ajoute leurs liens à la fin de offres\deja-vues.txt, un par ligne. 6) N'invente aucune offre : s'il n'y a rien de neuf, écris-le dans le fichier. Ne postule jamais et ne contacte personne. 7) Ajoute une ligne dans notes\journal.md."
    $rapport = "Rapport du matin pour ton patron, qu'il lira sur son téléphone. Ton bureau est $Bureau. Lis notes\etat-pc.json (état du PC écrit par le gardien), offres\AAAA-MM-JJ.md avec la date du jour (offres trouvées ce matin) et les lignes d'hier dans notes\journal.md. Écris un message court en français, en tutoyant : 1) Offres : les 5 plus intéressantes pour les postes de notes\profil-recherche.md, avec leur lien, ou rien de neuf. 2) PC : température de la carte graphique, place libre sur C:, IA en marche ou non, redémarrage de Windows en attente ou non. 3) Hier : ce que tu as fait. 4) Ce qui attend ton patron. Aucune donnée personnelle. N'invente rien : si un fichier manque, dis-le. Enregistre aussi ce rapport dans rapports\AAAA-MM-JJ.md et ajoute une ligne dans notes\journal.md. Ta réponse finale est le message envoyé à ton patron."
    $taches = @(
        @{ Nom = "Gardien du PC"; Args = @("cron", "create", "every 30m", "--no-agent", "--script", "gardien.py", "--name", "Gardien du PC", "--deliver", "discord"); Quand = "toutes les 30 minutes, message seulement en cas de souci" },
        @{ Nom = "Recherche d'offres"; Args = @("cron", "create", "0 7 * * *", $offres, "--name", "Recherche d'offres", "--deliver", "local"); Quand = "chaque jour à 7 h 00" },
        @{ Nom = "Rapport du matin"; Args = @("cron", "create", "45 7 * * *", $rapport, "--name", "Rapport du matin", "--deliver", "discord"); Quand = "chaque jour à 7 h 45, sur Discord" }
    )
    $liste = try { Invoke-Hermes @("cron", "list") } catch { "" }
    foreach ($t in $taches) {
        if ($liste -match [regex]::Escape($t.Nom)) { Ajouter-Ligne "Tâche « $($t.Nom) » : déjà planifiée" Green; continue }
        Invoke-Hermes $t.Args | Out-Null
        Ajouter-Ligne "Tâche « $($t.Nom) » : planifiée, $($t.Quand)" Green
    }
} else { Ajouter-Ligne "Tâches planifiées : en attente de Discord (relance ce script ensuite)" Yellow }

# --- 9. Compte rendu pour Claude (aucun secret dedans) -------------------------------------------
$Lignes.Add("--- hermes gateway status"); $Lignes.Add($(try { Invoke-Hermes @("gateway", "status") } catch { "$_" }))
$Lignes.Add("--- hermes cron list"); $Lignes.Add($(try { Invoke-Hermes @("cron", "list") } catch { "$_" }))
$cr = Join-Path ([Environment]::GetFolderPath("Desktop")) "employe-installation.txt"
Ecrire-Texte $cr ($Lignes -join "`r`n")
Write-Host @"

C'est fini. Pour essayer ton employé, écris-lui dans Discord, en message privé :
    Présente-toi et rappelle-moi tes règles.
puis :
    Fais la recherche d'offres du jour, puis le rapport du matin.
Quand il demande une autorisation, lis la commande avant d'accepter.

Compte rendu pour Claude sur le Bureau : employe-installation.txt
"@ -ForegroundColor Cyan
if ($Auto) { Stop-Transcript | Out-Null } else { Read-Host "Entrée pour fermer" }
