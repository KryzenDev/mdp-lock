<#
    Cree un raccourci "MDP Lock.lnk" a la racine du projet, avec le logo en icone.

    Un fichier .bat ne peut pas porter d'icone personnalisee : Windows lui impose
    toujours l'icone generique des fichiers de commandes. Un raccourci, si.

    Le raccourci contient des chemins absolus : il est donc genere localement
    (et ignore par git) plutot que versionne.

        powershell -ExecutionPolicy Bypass -File tools\creer_raccourci.ps1
#>

$racine = Split-Path -Parent $PSScriptRoot
$script = Join-Path $racine "mdp_lock.py"
$icone = Join-Path $racine "assets\icon.ico"
$lien = Join-Path $racine "MDP Lock.lnk"

if (-not (Test-Path $script)) { throw "Introuvable : $script" }

# pythonw lance l'app sans fenetre de console noire.
# On demande son chemin reel a Python : les alias du Microsoft Store
# (WindowsApps) sont de simples stubs, peu fiables comme cible de raccourci.
$python = $null
try {
    $reel = & python -c "import os,sys; d=os.path.dirname(sys.executable); w=os.path.join(d,'pythonw.exe'); print(w if os.path.exists(w) else sys.executable)"
    if ($LASTEXITCODE -eq 0 -and (Test-Path $reel)) { $python = $reel }
} catch {}

if (-not $python) { $python = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source }
if (-not $python) { $python = (Get-Command python.exe -ErrorAction SilentlyContinue).Source }
if (-not $python) { throw "Python introuvable dans le PATH." }

$shell = New-Object -ComObject WScript.Shell
$raccourci = $shell.CreateShortcut($lien)
$raccourci.TargetPath = $python
$raccourci.Arguments = "`"$script`""
$raccourci.WorkingDirectory = $racine
$raccourci.Description = "MDP Lock - Generateur de mots de passe securise"
if (Test-Path $icone) { $raccourci.IconLocation = "$icone,0" }
$raccourci.Save()

Write-Host "Raccourci cree : $lien"
Write-Host "Cible          : $python"
