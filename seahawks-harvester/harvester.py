#!/usr/bin/env python3
"""
Seahawks Harvester - Agent de scan réseau pour les franchises
Version: 1.0.0
Description: Scan réseau autonome pour détection d'équipements et mesure de latence
"""

import json
import logging
import os
import socket
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import nmap
import requests


class SeahawksHarvester:
    """Agent de scan réseau pour supervision de franchises"""
    
    VERSION = "1.0.0"
    
    def __init__(self, config_path: str = "config.json"):
        """Initialise le Harvester avec la configuration"""
        self.config = self._load_config(config_path)
        self.scan_results = []
        self.report_dir = Path(self.config.get("report_dir", "reports"))
        self.report_dir.mkdir(exist_ok=True)
        
        # Configuration du logger
        self._setup_logging()
        self.logger.info(f"Seahawks Harvester v{self.VERSION} démarré")
        
        # Initialisation du scanner nmap
        self.nm = nmap.PortScanner()
    
    def _load_config(self, config_path: str) -> Dict:
        """Charge la configuration depuis un fichier JSON"""
        if not os.path.exists(config_path):
            # Configuration par défaut
            default_config = {
                "franchise_id": "franchise_01",
                "franchise_name": "Seattle Seahawks",
                "scan_network": "192.168.1.0/24",
                "scan_ports": "22,80,443,3389,8080",
                "wan_test_host": "8.8.8.8",
                "report_dir": "reports",
                "log_dir": "logs",
                "scan_interval": 3600
            }
            # Sauvegarder la config par défaut
            with open(config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            return default_config
        
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def _setup_logging(self):
        """Configure le système de logging en format JSON"""
        log_dir = Path(self.config.get("log_dir", "logs"))
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / f"harvester_{datetime.now().strftime('%Y%m%d')}.log"
        
        # Configuration du logger
        self.logger = logging.getLogger('SeahawksHarvester')
        self.logger.setLevel(logging.INFO)
        
        # Handler pour fichier
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        # Handler pour console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter JSON
        formatter = logging.Formatter(
            '{"timestamp": "%(asctime)s", "level": "%(levelname)s", '
            '"module": "%(name)s", "message": "%(message)s"}'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def measure_wan_latency(self, host: str = None, ping_count: int = 4) -> Optional[float]:
        """
        Mesure la latence WAN vers un hôte de test via connexion TCP (ne nécessite pas de privilèges)
        
        Args:
            host: Hôte de test (défaut: 8.8.8.8)
            ping_count: Nombre de tentatives pour la moyenne (défaut: 4)
        
        Returns:
            Latence moyenne en ms, ou None en cas d'erreur
        """
        if host is None:
            host = self.config.get("wan_test_host", "8.8.8.8")
        
        try:
            import socket
            import time
            
            latencies = []
            port = 53  # Port DNS (généralement ouvert)
            timeout = 2.0
            
            for i in range(ping_count):
                try:
                    start_time = time.time()
                    
                    # Créer socket TCP
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(timeout)
                    
                    # Tenter la connexion
                    sock.connect((host, port))
                    
                    # Calculer le temps de latence
                    latency_ms = (time.time() - start_time) * 1000
                    latencies.append(latency_ms)
                    
                    sock.close()
                    
                    # Petite pause entre les mesures
                    if i < ping_count - 1:
                        time.sleep(0.2)
                        
                except (socket.timeout, socket.error) as e:
                    self.logger.warning(f"Tentative {i+1}/{ping_count} vers {host}:{port} échouée: {e}")
                    continue
            
            if not latencies:
                self.logger.error(f"Aucune mesure de latence réussie vers {host}")
                return None
            
            # Calculer les statistiques
            avg_latency = sum(latencies) / len(latencies)
            min_latency = min(latencies)
            max_latency = max(latencies)
            
            self.logger.info(
                f"Latence WAN vers {host}: {len(latencies)}/{ping_count} mesures réussies | "
                f"Moyenne: {avg_latency:.2f}ms | Min: {min_latency:.2f}ms | Max: {max_latency:.2f}ms"
            )
            
            return round(avg_latency, 2)
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la mesure de latence vers {host}: {e}")
            return None
    
    def scan_network(self) -> Dict:
        """Effectue un scan complet du réseau local"""
        network = self.config.get("scan_network", "192.168.1.0/24")
        ports = self.config.get("scan_ports", "22,80,443,3389,8080")
        
        self.logger.info(f"Démarrage scan réseau: {network} ports: {ports}")
        
        scan_start = datetime.now()
        results = {
            "scan_id": f"scan_{scan_start.strftime('%Y%m%d_%H%M%S')}",
            "franchise_id": self.config.get("franchise_id"),
            "franchise_name": self.config.get("franchise_name"),
            "timestamp": scan_start.isoformat(),
            "harvester_version": self.VERSION,
            "network": network,
            "hosts": [],
            "summary": {
                "total_hosts": 0,
                "hosts_up": 0,
                "hosts_down": 0,
                "total_ports_open": 0
            }
        }
        
        try:
            # Scan du réseau
            self.nm.scan(hosts=network, arguments=f'-p {ports} -sV --max-retries 2 --host-timeout 30s')
            
            for host in self.nm.all_hosts():
                host_info = {
                    "ip": host,
                    "hostname": self.nm[host].hostname() or "Unknown",
                    "state": self.nm[host].state(),
                    "mac_address": self.nm[host].get('addresses', {}).get('mac', 'Unknown'),
                    "vendor": self.nm[host].get('vendor', {}).get(
                        self.nm[host].get('addresses', {}).get('mac', ''), 'Unknown'
                    ),
                    "os": self._extract_os_info(host),
                    "ports": []
                }
                
                # Ports ouverts
                if 'tcp' in self.nm[host]:
                    for port in self.nm[host]['tcp'].keys():
                        port_info = self.nm[host]['tcp'][port]
                        host_info['ports'].append({
                            "port": port,
                            "state": port_info['state'],
                            "service": port_info.get('name', 'unknown'),
                            "version": port_info.get('version', ''),
                            "product": port_info.get('product', '')
                        })
                        
                        if port_info['state'] == 'open':
                            results['summary']['total_ports_open'] += 1
                
                results['hosts'].append(host_info)
                results['summary']['total_hosts'] += 1
                
                if host_info['state'] == 'up':
                    results['summary']['hosts_up'] += 1
                else:
                    results['summary']['hosts_down'] += 1
            
            # Mesure latence WAN
            wan_latency = self.measure_wan_latency()
            results['wan_latency_ms'] = wan_latency
            
            scan_duration = (datetime.now() - scan_start).total_seconds()
            results['scan_duration_seconds'] = round(scan_duration, 2)
            
            self.logger.info(
                f"Scan terminé: {results['summary']['hosts_up']} hôtes actifs, "
                f"{results['summary']['total_ports_open']} ports ouverts"
            )
            
            # Sauvegarde du rapport
            self._save_report(results)
            
            return results
            
        except Exception as e:
            self.logger.error(f"Erreur lors du scan réseau: {str(e)}")
            results['error'] = str(e)
            return results
    
    def _extract_os_info(self, host: str) -> Dict:
        """Extrait les informations OS détectées"""
        os_info = {
            "name": "Unknown",
            "accuracy": 0
        }
        
        if 'osmatch' in self.nm[host] and len(self.nm[host]['osmatch']) > 0:
            best_match = self.nm[host]['osmatch'][0]
            os_info['name'] = best_match.get('name', 'Unknown')
            os_info['accuracy'] = int(best_match.get('accuracy', 0))
        
        return os_info
    
    def _save_report(self, results: Dict):
        """Sauvegarde le rapport de scan"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = self.report_dir / f"scan_report_{timestamp}.json"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        # Lien symbolique vers le dernier rapport
        latest_report = self.report_dir / "latest_report.json"
        if latest_report.exists():
            latest_report.unlink()
        
        # Copier le contenu du dernier rapport
        with open(latest_report, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Rapport sauvegardé: {report_file}")
    
    def get_last_report(self) -> Optional[Dict]:
        """Récupère le dernier rapport de scan"""
        latest_report = self.report_dir / "latest_report.json"
        
        if latest_report.exists():
            with open(latest_report, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def get_status(self) -> Dict:
        """Retourne le statut actuel du Harvester"""
        last_report = self.get_last_report()
        
        status = {
            "harvester_version": self.VERSION,
            "franchise_id": self.config.get("franchise_id"),
            "franchise_name": self.config.get("franchise_name"),
            "last_scan": None,
            "equipment_count": 0,
            "status": "ready"
        }
        
        if last_report:
            status['last_scan'] = last_report.get('timestamp')
            status['equipment_count'] = last_report['summary']['hosts_up']
            status['wan_latency_ms'] = last_report.get('wan_latency_ms')
        
        return status


class NesterUploader:
    """Gestionnaire d'upload vers le Nester"""
    
    def __init__(self, config_path: str = "config.json", heartbeat_interval: int = 300):
        self.config = self._load_config(config_path)
        self.nester_url = self.config.get("nester_url", "http://localhost:8000")
        self.franchise_id = self.config.get("franchise_id")
        self.heartbeat_interval = heartbeat_interval
        self.heartbeat_thread = None
        self.heartbeat_running = False
        
        self._setup_logging()
    
    def _load_config(self, config_path: str):
        """Charge la configuration"""
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def _setup_logging(self):
        """Configure le logging"""
        self.logger = logging.getLogger('NesterUploader')
        self.logger.setLevel(logging.INFO)
        
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def register_probe(self):
        """Enregistre la sonde auprès du Nester"""
        try:
            url = f"{self.nester_url}/api/probe/register"
            
            # Obtenir l'adresse IP locale
            try:
                # Créer une socket pour déterminer l'IP locale
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                local_ip = s.getsockname()[0]
                s.close()
            except Exception:
                # Fallback sur hostname si la méthode ci-dessus échoue
                try:
                    local_ip = socket.gethostbyname(socket.gethostname())
                except Exception:
                    local_ip = None
            
            data = {
                "franchise_id": self.config.get("franchise_id"),
                "franchise_name": self.config.get("franchise_name"),
                "ip_address": local_ip
            }
            
            response = requests.post(url, json=data, timeout=10)
            
            if response.status_code in [200, 201]:
                self.logger.info(f"Sonde enregistrée avec succès: {self.franchise_id} (IP: {local_ip})")
                return True
            else:
                self.logger.error(f"Erreur enregistrement sonde: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"Erreur lors de l'enregistrement: {str(e)}")
            return False
    
    def send_heartbeat(self):
        """Envoie un heartbeat au Nester"""
        try:
            url = f"{self.nester_url}/api/probe/{self.franchise_id}/heartbeat"
            response = requests.post(url, timeout=10)
            
            if response.status_code == 200:
                self.logger.info("Heartbeat envoyé avec succès")
                return True
            else:
                self.logger.warning(f"Erreur heartbeat: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"Erreur lors du heartbeat: {str(e)}")
            return False
    
    def upload_report(self, report_path: str):
        """Upload un rapport de scan vers le Nester"""
        try:
            with open(report_path, 'r', encoding='utf-8') as f:
                report_data = json.load(f)
            
            url = f"{self.nester_url}/api/probe/{self.franchise_id}/report"
            response = requests.post(url, json=report_data, timeout=30)
            
            if response.status_code == 201:
                self.logger.info(f"Rapport uploadé avec succès: {report_path}")
                return True
            else:
                self.logger.error(f"Erreur upload rapport: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"Erreur lors de l'upload: {str(e)}")
            return False
    
    def sync_latest_report(self):
        """Synchronise le dernier rapport avec le Nester"""
        report_dir = Path(self.config.get("report_dir", "reports"))
        latest_report = report_dir / "latest_report.json"
        
        if not latest_report.exists():
            self.logger.warning("Aucun rapport à synchroniser")
            return False
        
        return self.upload_report(str(latest_report))
    
    def sync_logs(self, max_lines: int = 500):
        """Upload les logs récents vers le Nester"""
        try:
            # Utiliser le fichier de log du jour
            log_dir = Path("logs")
            log_file = log_dir / f"harvester_{datetime.now().strftime('%Y%m%d')}.log"
            
            if not log_file.exists():
                self.logger.warning(f"Fichier de logs introuvable: {log_file}")
                return False
            
            # Lire les dernières lignes
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                recent_logs = lines[-max_lines:] if len(lines) > max_lines else lines
            
            # Préparer les données
            log_data = {
                'timestamp': datetime.now().isoformat(),
                'lines': ''.join(recent_logs),
                'total_lines': len(lines),
                'sent_lines': len(recent_logs)
            }
            
            url = f"{self.nester_url}/api/probe/{self.franchise_id}/logs"
            response = requests.post(url, json=log_data, timeout=30)
            
            if response.status_code in [200, 201]:
                self.logger.info(f"Logs uploadés avec succès ({len(recent_logs)} lignes)")
                return True
            else:
                self.logger.error(f"Erreur upload logs: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"Erreur lors de l'upload des logs: {str(e)}")
            return False
    
    def _heartbeat_loop(self):
        """Boucle interne pour envoyer des heartbeats périodiques"""
        while self.heartbeat_running:
            try:
                time.sleep(self.heartbeat_interval)
                if self.heartbeat_running:  # Vérifier à nouveau après le sleep
                    self.send_heartbeat()
            except Exception as e:
                self.logger.error(f"Erreur dans le thread heartbeat: {e}")
    
    def start_heartbeat_thread(self):
        """Démarre le thread de heartbeat en arrière-plan"""
        if self.heartbeat_thread is not None and self.heartbeat_thread.is_alive():
            self.logger.warning("Thread heartbeat déjà actif")
            return
        
        self.heartbeat_running = True
        self.heartbeat_thread = threading.Thread(
            target=self._heartbeat_loop,
            daemon=True
        )
        self.heartbeat_thread.start()
        self.logger.info(f"Thread heartbeat démarré (intervalle: {self.heartbeat_interval}s)")
    
    def stop_heartbeat_thread(self):
        """Arrête le thread de heartbeat"""
        if self.heartbeat_thread is not None:
            self.heartbeat_running = False
            self.heartbeat_thread.join(timeout=5)
            self.logger.info("Thread heartbeat arrêté")


def main():
    """Point d'entrée principal - Boucle de scan infinie"""
    harvester = SeahawksHarvester()
    
    print(f"\n{'='*60}")
    print(f"  Seahawks Harvester v{harvester.VERSION}")
    print(f"  Franchise: {harvester.config.get('franchise_name')}")
    print(f"{'='*60}\n")
    
    # Initialiser l'uploader Nester si configuré
    uploader = None
    nester_url = harvester.config.get('nester_url')
    
    if nester_url:
        print(f"🔗 Connexion au Nester: {nester_url}")
        
        # Intervalle de heartbeat (défaut: 300s = 5 minutes)
        heartbeat_interval = harvester.config.get('heartbeat_interval', 300)
        uploader = NesterUploader(heartbeat_interval=heartbeat_interval)
        
        print(f"💓 Heartbeat périodique: toutes les {heartbeat_interval}s ({heartbeat_interval//60} min)")
        
        # Enregistrer la sonde
        print("📝 Enregistrement auprès du Nester...")
        if uploader.register_probe():
            print("✅ Enregistrement réussi!")
            
            # Démarrer le thread de heartbeat
            print("💓 Démarrage du thread heartbeat...")
            uploader.start_heartbeat_thread()
            print("✅ Thread heartbeat actif!\n")
        else:
            print("⚠️  Échec enregistrement - continuation en mode local\n")
    else:
        print("ℹ️  Mode local uniquement (pas de nester_url configuré)\n")
    
    # Récupérer l'intervalle de scan (par défaut 3600 secondes = 1 heure)
    scan_interval = harvester.config.get('scan_interval', 3600)
    print(f"⏱️  Intervalle de scan: {scan_interval}s ({scan_interval//60} minutes)\n")
    print("💡 Utilisez dashboard.py pour voir l'interface web")
    print("🛑 Pour arrêter: sudo systemctl stop seahawks-harvester\n")
    
    # Boucle infinie de scan
    scan_count = 0
    while True:
        scan_count += 1
        print(f"\n{'='*60}")
        print(f"🔍 Scan #{scan_count} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")
        
        try:
            # Démarrage du scan
            results = harvester.scan_network()
            
            # Affichage des résultats
            print(f"\n✅ Scan termine en {results.get('scan_duration_seconds', 0):.2f}s")
            print(f"\n📊 Resume:")
            print(f"  - Hotes actifs: {results['summary']['hosts_up']}")
            print(f"  - Hotes inactifs: {results['summary']['hosts_down']}")
            print(f"  - Ports ouverts: {results['summary']['total_ports_open']}")
            print(f"  - Latence WAN: {results.get('wan_latency_ms', 'N/A')}ms")
            
            print(f"\n💾 Rapport sauvegarde dans: {harvester.report_dir}")
            
            # Uploader vers le Nester si disponible
            if uploader:
                print("📤 Envoi du rapport au Nester...")
                if uploader.sync_latest_report():
                    print("✅ Rapport envoyé avec succès!")
                else:
                    print("⚠️  Échec de l'envoi - rapport sauvegardé localement")
                
                # Envoyer les logs
                print("📋 Envoi des logs au Nester...")
                if uploader.sync_logs(max_lines=200):
                    print("✅ Logs envoyés avec succès!")
                else:
                    print("⚠️  Échec de l'envoi des logs")
                
                # Note: Le heartbeat est maintenant envoyé automatiquement toutes les 5 minutes
                # par un thread en arrière-plan (pas besoin de l'envoyer ici)
            
            # Attendre avant le prochain scan
            next_scan = datetime.now().timestamp() + scan_interval
            next_scan_time = datetime.fromtimestamp(next_scan).strftime('%H:%M:%S')
            print(f"\n⏳ Prochain scan dans {scan_interval}s (à {next_scan_time})")
            print("💤 En attente...\n")
            
            time.sleep(scan_interval)
            
        except KeyboardInterrupt:
            print("\n\n🛑 Arrêt demandé par l'utilisateur")
            if uploader:
                uploader.stop_heartbeat()
            break
        except Exception as e:
            harvester.logger.error(f"Erreur durant le scan: {e}")
            print(f"\n❌ Erreur durant le scan: {e}")
            print(f"⏳ Nouvelle tentative dans {scan_interval}s...\n")
            time.sleep(scan_interval)
    
    # Arrêter proprement le thread de heartbeat
    if uploader:
        uploader.stop_heartbeat()
    
    print("\n👋 Seahawks Harvester arrêté\n")


if __name__ == "__main__":
    main()
