import React from 'react'
import { Award, ShieldCheck, HeartHandshake, Compass } from 'lucide-react'

export default function About({ stats, lang, theme, t }) {
  const displayStats = [
    {
      id: 1,
      icon: <Award className="w-8 h-8 text-[#C8A96B]" />,
      value: stats?.total_rooms || 50,
      suffix: '+',
      title: t.stat_rooms
    },
    {
      id: 2,
      icon: <Compass className="w-8 h-8 text-[#C8A96B]" />,
      value: stats?.guests_count || 1000,
      suffix: '+',
      title: t.stat_guests
    },
    {
      id: 3,
      icon: <HeartHandshake className="w-8 h-8 text-[#C8A96B]" />,
      value: 100,
      suffix: '%',
      title: t.stat_service
    },
    {
      id: 4,
      icon: <ShieldCheck className="w-8 h-8 text-[#C8A96B]" />,
      value: 24,
      suffix: '/7',
      title: t.stat_security
    }
  ]

  const bgClass = theme === 'dark' ? 'bg-[#0A0A0A] text-white' : 'bg-[#FAF9F6] text-[#111111]'
  const borderClass = theme === 'dark' ? 'border-[#C8A96B]/15' : 'border-[#C8A96B]/25'
  const textMutedClass = theme === 'dark' ? 'text-white/70' : 'text-black/70'
  const subTextMutedClass = theme === 'dark' ? 'text-white/60' : 'text-black/60'
  const statBoxClass = theme === 'dark' 
    ? 'bg-[#111111]/30 border-[#C8A96B]/10' 
    : 'bg-white border-[#C8A96B]/20 shadow-sm'
  const labelMutedClass = theme === 'dark' ? 'text-white/40' : 'text-black/50'

  return (
    <section id="about" className={`py-28 px-6 border-b transition-colors duration-500 ${bgClass} ${borderClass}`}>
      <div className="max-w-7xl mx-auto">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-16 items-center">
          
          {/* Left Column: Image with floating borders */}
          <div className="lg:col-span-5 relative">
            <div className="absolute inset-0 border border-[#C8A96B] translate-x-4 translate-y-4 z-0" />
            <img
              src="https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80"
              alt="Velora Hotel Exterior"
              className="relative z-10 w-full h-[450px] object-cover grayscale hover:grayscale-0 transition-all duration-700 ease-in-out"
            />
          </div>

          {/* Right Column: Narrative */}
          <div className="lg:col-span-7 flex flex-col justify-center">
            <span className="text-xs uppercase tracking-[0.4em] text-[#C8A96B] font-bold mb-4">
              {t.since}
            </span>
            <h2 className="text-3xl md:text-5xl font-serif tracking-wide leading-tight mb-8">
              {t.about_title}
            </h2>
            <p className={`font-light leading-relaxed mb-6 text-base md:text-lg ${textMutedClass}`}>
              {t.about_desc1}
            </p>
            <p className={`font-light leading-relaxed mb-12 text-sm md:text-base ${subTextMutedClass}`}>
              {t.about_desc2}
            </p>

            {/* Counters Section */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
              {displayStats.map((item) => (
                <div key={item.id} className={`flex flex-col items-center text-center p-4 border transition-all duration-500 ${statBoxClass}`}>
                  <div className="mb-3">{item.icon}</div>
                  <span className="text-3xl md:text-4xl font-serif text-[#C8A96B] font-bold">
                    {item.value}
                    {item.suffix}
                  </span>
                  <span className={`text-[10px] md:text-xs uppercase tracking-widest mt-1 font-semibold ${labelMutedClass}`}>
                    {item.title}
                  </span>
                </div>
              ))}
            </div>

          </div>
        </div>
      </div>
    </section>
  )
}
