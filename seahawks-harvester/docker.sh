#!/bin/bash

###############################################################################
# Script de gestion Docker - Seahawks Harvester
# Usage: ./docker.sh [commande]
###############################################################################

case "$1" in
  start)
    echo "🚀 Démarrage des conteneurs..."
    docker-compose up -d
    echo "✅ Démarré ! Dashboard sur http://localhost:5000"
    ;;
    
  stop)
    echo "⏸️  Arrêt des conteneurs..."
    docker-compose down
    echo "✅ Arrêté !"
    ;;
    
  restart)
    echo "🔄 Redémarrage..."
    docker-compose restart
    echo "✅ Redémarré !"
    ;;
    
  logs)
    echo "📋 Logs en direct (Ctrl+C pour quitter)..."
    docker-compose logs -f
    ;;
    
  status)
    echo "📊 Statut des conteneurs:"
    docker-compose ps
    ;;
    
  build)
    echo "🔨 Build de l'image..."
    docker-compose build
    echo "✅ Build terminé !"
    ;;
    
  clean)
    echo "🧹 Nettoyage complet..."
    docker-compose down -v
    docker rmi seahawks-harvester:1.0.0 2>/dev/null || true
    echo "✅ Nettoyé !"
    ;;
    
  *)
    echo "Usage: ./docker.sh [commande]"
    echo ""
    echo "Commandes disponibles:"
    echo "  start    - Démarre les conteneurs"
    echo "  stop     - Arrête les conteneurs"
    echo "  restart  - Redémarre les conteneurs"
    echo "  logs     - Affiche les logs en direct"
    echo "  status   - Affiche le statut"
    echo "  build    - Rebuild l'image"
    echo "  clean    - Nettoyage complet"
    echo ""
    echo "Exemples:"
    echo "  ./docker.sh start"
    echo "  ./docker.sh logs"
    ;;
esac
