import React from 'react'
import { Compass, Coffee, Waves, Dumbbell, ShieldCheck, Car } from 'lucide-react'

export default function Services({ lang, theme, t }) {
  const services = [
    {
      id: 1,
      icon: <Compass className="w-10 h-10 text-[#C8A96B] stroke-[1.25]" />,
      title: t.svc_spa_title,
      desc: t.svc_spa_desc
    },
    {
      id: 2,
      icon: <Coffee className="w-10 h-10 text-[#C8A96B] stroke-[1.25]" />,
      title: t.svc_dining_title,
      desc: t.svc_dining_desc
    },
    {
      id: 3,
      icon: <Waves className="w-10 h-10 text-[#C8A96B] stroke-[1.25]" />,
      title: t.svc_pool_title,
      desc: t.svc_pool_desc
    },
    {
      id: 4,
      icon: <Dumbbell className="w-10 h-10 text-[#C8A96B] stroke-[1.25]" />,
      title: t.svc_gym_title,
      desc: t.svc_gym_desc
    },
    {
      id: 5,
      icon: <Car className="w-10 h-10 text-[#C8A96B] stroke-[1.25]" />,
      title: t.svc_car_title,
      desc: t.svc_car_desc
    },
    {
      id: 6,
      icon: <ShieldCheck className="w-10 h-10 text-[#C8A96B] stroke-[1.25]" />,
      title: t.svc_valet_title,
      desc: t.svc_valet_desc
    }
  ]

  const bgClass = theme === 'dark' ? 'bg-[#0A0A0A] text-white border-b border-[#C8A96B]/15' : 'bg-[#FAF9F6] text-[#111111] border-b border-[#C8A96B]/25'
  const textMutedClass = theme === 'dark' ? 'text-white/50' : 'text-black/60'
  const descMutedClass = theme === 'dark' ? 'text-white/60' : 'text-black/70'
  
  const cardClass = theme === 'dark'
    ? 'bg-[#111111]/40 border-white/5 hover:border-[#C8A96B]/30 hover:bg-[#111111]'
    : 'bg-white border-[#C8A96B]/15 hover:border-[#C8A96B]/40 hover:shadow-sm'

  const iconWrapperClass = theme === 'dark'
    ? 'bg-white/5 border-[#C8A96B]/10 group-hover:border-[#C8A96B]/30'
    : 'bg-black/5 border-[#C8A96B]/20 group-hover:border-[#C8A96B]/40'

  return (
    <section id="services" className={`py-28 px-6 transition-colors duration-500 ${bgClass}`}>
      <div className="max-w-7xl mx-auto">
        
        {/* Title */}
        <div className="text-center mb-20">
          <span className="text-xs uppercase tracking-[0.4em] text-[#C8A96B] font-bold mb-4 block">
            {t.services_sub}
          </span>
          <h2 className="text-3xl md:text-5xl font-serif tracking-wide mb-6">
            {t.services_title}
          </h2>
          <p className={`max-w-xl mx-auto font-light text-sm md:text-base ${textMutedClass}`}>
            {t.services_desc}
          </p>
        </div>

        {/* Services Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {services.map((svc) => (
            <div
              key={svc.id}
              className={`p-10 border transition-all duration-500 flex flex-col group ${cardClass}`}
            >
              <div className={`mb-6 p-3 w-fit border transition-colors duration-500 ${iconWrapperClass}`}>
                {svc.icon}
              </div>
              <h3 className="text-xl font-serif tracking-wide mb-4 group-hover:text-[#C8A96B] transition-colors duration-500">
                {svc.title}
              </h3>
              <p className={`font-light text-sm leading-relaxed ${descMutedClass}`}>
                {svc.desc}
              </p>
            </div>
          ))}
        </div>

      </div>
    </section>
  )
}
