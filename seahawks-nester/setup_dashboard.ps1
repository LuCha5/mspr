# Script d'installation/build du dashboard React
# Usage: .\setup_dashboard.ps1

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Configuration Dashboard React" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

$reactDir = "dashboard-react"
$distDir = "$reactDir\dist"

# Vérifier si Node.js est installé
Write-Host "🔍 Vérification de Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "✅ Node.js installé: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Node.js n'est pas installé!" -ForegroundColor Red
    Write-Host "   Téléchargez-le sur: https://nodejs.org/" -ForegroundColor Yellow
    exit 1
}

# Vérifier si le dossier React existe
if (-Not (Test-Path $reactDir)) {
    Write-Host "❌ Dossier $reactDir introuvable!" -ForegroundColor Red
    exit 1
}

Set-Location $reactDir

# Installer les dépendances si nécessaire
if (-Not (Test-Path "node_modules")) {
    Write-Host "📦 Installation des dépendances npm..." -ForegroundColor Yellow
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Erreur lors de l'installation npm" -ForegroundColor Red
        exit 1
    }
    Write-Host "✅ Dépendances installées" -ForegroundColor Green
} else {
    Write-Host "✅ Dépendances npm déjà installées" -ForegroundColor Green
}

# Builder le projet React
Write-Host ""
Write-Host "🔨 Build du dashboard React..." -ForegroundColor Yellow
npm run build
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Erreur lors du build" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "✅ Dashboard React buildé avec succès!" -ForegroundColor Green
Write-Host ""
Write-Host "📁 Fichiers générés dans: $distDir" -ForegroundColor Cyan
Write-Host ""
Write-Host "🚀 Vous pouvez maintenant lancer le Nester:" -ForegroundColor Yellow
Write-Host "   python nester.py" -ForegroundColor White
Write-Host ""
