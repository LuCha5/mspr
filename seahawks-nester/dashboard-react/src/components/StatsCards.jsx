import { useState, useEffect } from 'react'
import { Server, Activity, Wifi, Clock, TrendingUp, AlertTriangle, CheckCircle, XCircle } from 'lucide-react'

function AnimatedCounter({ target, duration = 1000 }) {
  const [count, setCount] = useState(0)

  useEffect(() => {
    let startTime
    let animationFrame

    const animate = (currentTime) => {
      if (!startTime) startTime = currentTime
      const progress = Math.min((currentTime - startTime) / duration, 1)
      
      setCount(Math.floor(progress * target))
      
      if (progress < 1) {
        animationFrame = requestAnimationFrame(animate)
      }
    }

    animationFrame = requestAnimationFrame(animate)
    return () => cancelAnimationFrame(animationFrame)
  }, [target, duration])

  return count
}

function StatsCards({ stats, probes }) {
  const connectedCount = probes.filter(p => p.status === 'connected').length
  const disconnectedCount = probes.length - connectedCount
  
  const cards = [
    {
      icon: Server,
      label: 'Sondes totales',
      value: probes.length,
      subtitle: 'Franchises NFL',
      color: 'text-blue-600',
      bgColor: 'bg-blue-50',
      borderColor: 'border-blue-200',
      trend: '32 franchises'
    },
    {
      icon: CheckCircle,
      label: 'Connectées',
      value: connectedCount,
      subtitle: `${probes.length > 0 ? Math.round((connectedCount / probes.length) * 100) : 0}% actives`,
      color: 'text-green-600',
      bgColor: 'bg-green-50',
      borderColor: 'border-green-200',
      trend: 'En ligne',
      pulse: connectedCount > 0
    },
    {
      icon: XCircle,
      label: 'Déconnectées',
      value: disconnectedCount,
      subtitle: 'Nécessitent attention',
      color: 'text-red-600',
      bgColor: 'bg-red-50',
      borderColor: 'border-red-200',
      trend: disconnectedCount > 0 ? 'Action requise' : 'Tout va bien',
      alert: disconnectedCount > 0
    },
    {
      icon: Activity,
      label: 'Équipements',
      value: stats?.total_hosts || 0,
      subtitle: 'Total détectés',
      color: 'text-purple-600',
      bgColor: 'bg-purple-50',
      borderColor: 'border-purple-200',
      trend: `${stats?.total_ports_open || 0} ports ouverts`
    }
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      {cards.map((card, index) => {
        const Icon = card.icon
        return (
          <div 
            key={index} 
            className={`stat-card relative overflow-hidden border-2 ${card.borderColor}`}
            style={{ animationDelay: `${index * 0.1}s` }}
          >
            {/* Decorative gradient blob */}
            <div className={`absolute -top-10 -right-10 w-32 h-32 ${card.bgColor} rounded-full opacity-50 blur-2xl`} />
            
            <div className="relative">
              <div className="flex items-center justify-between mb-4">
                <div className={`${card.bgColor} p-3 rounded-lg shadow-sm relative group`}>
                  <Icon className={`w-6 h-6 ${card.color} transition-transform duration-300 group-hover:scale-110`} />
                  {card.pulse && (
                    <div className="absolute inset-0 rounded-lg bg-green-500 opacity-20 animate-ping" />
                  )}
                  {card.alert && (
                    <div className="absolute inset-0 rounded-lg bg-red-500 opacity-20 animate-pulse" />
                  )}
                </div>
                {card.subtitle && (
                  <div className="text-right">
                    <span className="text-xs text-gray-500 font-medium">{card.subtitle}</span>
                  </div>
                )}
              </div>
              
              <div>
                <p className="text-sm text-gray-600 mb-1 font-medium">{card.label}</p>
                <p className="text-4xl font-bold text-gray-900 mb-2 transition-all duration-300 hover:scale-105">
                  <AnimatedCounter target={card.value} duration={1500} />
                </p>
                <div className="flex items-center text-xs text-gray-500">
                  <TrendingUp className="w-3 h-3 mr-1" />
                  {card.trend}
                </div>
              </div>
            </div>
          </div>
        )
      })}
    </div>
  )
}

export default StatsCards
