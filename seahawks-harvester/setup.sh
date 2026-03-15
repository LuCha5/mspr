#!/bin/bash

###############################################################################
# Script d'installation automatique - Seahawks Harvester
# Usage: sudo bash setup.sh
# Description: Configure et installe le Harvester en quelques questions
###############################################################################

set -e

echo "============================================================"
echo "  🏈 Installation Seahawks Harvester"
echo "  Configuration automatique simplifiée"
echo "============================================================"
echo ""

# Vérifier qu'on est bien sur Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "❌ Erreur: Ce script fonctionne uniquement sur Linux"
    exit 1
fi

# Vérifier les privilèges root pour certaines installations
if [ "$EUID" -ne 0 ]; then 
    echo "⚠️  Certaines étapes nécessitent sudo. Relancez avec: sudo bash setup.sh"
    exit 1
fi

echo "📋 Collecte des informations..."
echo ""

# Demander l'ID de la franchise
read -p "ID de la franchise (ex: franchise_01): " FRANCHISE_ID
if [ -z "$FRANCHISE_ID" ]; then
    FRANCHISE_ID="franchise_$(hostname)"
    echo "   -> Utilisation de: $FRANCHISE_ID"
fi

# Demander le nom de la franchise
read -p "Nom de la franchise (ex: Seattle Seahawks): " FRANCHISE_NAME
if [ -z "$FRANCHISE_NAME" ]; then
    FRANCHISE_NAME="Franchise $(hostname)"
    echo "   -> Utilisation de: $FRANCHISE_NAME"
fi

