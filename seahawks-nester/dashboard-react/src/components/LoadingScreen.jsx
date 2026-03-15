import { useEffect, useState } from 'react'
import { Globe, Activity, Shield, Network } from 'lucide-react'

function LoadingScreen() {
  const [progress, setProgress] = useState(0)
  const [loadingText, setLoadingText] = useState('Initialisation du système...')

  useEffect(() => {
    // Simuler le chargement avec progression
    const steps = [
      { progress: 20, text: 'Connexion au serveur...' },
      { progress: 40, text: 'Chargement des sondes...' },
      { progress: 60, text: 'Récupération des statistiques...' },
      { progress: 80, text: 'Initialisation de l\'interface...' },
      { progress: 100, text: 'Presque prêt...' }
    ]

    let currentStep = 0
    const interval = setInterval(() => {
      if (currentStep < steps.length) {
        setProgress(steps[currentStep].progress)
        setLoadingText(steps[currentStep].text)
        currentStep++
      } else {
        clearInterval(interval)
      }
    }, 300)

    return () => clearInterval(interval)
  }, [])

  return (
    <div className="fixed inset-0 bg-gradient-to-br from-seahawks-navy via-seahawks-blue to-seahawks-navy flex items-center justify-center overflow-hidden">
      {/* Animated background particles */}
      <div className="absolute inset-0 overflow-hidden">
        {[...Array(20)].map((_, i) => (
          <div
            key={i}
            className="absolute bg-seahawks-green opacity-10 rounded-full animate-float"
            style={{
              width: `${Math.random() * 100 + 50}px`,
              height: `${Math.random() * 100 + 50}px`,
              left: `${Math.random() * 100}%`,
              top: `${Math.random() * 100}%`,
              animationDelay: `${Math.random() * 5}s`,
              animationDuration: `${Math.random() * 10 + 10}s`
            }}
          />
        ))}
      </div>

      {/* Main loading content */}
      <div className="relative z-10 text-center">
        {/* Logo animation */}
        <div className="mb-8 relative">
          <div className="relative inline-block">
            {/* Pulsing circles */}
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="w-32 h-32 bg-seahawks-green opacity-20 rounded-full animate-ping" />
            </div>
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="w-24 h-24 bg-seahawks-green opacity-30 rounded-full animate-pulse" />
            </div>
            
            {/* Main logo container */}
            <div className="relative bg-white/10 backdrop-blur-lg p-8 rounded-2xl shadow-2xl border border-white/20 animate-fadeInScale">
              <Globe className="w-16 h-16 text-seahawks-green animate-spin-slow" />
            </div>
          </div>
        </div>

        {/* Title */}
        <h1 className="text-5xl font-bold text-white mb-4 animate-fadeInUp">
          Seahawks Nester
        </h1>
        <p className="text-xl text-seahawks-green mb-12 animate-fadeInUp" style={{ animationDelay: '0.2s' }}>
          Supervision Centralisée NFL
        </p>

        {/* Progress bar */}
        <div className="w-96 mx-auto mb-6 animate-fadeInUp" style={{ animationDelay: '0.4s' }}>
          <div className="bg-white/10 backdrop-blur-sm rounded-full h-3 overflow-hidden border border-white/20">
            <div 
              className="h-full bg-gradient-to-r from-seahawks-green to-emerald-400 rounded-full transition-all duration-500 ease-out relative overflow-hidden"
              style={{ width: `${progress}%` }}
            >
              <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/30 to-transparent animate-shimmer" />
            </div>
          </div>
          <div className="flex justify-between items-center mt-3 text-sm">
            <span className="text-white/80">{loadingText}</span>
            <span className="text-seahawks-green font-bold">{progress}%</span>
          </div>
        </div>

        {/* Status indicators */}
        <div className="flex justify-center space-x-8 mt-12 animate-fadeInUp" style={{ animationDelay: '0.6s' }}>
          <div className="flex flex-col items-center">
            <div className={`p-3 rounded-full mb-2 ${progress >= 20 ? 'bg-seahawks-green' : 'bg-white/10'} transition-all duration-500`}>
              <Activity className={`w-5 h-5 ${progress >= 20 ? 'text-white' : 'text-white/30'}`} />
            </div>
            <span className="text-xs text-white/60">Serveur</span>
          </div>
          <div className="flex flex-col items-center">
            <div className={`p-3 rounded-full mb-2 ${progress >= 40 ? 'bg-seahawks-green' : 'bg-white/10'} transition-all duration-500`}>
              <Shield className={`w-5 h-5 ${progress >= 40 ? 'text-white' : 'text-white/30'}`} />
            </div>
            <span className="text-xs text-white/60">Sondes</span>
          </div>
          <div className="flex flex-col items-center">
            <div className={`p-3 rounded-full mb-2 ${progress >= 60 ? 'bg-seahawks-green' : 'bg-white/10'} transition-all duration-500`}>
              <Network className={`w-5 h-5 ${progress >= 60 ? 'text-white' : 'text-white/30'}`} />
            </div>
            <span className="text-xs text-white/60">Données</span>
          </div>
        </div>

        {/* Powered by */}
        <div className="mt-16 text-white/40 text-sm animate-fadeInUp" style={{ animationDelay: '0.8s' }}>
          <p>Powered by Seahawks Monitoring System v1.0.0</p>
        </div>
      </div>
    </div>
  )
}

export default LoadingScreen
