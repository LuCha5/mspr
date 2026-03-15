# Seahawks Monitoring System

Projet MSPR de supervision reseau distribue pour franchises NFL.

Le depot contient deux composants :
- Seahawks Nester : serveur central Flask avec dashboard React
- Seahawks Harvester : agent local de scan reseau avec dashboard local

## Structure
- seahawks-nester/ : API centrale, collecte des rapports, dashboard
- seahawks-harvester/ : scan local, generation des rapports, upload vers Nester
- data/ : exemples de sondes et rapports generes
- documentation/ : documentation complete, deploiement, exploitation

## Prerequis
- Python 3.9+
- Docker et Docker Compose
- Node.js 18+ uniquement pour rebuild les dashboards React

## Lancement rapide
### Nester
```bash
cd seahawks-nester
docker-compose up -d
```

Accessible sur le port 8000.

### Harvester
```bash
cd seahawks-harvester
docker-compose up -d
```

Accessible sur le port 5000.

## Configuration
- Nester : definir les variables d'environnement dans .env
- Harvester : adapter config.json a la franchise et au reseau local

## Notes
- Les dashboards React sont inclus dans chaque composant
- Les donnees generees sont stockees dans data/
