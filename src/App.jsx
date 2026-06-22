import React, { useState } from 'react'
import Header from './components/Header'
import Hero from './components/Hero'
import Hotel3DShowcase from './components/Hotel3DShowcase'
import About from './components/About'
import Rooms from './components/Rooms'
import Services from './components/Services'
import Gallery from './components/Gallery'
import Testimonials from './components/Testimonials'
import ContactSection from './components/ContactSection'
import Footer from './components/Footer'
import GeminiChatWidget from './components/GeminiChatWidget'
import { useHotelData } from './hooks/useHotelData'
import { WEB_TRANSLATIONS } from './utils/translations'

function App() {
  const { rooms, stats, loading } = useHotelData()
  const [lang, setLang] = useState('uz')
  const [theme, setTheme] = useState('dark')

  const t = WEB_TRANSLATIONS[lang]

  return (
    <div className={`transition-colors duration-500 min-h-screen selection:bg-[#C8A96B] selection:text-[#0A0A0A] overflow-x-hidden ${
      theme === 'dark' ? 'bg-[#0A0A0A] text-white' : 'bg-[#FAF9F6] text-[#111111]'
    }`}>
      {/* Sticky Navigation bar */}
      <Header lang={lang} setLang={setLang} theme={theme} setTheme={setTheme} t={t} />

      {/* Hero section */}
      <Hero lang={lang} t={t} />

      {/* About Section */}
      <About stats={stats} lang={lang} theme={theme} t={t} />

      {/* 3D Model interactive area */}
      <Hotel3DShowcase lang={lang} theme={theme} t={t} />

      {/* Rooms section (FastAPI sync) */}
      <Rooms rooms={rooms} loading={loading} lang={lang} theme={theme} t={t} />

      {/* Premium services section */}
      <Services lang={lang} theme={theme} t={t} />

      {/* Masonry image gallery */}
      <Gallery lang={lang} theme={theme} t={t} />

      {/* Client reviews slider */}
      <Testimonials lang={lang} theme={theme} t={t} />

      {/* Embedded Location and address maps */}
      <ContactSection lang={lang} theme={theme} t={t} />

      {/* Luxury Footer details */}
      <Footer lang={lang} theme={theme} t={t} />

      {/* Floating Gemini AI Concierge Widget */}
      <GeminiChatWidget lang={lang} />
    </div>
  )
}


export default App