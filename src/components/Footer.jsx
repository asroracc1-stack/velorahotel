import React from 'react'
import { Instagram, Send, Globe, Award } from 'lucide-react'

export default function Footer({ lang, theme, t }) {
  const bgClass = theme === 'dark' ? 'bg-[#050505] text-white border-t border-[#C8A96B]/15' : 'bg-[#EAE8E2] text-[#111111] border-t border-[#C8A96B]/25'
  const descClass = theme === 'dark' ? 'text-white/50' : 'text-black/60'
  const linkListClass = theme === 'dark' ? 'text-white/60 hover:text-[#C8A96B]' : 'text-black/70 hover:text-[#C8A96B]'
  const copyrightWrapperClass = theme === 'dark' ? 'text-white/30 border-white/5' : 'text-black/40 border-black/10'

  return (
    <footer className={`py-16 px-6 transition-colors duration-500 ${bgClass}`}>
      <div className="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-12 mb-12">
        
        {/* Col 1: Brand */}
        <div className="flex flex-col space-y-4">
          <a href="#home" className="flex items-center">
            <img src="/logo.svg" alt="Velora Hotel Logo" className="h-14 w-14 object-contain" />
          </a>
          <p className={`text-xs font-light leading-relaxed max-w-xs ${descClass}`}>
            {t.foot_desc}
          </p>
        </div>

        {/* Col 2: Navigation Links */}
        <div>
          <h4 className="text-xs uppercase tracking-widest text-[#C8A96B] font-bold mb-4">{t.foot_quick}</h4>
          <ul className="space-y-2 text-xs font-light">
            <li><a href="#home" className={`transition-colors duration-300 ${linkListClass}`}>{t.home}</a></li>
            <li><a href="#about" className={`transition-colors duration-300 ${linkListClass}`}>{t.about}</a></li>
            <li><a href="#rooms" className={`transition-colors duration-300 ${linkListClass}`}>{t.rooms}</a></li>
            <li><a href="#services" className={`transition-colors duration-300 ${linkListClass}`}>{t.services}</a></li>
          </ul>
        </div>

        {/* Col 3: Legal & Care */}
        <div>
          <h4 className="text-xs uppercase tracking-widest text-[#C8A96B] font-bold mb-4">{t.foot_eco}</h4>
          <ul className="space-y-2 text-xs font-light">
            <li><a href="https://t.me/velorahotel_bot" target="_blank" rel="noreferrer" className={`transition-colors duration-300 ${linkListClass}`}>Telegram Booking Concierge (@velorahotel_bot)</a></li>
            <li><a href="http://localhost:8000/docs" target="_blank" rel="noreferrer" className={`transition-colors duration-300 ${linkListClass}`}>FastAPI API Docs</a></li>
            <li><a href="#" className={`transition-colors duration-300 ${linkListClass}`}>Privacy Policy</a></li>
            <li><a href="#" className={`transition-colors duration-300 ${linkListClass}`}>Terms & Conditions</a></li>
          </ul>
        </div>

        {/* Col 4: Contacts & Socials */}
        <div>
          <h4 className="text-xs uppercase tracking-widest text-[#C8A96B] font-bold mb-4">{t.foot_connect}</h4>
          <div className="flex space-x-4 mb-6">
            <a
              href="https://t.me/velorahotel_bot"
              target="_blank"
              rel="noopener noreferrer"
              className={`p-2 border transition-colors duration-300 ${theme === 'dark' ? 'border-white/10 hover:border-[#C8A96B]' : 'border-black/10 hover:border-[#C8A96B] hover:text-[#C8A96B]'}`}
            >
              <Send size={16} />
            </a>
            <a
              href="https://instagram.com"
              target="_blank"
              rel="noopener noreferrer"
              className={`p-2 border transition-colors duration-300 ${theme === 'dark' ? 'border-white/10 hover:border-[#C8A96B]' : 'border-black/10 hover:border-[#C8A96B] hover:text-[#C8A96B]'}`}
            >
              <Instagram size={16} />
            </a>
            <a
              href="http://localhost:8000"
              target="_blank"
              rel="noopener noreferrer"
              className={`p-2 border transition-colors duration-300 ${theme === 'dark' ? 'border-white/10 hover:border-[#C8A96B]' : 'border-black/10 hover:border-[#C8A96B] hover:text-[#C8A96B]'}`}
            >
              <Globe size={16} />
            </a>
          </div>
          <span className={`text-[10px] uppercase tracking-widest block font-serif ${descClass}`}>
            Designed for Hackathon 2026
          </span>
        </div>

      </div>

      {/* Copyright */}
      <div className={`max-w-7xl mx-auto border-t pt-8 flex flex-col md:flex-row justify-between items-center text-[10px] uppercase tracking-widest font-mono ${copyrightWrapperClass}`}>
        <span>© {new Date().getFullYear()} Velora Hotel & Suites. {t.foot_all}</span>
        <span className="flex items-center gap-1 mt-4 md:mt-0">
          <Award size={10} className="text-[#C8A96B]" /> {t.foot_resort}
        </span>
      </div>
    </footer>
  )
}
