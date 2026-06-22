import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Star } from 'lucide-react'

export default function Testimonials({ lang, theme, t }) {
  const [index, setIndex] = useState(0)

  const reviews = {
    uz: [
      {
        id: 1,
        name: 'Ser Jonatan Vens',
        role: 'Diplomatik Elchi',
        text: '“Velora Hotel - meʼmorchilik durdonasi. Tinch shinam xonalar, yuqori darajadagi xizmatlar bilan birgalikda biznes uchrashuvlarimiz uchun eng maqbul tanlovdir.”',
        rating: 5
      },
      {
        id: 2,
        name: 'Elena Rostova',
        role: 'Sayohat Jurnalisti',
        text: '“Tafsilotlarga boʻlgan eʼtibor hayratlanarli. Tilla rangli dekoratsiyalardan tortib xususiy basseynlargacha, hamma narsa qirollik saroyidek taassurot beradi.”',
        rating: 5
      },
      {
        id: 3,
        name: 'Ahror Fayzullayev',
        role: 'Texnologik Investor',
        text: '“Mukammal hashamat. Ularning Telegram boti orqali bron qilish bir necha soniya vaqt oladi va Google Sheets bilan real vaqtda sinxronlash ajoyib ishlaydi.”',
        rating: 5
      }
    ],
    ru: [
      {
        id: 1,
        name: 'Сэр Джонатан Вэнс',
        role: 'Дипломатический Посол',
        text: '«Отель Velora — это шедевр дизайна. Тихие номера в сочетании с первоклассным обслуживанием делают его единственным местом моего пребывания во время бизнес-визитов.»',
        rating: 5
      },
      {
        id: 2,
        name: 'Елена Ростова',
        role: 'Журналист-путешественник',
        text: '«Внимание к деталям захватывает дух. От золотых архитектурных акцентов до частных кабан у бассейна на крыше — всё ощущается как королевская резиденция.»',
        rating: 5
      },
      {
        id: 3,
        name: 'Ахрор Файзуллаев',
        role: 'Технологический Инвестор',
        text: '«Чистая элегантность. Бронирование через их Telegram-бот занимает секунды, а синхронизация данных с таблицами работает безотказно.»',
        rating: 5
      }
    ],
    en: [
      {
        id: 1,
        name: 'Sir Jonathan Vance',
        role: 'Diplomatic Ambassador',
        text: '“Velora Hotel is a masterpiece of design. The quiet suites, paired with elite VIP service, make it the only place I stay when visiting for corporate congresses.”',
        rating: 5
      },
      {
        id: 2,
        name: 'Elena Rostova',
        role: 'Travel Journalist',
        text: '“The attention to detail is breathtaking. From the gold architectural highlights to the private sky pool cabanas, it feels like a royal residence.”',
        rating: 5
      },
      {
        id: 3,
        name: 'Ahror Fayzullayev',
        role: 'Technology Investor',
        text: '“Pure elegance. Booking through their Telegram Bot takes seconds, and the real-time sheet syncing ensures complete transaction integrity. Outstanding modern stack.”',
        rating: 5
      }
    ]
  }

  const activeReviews = reviews[lang] || reviews['en']

  useEffect(() => {
    const timer = setInterval(() => {
      setIndex((prev) => (prev + 1) % activeReviews.length)
    }, 5000)
    return () => clearInterval(timer)
  }, [activeReviews])

  const bgClass = theme === 'dark' ? 'bg-[#0A0A0A] text-white border-b border-[#C8A96B]/15' : 'bg-[#FAF9F6] text-[#111111] border-b border-[#C8A96B]/25'
  const textMutedClass = theme === 'dark' ? 'text-white/80' : 'text-black/80'
  const roleMutedClass = theme === 'dark' ? 'text-white/40' : 'text-black/55'

  return (
    <section className={`py-24 px-6 overflow-hidden transition-colors duration-500 ${bgClass}`}>
      <div className="max-w-4xl mx-auto text-center relative">
        <span className="text-xs uppercase tracking-[0.4em] text-[#C8A96B] font-bold mb-4 block">
          {t.test_sub}
        </span>
        <h2 className="text-3xl md:text-5xl font-serif tracking-wide mb-12">
          {t.test_title}
        </h2>

        {/* Carousel slide transition */}
        <div className="h-[250px] sm:h-[200px] flex items-center justify-center relative">
          <AnimatePresence mode="wait">
            <motion.div
              key={`${lang}-${index}`}
              initial={{ opacity: 0, x: 50 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -50 }}
              transition={{ duration: 0.6 }}
              className="absolute w-full px-4"
            >
              <div className="flex justify-center space-x-1 mb-6">
                {[...Array(activeReviews[index].rating)].map((_, i) => (
                  <Star key={i} size={16} className="text-[#C8A96B] fill-[#C8A96B]" />
                ))}
              </div>

              <p className={`text-lg sm:text-2xl font-serif italic font-light leading-relaxed mb-8 max-w-3xl mx-auto ${textMutedClass}`}>
                {activeReviews[index].text}
              </p>

              <div>
                <h4 className="text-sm uppercase tracking-widest text-[#C8A96B] font-bold">
                  {activeReviews[index].name}
                </h4>
                <span className={`text-xs uppercase tracking-widest mt-1 block ${roleMutedClass}`}>
                  {activeReviews[index].role}
                </span>
              </div>
            </motion.div>
          </AnimatePresence>
        </div>

        {/* Dots Navigator */}
        <div className="flex justify-center space-x-2 mt-8 z-10 relative">
          {activeReviews.map((_, idx) => (
            <button
              key={idx}
              onClick={() => setIndex(idx)}
              className={`w-2 h-2 rounded-full transition-all duration-300 ${
                index === idx ? 'bg-[#C8A96B] w-6' : 'bg-white/20'
              }`}
            />
          ))}
        </div>

      </div>
    </section>
  )
}
