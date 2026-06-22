import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronRight } from 'lucide-react'

export default function Rooms({ rooms, loading, lang, theme, t }) {
  const [selectedFilter, setSelectedFilter] = useState('All')

  // Deriving filter categories
  const filters = ['All', 'Standard', 'Deluxe', 'Presidential']

  const filteredRooms = rooms.filter((room) => {
    if (selectedFilter === 'All') return true
    return room['Room Type'].toLowerCase().includes(selectedFilter.toLowerCase())
  })

  const bgClass = theme === 'dark' ? 'bg-[#0A0A0A] text-white border-b border-[#C8A96B]/15' : 'bg-[#FAF9F6] text-[#111111] border-b border-[#C8A96B]/25'
  const textMutedClass = theme === 'dark' ? 'text-white/50' : 'text-black/60'
  const descMutedClass = theme === 'dark' ? 'text-white/60' : 'text-black/70'
  
  const cardClass = theme === 'dark'
    ? 'bg-[#111111] border-white/5 hover:border-[#C8A96B]/40'
    : 'bg-white border-[#C8A96B]/15 hover:border-[#C8A96B]/50 hover:shadow-md'
    
  const buttonClass = theme === 'dark'
    ? 'bg-[#111111] text-white hover:bg-[#C8A96B] hover:text-black border-[#C8A96B]/30 hover:border-[#C8A96B]'
    : 'bg-white text-black hover:bg-[#C8A96B] hover:text-black border-[#C8A96B]/45 hover:border-[#C8A96B]'

  const badgeClass = theme === 'dark' ? 'text-white/40' : 'text-black/50'

  return (
    <section id="rooms" className={`py-28 px-6 transition-colors duration-500 ${bgClass}`}>
      <div className="max-w-7xl mx-auto">
        
        {/* Title */}
        <div className="text-center mb-16">
          <span className="text-xs uppercase tracking-[0.4em] text-[#C8A96B] font-bold mb-4 block">
            {t.rooms_sub}
          </span>
          <h2 className="text-3xl md:text-5xl font-serif tracking-wide mb-6">
            {t.rooms_title}
          </h2>
          <p className={`max-w-xl mx-auto font-light text-sm md:text-base ${textMutedClass}`}>
            {t.rooms_desc}
          </p>
        </div>

        {/* Filters */}
        <div className="flex justify-center space-x-6 mb-16 flex-wrap gap-y-4">
          {filters.map((filter) => (
            <button
              key={filter}
              onClick={() => setSelectedFilter(filter)}
              className={`px-6 py-2 text-xs uppercase tracking-widest transition-all duration-300 font-semibold rounded-none border ${
                selectedFilter === filter
                  ? 'border-[#C8A96B] bg-[#C8A96B] text-black'
                  : 'border-white/10 hover:border-[#C8A96B]/50 text-inherit'
              }`}
            >
              {filter}
            </button>
          ))}
        </div>

        {/* Loading Spinner */}
        {loading ? (
          <div className="flex flex-col items-center justify-center py-20">
            <div className="w-10 h-10 border-2 border-[#C8A96B] border-t-transparent rounded-full animate-spin mb-4" />
            <span className="text-xs tracking-widest uppercase opacity-60">{t.rooms_loading}</span>
          </div>
        ) : (
          /* Rooms Grid */
          <motion.div
            layout
            className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-10"
          >
            <AnimatePresence mode="popLayout">
              {filteredRooms.map((room) => (
                <motion.div
                  layout
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  transition={{ duration: 0.4 }}
                  key={room['Room Number']}
                  className={`group flex flex-col h-full transition-all duration-500 overflow-hidden relative border ${cardClass}`}
                >
                  {/* Status Badge */}
                  <div className="absolute top-4 right-4 z-20 bg-[#C8A96B] text-[#0A0A0A] font-bold text-[9px] uppercase tracking-widest px-3 py-1 font-mono">
                    {room['Status'] === 'Available' ? (lang === 'uz' ? 'Bo\'sh' : lang === 'ru' ? 'Свободен' : 'Available') : room['Status']}
                  </div>

                  {/* Room Image with Zoom effect */}
                  <div className="h-64 overflow-hidden relative">
                    <img
                      src={room['Image URL'] || 'https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&q=80'}
                      alt={room['Room Type']}
                      className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-700 ease-in-out"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-black via-transparent to-transparent opacity-60 z-10" />
                  </div>

                  {/* Card Body */}
                  <div className="p-8 flex flex-col flex-grow">
                    <div className="flex justify-between items-start mb-4">
                      <div>
                        <span className="text-[10px] text-[#C8A96B] uppercase tracking-widest font-semibold">
                          {lang === 'uz' ? 'Xona' : lang === 'ru' ? 'Номер' : 'Room'} {room['Room Number']}
                        </span>
                        <h3 className="text-xl font-serif tracking-wide mt-1">
                          {room['Room Type']}
                        </h3>
                      </div>
                      <div className="text-right">
                        <span className="text-2xl font-serif text-[#C8A96B] font-bold">${room['Price']}</span>
                        <span className={`text-[10px] block uppercase tracking-widest ${badgeClass}`}>/ {t.rooms_night}</span>
                      </div>
                    </div>

                    <p className={`font-light text-sm line-clamp-3 mb-8 flex-grow leading-relaxed ${descMutedClass}`}>
                      {room['Description']}
                    </p>

                    {/* Telegram Direct Booking deep link pointing to the user's bot handle */}
                    <a
                      href={`https://t.me/velorahotel_bot?start=book_${room['Room Number']}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className={`w-full py-3 border text-xs uppercase tracking-widest font-bold transition-all duration-500 flex items-center justify-center gap-2 group-hover:bg-[#C8A96B] group-hover:text-black ${buttonClass}`}
                    >
                      {t.book_now} <ChevronRight size={14} />
                    </a>
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>
          </motion.div>
        )}

        {/* Fallback if no filtered rooms */}
        {!loading && filteredRooms.length === 0 && (
          <div className="text-center py-20 border border-white/5 bg-[#111111]/30">
            <span className="uppercase tracking-widest text-xs opacity-60">{t.rooms_no_avail}</span>
          </div>
        )}

      </div>
    </section>
  )
}
