import React, { useState, useRef, useEffect } from 'react'
import { MessageSquare, X, Send, Bot, Sparkles } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'

const BACKEND_URL = 'http://localhost:8000'

const WIDGET_TRANSLATIONS = {
  uz: {
    headerTitle: 'AI Konsyerj',
    headerSubtitle: 'Premium Yordamchi',
    inputPlaceholder: 'Savolingizni yozing...',
    welcomeMessage: 'Assalomu alaykum! Men Velora Hotel mehmonxonasining aqlli yordamchisiman. Sizga qanday yordam bera olaman?',
    suggestions: [
      '🚪 Xonalar va narxlar haqida',
      '📍 Mehmonxona manzili qayerda?',
      '📞 Aloqa telefoni qanday?'
    ],
    errorMsg: 'Kechirasiz, javob olishda xatolik yuz berdi.'
  },
  ru: {
    headerTitle: 'AI Консьерж',
    headerSubtitle: 'Премиальный Помощник',
    inputPlaceholder: 'Введите ваш вопрос...',
    welcomeMessage: 'Здравствуйте! Я умный помощник отеля Velora Hotel. Чем могу вам помочь?',
    suggestions: [
      '🚪 О номерах и ценах',
      '📍 Где находится отель?',
      '📞 Какой контактный телефон?'
    ],
    errorMsg: 'Извините, произошла ошибка при получении ответа.'
  },
  en: {
    headerTitle: 'AI Concierge',
    headerSubtitle: 'Premium Assistant',
    inputPlaceholder: 'Type your question...',
    welcomeMessage: 'Hello! I am the smart assistant of Velora Hotel. How can I help you today?',
    suggestions: [
      '🚪 About rooms and pricing',
      '📍 Where is the hotel located?',
      '📞 What is the contact number?'
    ],
    errorMsg: 'Sorry, an error occurred while fetching the response.'
  }
}

// Custom Gemini Multi-color Gradient Icon matching official design
function GeminiIcon({ size = 24, className = "" }) {
  return (
    <svg 
      width={size} 
      height={size} 
      viewBox="0 0 24 24" 
      fill="none" 
      xmlns="http://www.w3.org/2000/svg"
      className={className}
    >
      <defs>
        <linearGradient id="geminiGradient" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#FFD600" /> {/* Yellow */}
          <stop offset="30%" stopColor="#FF3D00" /> {/* Red/Orange */}
          <stop offset="65%" stopColor="#00E676" /> {/* Green */}
          <stop offset="100%" stopColor="#2979FF" /> {/* Blue */}
        </linearGradient>
      </defs>
      <path 
        d="M12 2C12 7.5 7.5 12 2 12C7.5 12 12 16.5 12 22C12 16.5 16.5 12 22 12C16.5 12 12 7.5 12 2Z" 
        fill="url(#geminiGradient)"
      />
    </svg>
  );
}

