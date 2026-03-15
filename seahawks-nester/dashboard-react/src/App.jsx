import { useState, useEffect } from 'react'
import axios from 'axios'
import { 
  Activity, 
  Server, 
  Wifi, 
  Clock, 
  AlertCircle, 
  CheckCircle,
  RefreshCw,
  Network,
  Shield,
  Globe,
  Search,
  Filter,
  Zap
} from 'lucide-react'
import LoadingScreen from './components/LoadingScreen'
import ProbesList from './components/ProbesList'
import StatsCards from './components/StatsCards'
import GlobalChart from './components/GlobalChart'

function App() {
  const [probes, setProbes] = useState([])
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [initialLoad, setInitialLoad] = useState(true)
  const [lastUpdate, setLastUpdate] = useState(null)
  const [autoRefresh, setAutoRefresh] = useState(true)
  const [filter, setFilter] = useState('all')
  const [searchTerm, setSearchTerm] = useState('')

  const fetchData = async () => {
    try {
      if (!initialLoad) setLoading(true)
      
      const [probesRes, statsRes] = await Promise.all([
        axios.get('/api/probes'),
        axios.get('/api/statistics')
      ])
      
      setProbes(probesRes.data)
      setStats(statsRes.data)
      setLastUpdate(new Date())
    } catch (error) {
      console.error('Erreur lors du chargement des données:', error)
    } finally {
      setLoading(false)
      if (initialLoad) {
        setTimeout(() => setInitialLoad(false), 1500)
      }
    }
  }

  useEffect(() => {
    fetchData()
    
    if (autoRefresh) {
      const interval = setInterval(fetchData, 30000)
      return () => clearInterval(interval)
    }
  }, [autoRefresh])

  const filteredProbes = probes.filter(probe => {
    if (filter === 'connected' && probe.status !== 'connected') return false
    if (filter === 'disconnected' && probe.status === 'connected') return false
    
    if (searchTerm) {
      const search = searchTerm.toLowerCase()
      return (
        probe.franchise_name?.toLowerCase().includes(search) ||
        probe.franchise_id?.toLowerCase().includes(search)
      )
    }
    
    return true
  })

  if (initialLoad) {
    return <LoadingScreen />
  }

  return (
    <div className="min-h-screen py-8 px-4 sm:px-6 lg:px-8 animate-fadeIn">
      <div className="max-w-7xl mx-auto">
        <header className="mb-8 animate-fadeInDown">
          <div className="bg-white rounded-2xl shadow-2xl p-6 relative overflow-hidden">
            <div className="absolute top-0 right-0 w-64 h-64 bg-gradient-to-br from-seahawks-green/10 to-transparent rounded-full -mr-32 -mt-32" />
            
            <div className="relative flex items-center justify-between flex-wrap gap-4">
              <div className="flex items-center space-x-4">
                <div className="bg-gradient-to-br from-seahawks-blue to-seahawks-navy p-3 rounded-xl shadow-lg relative group">
                  <Globe className="w-8 h-8 text-seahawks-green transition-transform duration-300 group-hover:rotate-12" />
                  <div className="absolute inset-0 bg-seahawks-green/20 rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                </div>
                <div>
                  <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-2">
                    Seahawks Nester
                    <Zap className="w-6 h-6 text-seahawks-green animate-pulse" />
                  </h1>
                  <p className="text-gray-600 mt-1">
                    Supervision Centralisée - 32 Franchises NFL
                  </p>
                </div>
              </div>
              
              <div className="flex items-center space-x-4">
                <button
                  onClick={() => setAutoRefresh(!autoRefresh)}
                  className={`px-4 py-2 rounded-lg font-medium transition-all duration-300 btn-animated ${
                    autoRefresh 
                      ? 'bg-seahawks-green text-white shadow-lg hover:shadow-xl' 
                      : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                  }`}
                >
                  <span className="flex items-center gap-2">
                    <Activity className="w-4 h-4" />
                    Auto-refresh {autoRefresh ? 'ON' : 'OFF'}
                  </span>
                </button>
                
                <button
                  onClick={fetchData}
                  disabled={loading}
                  className="bg-seahawks-blue text-white px-6 py-2 rounded-lg font-medium hover:bg-seahawks-navy transition-all duration-300 flex items-center space-x-2 shadow-lg hover:shadow-xl disabled:opacity-50 btn-animated"
                >
                  <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
                  <span>Actualiser</span>
                </button>
              </div>
            </div>
            
            {lastUpdate && (
              <div className="relative mt-4 flex items-center text-sm text-gray-600 animate-fadeInUp">
                <Clock className="w-4 h-4 mr-2 animate-pulse" />
                Dernière mise à jour : {lastUpdate.toLocaleTimeString('fr-FR')}
                {autoRefresh && (
                  <span className="ml-3 px-2 py-1 bg-green-100 text-green-700 rounded text-xs font-medium">
                    ● LIVE
                  </span>
                )}
              </div>
            )}
          </div>
        </header>

        {stats && (
          <div style={{ animationDelay: '0.1s' }}>
            <StatsCards stats={stats} probes={probes} />
          </div>
        )}

        {probes.length > 0 && (
          <div className="mb-8" style={{ animationDelay: '0.2s' }}>
            <GlobalChart probes={probes} stats={stats} />
          </div>
        )}

        <div className="card mb-8" style={{ animationDelay: '0.3s' }}>
          <div className="flex flex-wrap gap-4 items-center justify-between">
            <div className="flex items-center space-x-2 flex-wrap gap-2">
              <Filter className="w-5 h-5 text-gray-600" />
              <span className="text-gray-700 font-medium">Filtres:</span>
              <div className="flex space-x-2">
                <button
                  onClick={() => setFilter('all')}
                  className={`px-4 py-2 rounded-lg font-medium transition-all btn-animated ${
                    filter === 'all'
                      ? 'bg-seahawks-blue text-white shadow-md'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  Toutes ({probes.length})
                </button>
                <button
                  onClick={() => setFilter('connected')}
                  className={`px-4 py-2 rounded-lg font-medium transition-all btn-animated ${
                    filter === 'connected'
                      ? 'bg-seahawks-green text-white shadow-md'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  ✅ Connectées ({probes.filter(p => p.status === 'connected').length})
                </button>
                <button
                  onClick={() => setFilter('disconnected')}
                  className={`px-4 py-2 rounded-lg font-medium transition-all btn-animated ${
                    filter === 'disconnected'
                      ? 'bg-red-500 text-white shadow-md'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  ❌ Déconnectées ({probes.filter(p => p.status !== 'connected').length})
                </button>
              </div>
            </div>
            
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                placeholder="Rechercher une franchise..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-seahawks-green focus:border-transparent transition-all duration-300"
              />
              {searchTerm && (
                <button
                  onClick={() => setSearchTerm('')}
                  className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600 transition-colors"
                >
                  ✕
                </button>
              )}
            </div>
          </div>
        </div>

        {filteredProbes.length > 0 ? (
          <div className="card" style={{ animationDelay: '0.4s' }}>
            <div className="flex items-center space-x-3 mb-6">
              <Server className="w-6 h-6 text-seahawks-blue" />
              <h2 className="text-2xl font-bold text-gray-900">
                Franchises NFL
              </h2>
              <span className="badge badge-info">
                {filteredProbes.length} sonde{filteredProbes.length > 1 ? 's' : ''}
              </span>
            </div>
            <ProbesList probes={filteredProbes} />
          </div>
        ) : (
          <div className="card text-center py-12 animate-fadeInScale">
            <AlertCircle className="w-16 h-16 text-gray-400 mx-auto mb-4 animate-pulse" />
            <p className="text-gray-600 text-lg">Aucune franchise ne correspond aux critères</p>
            {searchTerm && (
              <button
                onClick={() => setSearchTerm('')}
                className="mt-4 px-4 py-2 bg-seahawks-blue text-white rounded-lg hover:bg-seahawks-navy transition-all duration-300 btn-animated"
              >
                Réinitialiser la recherche
              </button>
            )}
          </div>
        )}

        <footer className="mt-8 text-center text-white text-sm animate-fadeInUp" style={{ animationDelay: '0.5s' }}>
          <div className="glass rounded-lg p-4 hover:bg-white/20 transition-all duration-300">
            <p className="flex items-center justify-center space-x-2 flex-wrap gap-2">
              <Shield className="w-4 h-4" />
              <span>Seahawks Nester v1.0.0</span>
              <span className="mx-2">•</span>
              <Activity className="w-4 h-4 animate-pulse" />
              <span>Supervision temps réel 32 franchises</span>
              <span className="mx-2">•</span>
              <span>Datacenter Roubaix</span>
            </p>
          </div>
        </footer>
      </div>
    </div>
  )
}

export default App
