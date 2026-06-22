import React, { useState, useEffect } from 'react'
import { X, ChevronLeft, ChevronRight } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'

const BACKEND_URL = 'http://localhost:8000'

const FALLBACK_IMAGES = [
  { id: 1, title: 'Grand Lobby Entrance', category: 'Exterior', image_url: 'https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=800&q=80' },
  { id: 2, title: 'Velora Spa & Wellness', category: 'Wellness', image_url: 'https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=800&q=80' },
  { id: 3, title: 'Infinity Rooftop Pool', category: 'Pool', image_url: 'https://images.unsplash.com/photo-1576013551627-0cc20b96c2a7?auto=format&fit=crop&w=800&q=80' },
  { id: 4, title: 'Golden Leaf Restaurant', category: 'Dining', image_url: 'https://images.unsplash.com/photo-1514933651103-005eec06c04b?auto=format&fit=crop&w=800&q=80' },
  { id: 5, title: 'Deluxe Balcony Suite', category: 'Rooms', image_url: 'https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&q=80' },
  { id: 6, title: 'Presidential Living Area', category: 'Rooms', image_url: 'https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80' }
]

export default function Gallery({ lang, theme, t }) {
  const [images, setImages] = useState(FALLBACK_IMAGES)
  const [activeFilter, setActiveFilter] = useState('All')
  const [lightboxIndex, setLightboxIndex] = useState(null)

  useEffect(() => {
    fetch(`${BACKEND_URL}/api/gallery`)
      .then((res) => {
        if (!res.ok) throw new Error('API down')
        return res.json()
      })
      .then((data) => {
        if (data && data.length > 0) setImages(data)
      })
      .catch(() => {
        // use fallback
        setImages(FALLBACK_IMAGES)
      })
  }, [])

  const categories = ['All', ...new Set(images.map((img) => img.category))]

  const filteredImages = images.filter((img) => {
    if (activeFilter === 'All') return true
    return img.category === activeFilter
  })

  const openLightbox = (index) => {
    setLightboxIndex(index)
  }

  const closeLightbox = () => {
    setLightboxIndex(null)
  }

  const navigateLightbox = (dir, e) => {
    e.stopPropagation()
    if (lightboxIndex === null) return
    let newIndex = lightboxIndex + dir
    if (newIndex < 0) newIndex = filteredImages.length - 1
    if (newIndex >= filteredImages.length) newIndex = 0
    setLightboxIndex(newIndex)
  }

  const bgClass = theme === 'dark' ? 'bg-[#0A0A0A] text-white border-b border-[#C8A96B]/15' : 'bg-[#FAF9F6] text-[#111111] border-b border-[#C8A96B]/25'
  const textMutedClass = theme === 'dark' ? 'text-white/50' : 'text-black/60'
  const filterBtnClass = theme === 'dark'
    ? 'border-white/5 text-white/50 hover:border-[#C8A96B]/30 hover:text-white'
    : 'border-black/5 text-black/60 hover:border-[#C8A96B]/40 hover:text-black'

  return (
    <section id="gallery" className={`py-28 px-6 transition-colors duration-500 ${bgClass}`}>
      <div className="max-w-7xl mx-auto">
        
        {/* Title */}
        <div className="text-center mb-16">
          <span className="text-xs uppercase tracking-[0.4em] text-[#C8A96B] font-bold mb-4 block">
            {t.gallery_sub}
          </span>
          <h2 className="text-3xl md:text-5xl font-serif tracking-wide mb-6">
            {t.gallery_title}
          </h2>
          <p className={`max-w-xl mx-auto font-light text-sm md:text-base ${textMutedClass}`}>
            {t.gallery_desc}
          </p>
        </div>

        {/* Filters */}
        <div className="flex justify-center space-x-4 mb-12 flex-wrap gap-y-3">
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => setActiveFilter(cat)}
              className={`px-5 py-1.5 text-[10px] uppercase tracking-widest transition-all duration-300 font-semibold border ${
                activeFilter === cat
                  ? 'border-[#C8A96B] bg-[#C8A96B] text-black'
                  : `${filterBtnClass}`
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        {/* Masonry Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredImages.map((img, index) => (
            <div
              key={img.id}
              onClick={() => openLightbox(index)}
              className="relative overflow-hidden cursor-pointer group h-72 border border-white/5"
            >
              <img
                src={img.image_url}
                alt={img.title}
                className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700 ease-in-out filter brightness-90 hover:brightness-100"
              />
              {/* Overlay on hover */}
              <div className="absolute inset-0 bg-[#0A0A0A]/70 opacity-0 group-hover:opacity-100 transition-opacity duration-500 flex flex-col justify-end p-6 z-10">
                <span className="text-[10px] text-[#C8A96B] uppercase tracking-widest mb-1 font-semibold">
                  {img.category}
                </span>
                <h4 className="text-lg font-serif text-white tracking-wide">
                  {img.title}
                </h4>
              </div>
            </div>
          ))}
        </div>

        {/* Lightbox Pop-up */}
        <AnimatePresence>
          {lightboxIndex !== null && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={closeLightbox}
              className="fixed inset-0 bg-black/95 z-50 flex items-center justify-center p-4 cursor-zoom-out"
            >
              <button
                onClick={closeLightbox}
                className="absolute top-6 right-6 text-white/70 hover:text-white focus:outline-none z-50 p-2"
              >
                <X size={28} />
              </button>

              <button
                onClick={(e) => navigateLightbox(-1, e)}
                className="absolute left-6 text-white/70 hover:text-white focus:outline-none z-50 p-3 bg-white/5 border border-white/10"
              >
                <ChevronLeft size={24} />
              </button>

              <button
                onClick={(e) => navigateLightbox(1, e)}
                className="absolute right-6 text-white/70 hover:text-white focus:outline-none z-50 p-3 bg-white/5 border border-white/10"
              >
                <ChevronRight size={24} />
              </button>

              {/* Lightbox Image Container */}
              <motion.div
                initial={{ scale: 0.95 }}
                animate={{ scale: 1 }}
                exit={{ scale: 0.95 }}
                onClick={(e) => e.stopPropagation()}
                className="max-w-4xl max-h-[80vh] flex flex-col items-center select-none"
              >
                <img
                  src={filteredImages[lightboxIndex].image_url}
                  alt={filteredImages[lightboxIndex].title}
                  className="max-w-full max-h-[70vh] object-contain border border-white/10 shadow-2xl"
                />
                <div className="text-center mt-6">
                  <span className="text-[10px] text-[#C8A96B] uppercase tracking-widest font-mono">
                    {filteredImages[lightboxIndex].category}
                  </span>
                  <h3 className="text-xl font-serif text-white tracking-wide mt-1">
                    {filteredImages[lightboxIndex].title}
                  </h3>
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>

      </div>
    </section>
  )
}