export default function GeminiChatWidget({ lang = 'uz' }) {
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState([])
  const [inputValue, setInputValue] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef(null)

  const t = WIDGET_TRANSLATIONS[lang] || WIDGET_TRANSLATIONS['uz']

  // Set initial welcome message
  useEffect(() => {
    setMessages([
      {
        id: 'welcome',
        text: t.welcomeMessage,
        isBot: true,
        timestamp: new Date()
      }
    ])
  }, [lang])

  // Scroll to bottom whenever messages list updates
  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' })
    }
  }, [messages, isOpen])

  const handleSendMessage = async (textToSend) => {
    const text = textToSend || inputValue.trim()
    if (!text) return

    if (!textToSend) {
      setInputValue('')
    }

    const userMessage = {
      id: Date.now().toString(),
      text: text,
      isBot: false,
      timestamp: new Date()
    }

    setMessages((prev) => [...prev, userMessage])
    setIsLoading(true)

    try {
      const response = await fetch(`${BACKEND_URL}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message: text })
      })

      if (!response.ok) {
        throw new Error('Chat API failure')
      }

      const data = await response.json()
      
      const botMessage = {
        id: (Date.now() + 1).toString(),
        text: data.response,
        isBot: true,
        timestamp: new Date()
      }

      setMessages((prev) => [...prev, botMessage])
    } catch (error) {
      console.error('Error talking with Gemini API:', error)
      const errorMessage = {
        id: (Date.now() + 1).toString(),
        text: t.errorMsg,
        isBot: true,
        timestamp: new Date(),
        isError: true
      }
      setMessages((prev) => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSendMessage()
    }
  }

  return (
    <div className="fixed bottom-6 right-6 z-50 font-sans">
      {/* Floating Chat Window */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 50, scale: 0.9 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 50, scale: 0.9 }}
            transition={{ duration: 0.3, ease: 'easeOut' }}
            className="mb-4 w-96 max-w-[calc(100vw-2rem)] h-[500px] max-h-[80vh] flex flex-col rounded-2xl bg-[#0F0F0F]/95 border border-[#C8A96B]/30 backdrop-blur-xl shadow-2xl overflow-hidden"
          >
            {/* Header */}
            <div className="p-4 bg-gradient-to-r from-[#1A1A1A] to-[#0A0A0A] border-b border-[#C8A96B]/20 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="relative p-2 rounded-xl bg-zinc-900 border border-zinc-800 flex items-center justify-center">
                  <GeminiIcon size={20} className="animate-pulse" />
                  <span className="absolute bottom-0 right-0 w-2.5 h-2.5 bg-green-500 border-2 border-[#0F0F0F] rounded-full"></span>
                </div>
                <div>
                  <h3 className="font-semibold text-sm text-[#C8A96B] leading-none">{t.headerTitle}</h3>
                  <span className="text-[10px] text-zinc-400 font-medium">{t.headerSubtitle}</span>
                </div>
              </div>
              <button
                onClick={() => setIsOpen(false)}
                className="p-1.5 rounded-lg bg-zinc-800/50 hover:bg-zinc-800 text-zinc-400 hover:text-white transition-colors cursor-pointer"
              >
                <X size={16} />
              </button>
            </div>

            {/* Chat Body */}
            <div className="flex-1 overflow-y-auto p-4 space-y-3 scrollbar-thin scrollbar-thumb-zinc-800">
              {messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`flex ${msg.isBot ? 'justify-start' : 'justify-end'}`}
                >
                  <div
                    className={`max-w-[80%] p-3 rounded-2xl text-sm leading-relaxed ${
                      msg.isBot
                        ? msg.isError
                          ? 'bg-red-950/40 border border-red-500/30 text-red-200'
                          : 'bg-zinc-900/80 border border-zinc-800 text-zinc-100 rounded-tl-sm'
                        : 'bg-gradient-to-br from-[#C8A96B] to-[#B39355] text-[#0A0A0A] font-medium rounded-tr-sm shadow-md'
                    }`}
                  >
                    {msg.text}
                  </div>
                </div>
              ))}
              
              {/* Typing indicator */}
              {isLoading && (
                <div className="flex justify-start">
                  <div className="p-3 rounded-2xl bg-zinc-900/80 border border-zinc-800 rounded-tl-sm flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-[#C8A96B] animate-bounce" style={{ animationDelay: '0ms' }}></span>
                    <span className="w-2 h-2 rounded-full bg-[#C8A96B] animate-bounce" style={{ animationDelay: '150ms' }}></span>
                    <span className="w-2 h-2 rounded-full bg-[#C8A96B] animate-bounce" style={{ animationDelay: '300ms' }}></span>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>

            {/* Suggestions */}
            {messages.length === 1 && !isLoading && (
              <div className="p-3 bg-zinc-900/40 border-t border-zinc-800 flex flex-col gap-2">
                {t.suggestions.map((suggestion, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSendMessage(suggestion)}
                    className="text-left text-xs px-3 py-2 rounded-lg bg-zinc-850 hover:bg-zinc-800 text-zinc-300 border border-zinc-800 hover:border-[#C8A96B]/30 transition-all cursor-pointer"
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            )}

            {/* Input Footer */}
            <div className="p-3 bg-[#0C0C0C] border-t border-zinc-800 flex items-center gap-2">
              <input
                type="text"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyDown={handleKeyPress}
                placeholder={t.inputPlaceholder}
                disabled={isLoading}
                className="flex-1 bg-zinc-900 border border-zinc-800 focus:border-[#C8A96B]/50 rounded-xl px-3 py-2 text-sm text-white placeholder-zinc-500 outline-none transition-colors disabled:opacity-55"
              />
              <button
                onClick={() => handleSendMessage()}
                disabled={isLoading || !inputValue.trim()}
                className="p-2.5 rounded-xl bg-gradient-to-br from-[#C8A96B] to-[#B39355] hover:opacity-90 active:scale-95 text-[#0A0A0A] font-semibold transition-all disabled:opacity-50 disabled:scale-100 flex items-center justify-center cursor-pointer"
              >
                <Send size={16} />
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Floating Circle Button */}
      <motion.button
        onClick={() => setIsOpen(!isOpen)}
        whileHover={{ scale: 1.08 }}
        whileTap={{ scale: 0.95 }}
        className="w-14 h-14 rounded-full bg-zinc-950 shadow-lg shadow-[#C8A96B]/15 flex items-center justify-center text-[#0A0A0A] hover:brightness-110 transition-all border border-[#C8A96B]/30 cursor-pointer focus:outline-none"
      >
        {isOpen ? (
          <X size={24} className="text-zinc-400 transition-transform duration-300 rotate-90" />
        ) : (
          <GeminiIcon size={28} className="transition-transform duration-300 hover:rotate-12 animate-pulse" />
        )}
      </motion.button>
    </div>
  )
}
