import React from 'react'
import { motion } from 'framer-motion'

export default function Hero({ lang, t }) {
  return (
    <section
      id="home"
      className="relative h-screen w-full flex items-center justify-center overflow-hidden bg-black"
    >
      {/* Background Image with Ken Burns Zoom effect */}
      <div className="absolute inset-0 z-0">
        <motion.div
          initial={{ scale: 1.15, opacity: 0 }}
          animate={{ scale: 1.0, opacity: 0.6 }}
          transition={{ duration: 3.5, ease: 'easeOut' }}
          className="w-full h-full bg-cover bg-center"
          style={{
            backgroundImage: `url('https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=1920&q=80')`
          }}
        />
        {/* Dark Luxury Gradient Overlay */}
        <div className="absolute inset-0 bg-gradient-to-t from-[#0A0A0A] via-[#0A0A0A]/40 to-transparent" />
        <div className="absolute inset-0 bg-black/45" />
      </div>

      {/* Hero Content */}
      <div className="relative z-10 text-center px-6 max-w-5xl">
        <motion.span
          key={`sub-${lang}`}
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1.2, delay: 0.2 }}
          className="text-xs md:text-sm uppercase tracking-[0.6em] text-[#C8A96B] font-semibold mb-6 block"
        >
          {t.hero_sub}
        </motion.span>

        <motion.h1
          key={`title-${lang}`}
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1.5, delay: 0.4 }}
          className="text-4xl sm:text-6xl md:text-8xl font-serif text-white tracking-wide leading-tight mb-8"
        >
          {t.hero_title}
        </motion.h1>

        <motion.p
          key={`desc-${lang}`}
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 1.8, delay: 0.8 }}
          className="text-white/80 max-w-xl mx-auto text-base sm:text-lg md:text-xl font-light tracking-wide leading-relaxed mb-12"
        >
          {t.hero_desc}
        </motion.p>

        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1.2, delay: 1.1 }}
          className="flex flex-col sm:flex-row gap-6 justify-center items-center"
        >
          <a
            href="https://t.me/velorahotel_bot"
            target="_blank"
            rel="noopener noreferrer"
            className="w-full sm:w-auto px-8 py-4 bg-[#C8A96B] text-[#0A0A0A] uppercase tracking-widest text-xs font-bold hover:bg-white hover:text-black transition-all duration-500 rounded-none text-center shadow-lg"
          >
            {t.book_now}
          </a>
          <a
            href="#rooms"
            className="w-full sm:w-auto px-8 py-4 border border-white/30 text-white uppercase tracking-widest text-xs font-bold hover:border-[#C8A96B] hover:text-[#C8A96B] transition-all duration-500 rounded-none text-center"
          >
            {t.explore_rooms}
          </a>
        </motion.div>
      </div>

      {/* Decorative luxury scrolls */}
      <div className="absolute bottom-10 left-1/2 -translate-x-1/2 flex flex-col items-center z-10">
        <span className="text-[10px] uppercase tracking-[0.3em] text-white/40 mb-2">{t.scroll_explore}</span>
        <motion.div
          animate={{ y: [0, 8, 0] }}
          transition={{ repeat: Infinity, duration: 1.8, ease: 'easeInOut' }}
          className="w-[1px] h-10 bg-gradient-to-b from-[#C8A96B] to-transparent"
        />
      </div>
    </section>
  )
}