# Nettoyer les caractères spéciaux du nom
FRANCHISE_NAME=$(echo "$FRANCHISE_NAME" | iconv -f UTF-8 -t ASCII//TRANSLIT 2>/dev/null || echo "$FRANCHISE_NAME")

# Détecter automatiquement le réseau local
DEFAULT_NETWORK=$(ip route | grep -oP '(?<=src )\S+' | head -1 | sed 's/\.[0-9]*$/.0\/24/')
read -p "Reseau a scanner (detecte: $DEFAULT_NETWORK): " SCAN_NETWORK
if [ -z "$SCAN_NETWORK" ]; then
    SCAN_NETWORK="$DEFAULT_NETWORK"
fi
echo "   -> Scan du reseau: $SCAN_NETWORK"

# IP du Nester (IMPORTANT)
echo ""
echo "Configuration du Nester (serveur central)"
read -p "   IP ou domaine du Nester (ex: 192.168.1.178): " NESTER_IP
if [ -z "$NESTER_IP" ]; then
    echo "   Pas d'IP fournie - Mode local uniquement"
    NESTER_URL=""
else
    read -p "   Port du Nester (defaut: 8080): " NESTER_PORT
    NESTER_PORT=${NESTER_PORT:-8080}
    NESTER_URL="http://$NESTER_IP:$NESTER_PORT"
    echo "   -> URL Nester: $NESTER_URL"
fi

# Ports à scanner
read -p "Ports a scanner (defaut: 22,80,443,3389,8080): " SCAN_PORTS
SCAN_PORTS=${SCAN_PORTS:-"22,80,443,3389,8080"}

# Intervalle de scan
read -p "Intervalle entre scans en secondes (defaut: 3600 = 1h): " SCAN_INTERVAL
SCAN_INTERVAL=${SCAN_INTERVAL:-3600}

echo ""
echo "============================================================"
echo "  📦 Installation des dépendances"
echo "============================================================"

# Mise à jour du système
echo "🔄 Mise à jour du système..."
apt-get update -qq > /dev/null 2>&1

# Installer Python et les outils
echo "🐍 Installation de Python et dépendances..."
apt-get install -y python3 python3-pip python3-venv python3-dev nmap curl > /dev/null 2>&1

# Créer le répertoire d'installation
INSTALL_DIR="/opt/seahawks-harvester"
echo "📁 Création du répertoire: $INSTALL_DIR"
mkdir -p "$INSTALL_DIR"

# Copier les fichiers (si on est dans le dossier source)
if [ -f "harvester.py" ]; then
    echo "📋 Copie des fichiers..."
    cp -r . "$INSTALL_DIR/"
    cd "$INSTALL_DIR"
else
    echo "⚠️  Fichiers source non trouvés. Assurez-vous d'être dans le dossier seahawks-harvester"
    cd "$INSTALL_DIR"
fi

# Créer l'environnement virtuel Python
echo "🔧 Création de l'environnement virtuel Python..."
python3 -m venv venv
source venv/bin/activate

# Installer les dépendances Python
echo "📥 Installation des bibliothèques Python..."
if [ -f "requirements.txt" ]; then
    pip install -q --upgrade pip > /dev/null 2>&1
    pip install -q -r requirements.txt > /dev/null 2>&1
else
    pip install -q python-nmap requests > /dev/null 2>&1
fi

# Créer le fichier de configuration
echo ""
echo "============================================================"
echo "  ⚙️  Génération de la configuration"
echo "============================================================"

cat > config.json << EOF
{
  "franchise_id": "$FRANCHISE_ID",
  "franchise_name": "$FRANCHISE_NAME",
  "scan_network": "$SCAN_NETWORK",
  "scan_ports": "$SCAN_PORTS",
  "wan_test_host": "8.8.8.8",
  "report_dir": "reports",
  "log_dir": "logs",
  "scan_interval": $SCAN_INTERVAL$([ -n "$NESTER_URL" ] && echo "," || echo "")
$([ -n "$NESTER_URL" ] && echo "  \"nester_url\": \"$NESTER_URL\"")
}
EOF

echo "✅ Configuration générée: $INSTALL_DIR/config.json"

# Créer les répertoires nécessaires
mkdir -p reports logs

# Tester la configuration
echo ""
echo "============================================================"
echo "  🧪 Test de la configuration"
echo "============================================================"

# Vérifier nmap
if command -v nmap &> /dev/null; then
    echo "✅ nmap installé: $(nmap --version | head -1)"
else
    echo "❌ nmap non trouvé"
fi

# Vérifier Python
if [ -f "venv/bin/python" ]; then
    echo "✅ Python venv créé: $(venv/bin/python --version)"
else
    echo "❌ Environnement Python non créé"
fi

# Test de connectivité avec le Nester
if [ -n "$NESTER_URL" ]; then
    echo "🔗 Test de connexion au Nester..."
    if curl -s --connect-timeout 3 "$NESTER_URL/api/status" > /dev/null 2>&1; then
        echo "✅ Nester accessible: $NESTER_URL"
    else
        echo "⚠️  Nester non accessible (il sera peut-être disponible plus tard)"
    fi
fi

# Créer l'utilisateur dédié
echo ""
echo "============================================================"
echo "  👤 Création de l'utilisateur dédié"
echo "============================================================"

if ! id "harvester" &>/dev/null; then
    useradd -r -s /bin/bash -d "$INSTALL_DIR" harvester
    echo "✅ Utilisateur 'harvester' créé"
else
    echo "ℹ️  Utilisateur 'harvester' existe déjà"
fi

chown -R harvester:harvester "$INSTALL_DIR"

# Créer le service systemd
echo ""
echo "============================================================"
echo "  🔧 Configuration du service systemd"
echo "============================================================"

cat > /etc/systemd/system/seahawks-harvester.service << EOF
[Unit]
Description=Seahawks Harvester - Agent de monitoring réseau
After=network.target
Wants=network-online.target

[Service]
Type=simple
User=harvester
Group=harvester
WorkingDirectory=$INSTALL_DIR
ExecStart=$INSTALL_DIR/venv/bin/python $INSTALL_DIR/harvester.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

# Sécurité
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=$INSTALL_DIR/reports $INSTALL_DIR/logs

[Install]
WantedBy=multi-user.target
EOF

echo "✅ Service systemd créé: /etc/systemd/system/seahawks-harvester.service"

# Activer et démarrer le service
systemctl daemon-reload
systemctl enable seahawks-harvester.service

echo ""
read -p "🚀 Voulez-vous démarrer le service maintenant ? (o/N): " START_NOW

if [[ "$START_NOW" =~ ^[Oo]$ ]]; then
    systemctl start seahawks-harvester.service
    sleep 2
    echo ""
    echo "📊 Statut du service:"
    systemctl status seahawks-harvester.service --no-pager -l
fi

# Résumé final
echo ""
echo "============================================================"
echo "  🎉 Installation terminée !"
echo "============================================================"
echo ""
echo "📝 Configuration résumée:"
echo "   - Franchise: $FRANCHISE_NAME ($FRANCHISE_ID)"
echo "   - Réseau: $SCAN_NETWORK"
echo "   - Nester: ${NESTER_URL:-Mode local uniquement}"
echo "   - Intervalle: ${SCAN_INTERVAL}s"
echo ""
echo "🔧 Commandes utiles:"
echo "   - Démarrer:    sudo systemctl start seahawks-harvester"
echo "   - Arrêter:     sudo systemctl stop seahawks-harvester"
echo "   - Redémarrer:  sudo systemctl restart seahawks-harvester"
echo "   - Statut:      sudo systemctl status seahawks-harvester"
echo "   - Logs:        sudo journalctl -u seahawks-harvester -f"
echo ""
echo "📁 Répertoires:"
echo "   - Installation: $INSTALL_DIR"
echo "   - Rapports:     $INSTALL_DIR/reports/"
echo "   - Logs:         $INSTALL_DIR/logs/"
echo ""
echo "💡 Pour modifier la config: sudo nano $INSTALL_DIR/config.json"
echo "   Puis redémarrer: sudo systemctl restart seahawks-harvester"
echo ""
echo "🌐 Dashboard Nester: ${NESTER_URL:-Non configuré}"
echo ""
echo "✅ Le Harvester scannera automatiquement toutes les ${SCAN_INTERVAL}s"
echo ""
