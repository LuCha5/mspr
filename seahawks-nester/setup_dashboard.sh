#!/bin/bash
# Script d'installation/build du dashboard React (Linux/Mac)
# Usage: bash setup_dashboard.sh

echo "============================================"
echo "  Configuration Dashboard React"
echo "============================================"
echo ""

REACT_DIR="dashboard-react"
DIST_DIR="$REACT_DIR/dist"

# Vérifier si Node.js est installé
echo "🔍 Vérification de Node.js..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo "✅ Node.js installé: $NODE_VERSION"
else
    echo "❌ Node.js n'est pas installé!"
    echo "   Installez-le avec: sudo apt-get install nodejs npm"
    exit 1
fi

# Vérifier si le dossier React existe
if [ ! -d "$REACT_DIR" ]; then
    echo "❌ Dossier $REACT_DIR introuvable!"
    exit 1
fi

cd "$REACT_DIR"

# Installer les dépendances si nécessaire
if [ ! -d "node_modules" ]; then
    echo "📦 Installation des dépendances npm..."
    npm install
    if [ $? -ne 0 ]; then
        echo "❌ Erreur lors de l'installation npm"
        exit 1
    fi
    echo "✅ Dépendances installées"
else
    echo "✅ Dépendances npm déjà installées"
fi

# Builder le projet React
echo ""
echo "🔨 Build du dashboard React..."
npm run build
if [ $? -ne 0 ]; then
    echo "❌ Erreur lors du build"
    exit 1
fi

echo ""
echo "✅ Dashboard React buildé avec succès!"
echo ""
echo "📁 Fichiers générés dans: $DIST_DIR"
echo ""
echo "🚀 Vous pouvez maintenant lancer le Nester:"
echo "   python nester.py"
echo ""
