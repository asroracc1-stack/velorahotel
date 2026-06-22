import React, { useState, useEffect } from 'react'
import { Menu, X, Sun, Moon } from 'lucide-react'

export default function Header({ lang, setLang, theme, setTheme, t }) {
  const [isScrolled, setIsScrolled] = useState(false)
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false)

  useEffect(() => {
    const handleScroll = () => {
      if (window.scrollY > 50) {
        setIsScrolled(true)
      } else {
        setIsScrolled(false)
      }
    }
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  const navLinks = [
    { name: t.home, href: '#home' },
    { name: t.about, href: '#about' },
    { name: t.rooms, href: '#rooms' },
    { name: t.services, href: '#services' },
    { name: t.gallery, href: '#gallery' },
    { name: t.location, href: '#location' }
  ]

  const languages = [
    { code: 'uz', name: 'UZ' },
    { code: 'ru', name: 'RU' },
    { code: 'en', name: 'EN' }
  ]

  const headerBgClass = theme === 'dark'
    ? isScrolled ? 'bg-[#0A0A0A]/90 border-[#C8A96B]/20' : 'bg-transparent border-transparent'
    : isScrolled ? 'bg-[#FAF9F6]/90 border-[#C8A96B]/20' : 'bg-transparent border-transparent'

  const textClass = theme === 'dark' ? 'text-white' : 'text-[#111111]'
  const textMutedClass = theme === 'dark' ? 'text-white/60' : 'text-black/60'
  const textHoverClass = 'hover:text-[#C8A96B]'

  return (
    <header
      className={`fixed top-0 left-0 w-full z-50 transition-all duration-500 border-b py-4 backdrop-blur-md ${headerBgClass}`}
    >
      <div className="max-w-7xl mx-auto px-6 flex justify-between items-center">
        {/* Logo */}
        <a href="#home" className="flex items-center">
          <img src="/logo.svg" alt="Velora Hotel Logo" className="h-12 w-12 sm:h-14 sm:w-14 object-contain" />
        </a>

        {/* Desktop Nav */}
        <nav className="hidden lg:flex space-x-6 items-center">
          {navLinks.map((link) => (
            <a
              key={link.name}
              href={link.href}
              className={`text-xs uppercase tracking-widest transition-colors duration-300 font-medium ${textClass} ${textHoverClass}`}
            >
              {link.name}
            </a>
          ))}
        </nav>

        {/* Controls (Theme, Language, Bot Link) */}
        <div className="hidden md:flex items-center space-x-6">
          {/* Theme Switcher */}
          <button
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            className={`p-2 hover:text-[#C8A96B] transition-colors focus:outline-none ${textClass}`}
            title={theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
          >
            {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
          </button>

          {/* Language Switcher */}
          <div className="flex space-x-2 border-l border-r border-[#C8A96B]/30 px-4">
            {languages.map((l) => (
              <button
                key={l.code}
                onClick={() => setLang(l.code)}
                className={`text-xs px-2 py-1 font-mono transition-all duration-300 ${
                  lang === l.code
                    ? 'text-[#C8A96B] font-bold border border-[#C8A96B]/30 bg-[#C8A96B]/5'
                    : `${textClass} opacity-50 hover:opacity-100`
                }`}
              >
                {l.name}
              </button>
            ))}
          </div>

          {/* Book Button */}
          <a
            href="https://t.me/velorahotel_bot"
            target="_blank"
            rel="noopener noreferrer"
            className="px-5 py-2 border border-[#C8A96B] text-[#C8A96B] rounded-none text-xs uppercase tracking-widest hover:bg-[#C8A96B] hover:text-[#0A0A0A] transition-all duration-500 font-semibold"
          >
            {t.book_now}
          </a>
        </div>

        {/* Mobile menu and control buttons */}
        <div className="flex items-center space-x-4 md:hidden">
          {/* Mobile Theme Toggle */}
          <button
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            className={`p-1 hover:text-[#C8A96B] transition-colors focus:outline-none ${textClass}`}
          >
            {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
          </button>

          {/* Mobile Menu Button */}
          <button
            onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
            className={`${textClass} hover:text-[#C8A96B] transition-colors focus:outline-none`}
          >
            {isMobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
          </button>
        </div>
      </div>

      {/* Mobile Navigation Panel */}
      {isMobileMenuOpen && (
        <div className={`md:hidden absolute top-full left-0 w-full border-b border-[#C8A96B]/20 py-6 px-6 flex flex-col space-y-5 animate-fade-in ${
          theme === 'dark' ? 'bg-[#0A0A0A]' : 'bg-[#FAF9F6]'
        }`}>
          {/* Mobile Nav Links */}
          {navLinks.map((link) => (
            <a
              key={link.name}
              href={link.href}
              onClick={() => setIsMobileMenuOpen(false)}
              className={`text-xs uppercase tracking-widest transition-colors duration-300 py-1 ${textClass} ${textHoverClass}`}
            >
              {link.name}
            </a>
          ))}

          {/* Mobile Language Switcher */}
          <div className="flex space-x-3 pt-2 border-t border-white/5">
            {languages.map((l) => (
              <button
                key={l.code}
                onClick={() => {
                  setLang(l.code)
                  setIsMobileMenuOpen(false)
                }}
                className={`text-xs px-3 py-1.5 font-mono border ${
                  lang === l.code
                    ? 'text-[#C8A96B] border-[#C8A96B] bg-[#C8A96B]/5'
                    : `border-white/10 ${textClass} opacity-60`
                }`}
              >
                {l.name}
              </button>
            ))}
          </div>

          {/* Mobile Book Button */}
          <a
            href="https://t.me/velorahotel_bot"
            target="_blank"
            rel="noopener noreferrer"
            onClick={() => setIsMobileMenuOpen(false)}
            className="w-full text-center px-6 py-3 bg-[#C8A96B] text-[#0A0A0A] rounded-none text-xs uppercase tracking-widest font-bold hover:bg-[#C8A96B]/90 transition-all duration-300"
          >
            {t.book_now}
          </a>
        </div>
      )}
    </header>
  )
}
