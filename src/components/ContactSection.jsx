import React, { useEffect, useRef, useState } from 'react'
import { motion } from 'framer-motion'
import { MapPin, Phone, Mail, Clock, Compass, Navigation, ExternalLink, Globe } from 'lucide-react'

// Local translations for map buttons and states
const localT = {
  uz: {
    openInMaps: "Google Xaritasida ochish",
    getDirections: "Yo'nalish olish",
    hotelName: "Velora Mehmonxonasi",
    mapMode: "Google Xaritalar",
    loading: "Xarita yuklanmoqda...",
    clickMarker: "Tafsilotlar uchun markerni bosing",
    errorLoading: "Interaktiv xaritani yuklab bo'lmadi. Muqobil xarita yoqilgan."
  },
  ru: {
    openInMaps: "Открыть в Google Картах",
    getDirections: "Проложить маршрут",
    hotelName: "Отель Velora",
    mapMode: "Google Карты",
    loading: "Загрузка карты...",
    clickMarker: "Нажмите на маркер для деталей",
    errorLoading: "Не удалось загрузить интерактивную карту. Включена альтернативная карта."
  },
  en: {
    openInMaps: "Open in Google Maps",
    getDirections: "Get Directions",
    hotelName: "Velora Hotel",
    mapMode: "Google Maps",
    loading: "Loading map...",
    clickMarker: "Click marker for details",
    errorLoading: "Could not load interactive map. Fallback map enabled."
  }
}

// Custom Premium Dark Style for Google Maps
const darkMapStyle = [
  { elementType: "geometry", stylers: [{ color: "#111111" }] },
  { elementType: "labels.icon", stylers: [{ visibility: "on" }, { saturation: -100 }, { lightness: -40 }] },
  { elementType: "labels.text.fill", stylers: [{ color: "#C8A96B" }, { weight: "300" }] },
  { elementType: "labels.text.stroke", stylers: [{ color: "#111111" }, { weight: "600" }] },
  {
    featureType: "administrative",
    elementType: "geometry",
    stylers: [{ color: "#C8A96B" }, { opacity: 0.15 }],
  },
  {
    featureType: "administrative.country",
    elementType: "labels.text.fill",
    stylers: [{ color: "#C8A96B" }],
  },
  {
    featureType: "administrative.land_parcel",
    stylers: [{ visibility: "off" }],
  },
  {
    featureType: "administrative.locality",
    elementType: "labels.text.fill",
    stylers: [{ color: "#FFFFFF" }],
  },
  {
    featureType: "poi",
    elementType: "geometry",
    stylers: [{ color: "#181818" }]
  },
  {
    featureType: "poi",
    elementType: "labels.text.fill",
    stylers: [{ color: "#a5a5a5" }],
  },
  {
    featureType: "poi.park",
    elementType: "geometry",
    stylers: [{ color: "#131313" }],
  },
  {
    featureType: "poi.park",
    elementType: "labels.text.fill",
    stylers: [{ color: "#C8A96B" }, { opacity: 0.6 }],
  },
  {
    featureType: "road",
    elementType: "geometry.fill",
    stylers: [{ color: "#1e1e1e" }],
  },
  {
    featureType: "road",
    elementType: "geometry.stroke",
    stylers: [{ color: "#C8A96B" }, { opacity: 0.1 }, { weight: 1 }],
  },
  {
    featureType: "road",
    elementType: "labels.text.fill",
    stylers: [{ color: "#8a8a8a" }],
  },
  {
    featureType: "road.highway",
    elementType: "geometry",
    stylers: [{ color: "#222222" }],
  },
  {
    featureType: "road.highway",
    elementType: "geometry.stroke",
    stylers: [{ color: "#C8A96B" }, { opacity: 0.2 }],
  },
  {
    featureType: "road.highway.controlled_access",
    elementType: "geometry",
    stylers: [{ color: "#2d2d2d" }],
  },
  {
    featureType: "water",
    elementType: "geometry",
    stylers: [{ color: "#080808" }],
  },
  {
    featureType: "water",
    elementType: "labels.text.fill",
    stylers: [{ color: "#555555" }],
  },
]

export default function ContactSection({ lang, theme, t }) {
  const lt = localT[lang] || localT.en

  const [mapLoaded, setMapLoaded] = useState(false)
  const [mapError, setMapError] = useState(false)
  const [isIframeFallback, setIsIframeFallback] = useState(false)
  const mapRef = useRef(null)

  const hotelCoords = { lat: 41.31115, lng: 69.27975 } // Real coordinates for Velora Hotel (near Amir Temur Square)
  const googleMapsUrl = `https://www.google.com/maps/dir/?api=1&destination=${hotelCoords.lat},${hotelCoords.lng}`

  // Correct URL for fallback iframe without any pb syntax errors
  const fallbackIframeSrc = "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d2996.9947883907106!2d69.2801452!3d41.3129035!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x38ae8b2be1bf8015%3A0xe5566f1035cd5a1!2sAmir%20Temur%20Square!5e0!3m2!1sen!2suz!4v1718985600000!5m2!1sen!2suz"

  useEffect(() => {
    // Read the Google Maps API Key from Vite env variables
    const apiKey = import.meta.env.VITE_GOOGLE_MAPS_API_KEY

    if (!apiKey) {
      // Force fallback if key is missing
      setIsIframeFallback(true)
      return
    }

    if (window.google && window.google.maps) {
      setMapLoaded(true)
      return
    }

    const scriptId = 'google-maps-script'
    let script = document.getElementById(scriptId)

    if (!script) {
      script = document.createElement('script')
      script.id = scriptId
      script.src = `https://maps.googleapis.com/maps/api/js?key=${apiKey}`
      script.async = true;
      script.defer = true;

      script.onload = () => {
        setMapLoaded(true)
      }

      script.onerror = () => {
        setMapError(true)
        setIsIframeFallback(true)
      }

      document.head.appendChild(script)
    } else {
      const handleLoad = () => setMapLoaded(true)
      const handleError = () => {
        setMapError(true)
        setIsIframeFallback(true)
      }
      script.addEventListener('load', handleLoad)
      script.addEventListener('error', handleError)
      return () => {
        script.removeEventListener('load', handleLoad)
        script.removeEventListener('error', handleError)
      }
    }
  }, [])

  // Initialize interactive map when script is loaded
  useEffect(() => {
    if (isIframeFallback || !mapLoaded || !mapRef.current || !window.google || !window.google.maps) return

    try {
      const mapOptions = {
        center: hotelCoords,
        zoom: 16,
        styles: darkMapStyle,
        disableDefaultUI: false,
        zoomControl: true,
        mapTypeControl: false,
        streetViewControl: false,
        fullscreenControl: true,
      }

      const map = new window.google.maps.Map(mapRef.current, mapOptions)

      // SVG representing a luxury golden hotel marker
      const goldHotelSvg = `
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 50 50" width="50" height="50">
          <!-- Outer circle glowing effect -->
          <circle cx="25" cy="25" r="22" fill="#0A0A0A" stroke="#C8A96B" stroke-width="2.5" />
          <circle cx="25" cy="25" r="18" fill="rgba(200, 169, 107, 0.15)" />
          
          <!-- Inner crown / hotel luxury vector -->
          <path d="M25 12 L33 19 L30 34 L20 34 L17 19 Z" fill="#C8A96B" opacity="0.3" />
          <path d="M25 15 L31 20 L29 32 L21 32 L19 20 Z" stroke="#C8A96B" stroke-width="1.8" fill="none" />
          
          <!-- Golden Star in Center -->
          <path d="M25 19 L26.5 22.5 L30 22.5 L27 24.5 L28.5 28 L25 26 L21.5 28 L23 24.5 L20 22.5 L23.5 22.5 Z" fill="#C8A96B" />
          <circle cx="25" cy="38" r="2" fill="#C8A96B" />
        </svg>
      `

      const marker = new window.google.maps.Marker({
        position: hotelCoords,
        map: map,
        title: lt.hotelName,
        icon: {
          url: `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(goldHotelSvg)}`,
          scaledSize: new window.google.maps.Size(46, 46),
          anchor: new window.google.maps.Point(23, 23)
        },
        animation: window.google.maps.Animation.DROP
      })

      const contentString = `
        <div style="color: #0A0A0A; padding: 12px; font-family: sans-serif; max-width: 250px; text-align: left;">
          <h3 style="margin: 0 0 6px 0; font-size: 15px; font-weight: 700; color: #C8A96B; text-transform: uppercase; tracking-wider; font-family: Georgia, serif;">${lt.hotelName}</h3>
          <p style="margin: 0 0 8px 0; font-size: 12px; color: #444; line-height: 1.4;">12 Amir Temur Square, Tashkent</p>
          <p style="margin: 0 0 12px 0; font-size: 12px; color: #111; font-weight: 600;">+998 71 200 00 00</p>
          <a href="${googleMapsUrl}" target="_blank" rel="noopener noreferrer" 
             style="display: inline-flex; align-items: center; justify-content: center; background-color: #C8A96B; color: #0A0A0A; border: none; padding: 8px 14px; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; text-decoration: none; width: 100%; box-sizing: border-box; transition: background-color 0.2s;">
            ${lt.getDirections}
          </a>
        </div>
      `

      const infowindow = new window.google.maps.InfoWindow({
        content: contentString,
      })

      marker.addListener("click", () => {
        infowindow.open({
          anchor: marker,
          map,
        })
      })

      // Open automatically on load
      infowindow.open({
        anchor: marker,
        map,
      })

    } catch (e) {
      console.error("Error drawing Google Map:", e)
      setIsIframeFallback(true)
    }
  }, [mapLoaded, isIframeFallback])

  // Style properties matching current site theme
  const bgClass = theme === 'dark' ? 'bg-[#0A0A0A] text-white border-b border-[#C8A96B]/15' : 'bg-[#FAF9F6] text-[#111111] border-b border-[#C8A96B]/25'
  const textMutedClass = theme === 'dark' ? 'text-white/60' : 'text-black/60'
  const cardClass = theme === 'dark' ? 'bg-[#111111]/30 border-white/5 hover:border-[#C8A96B]/30' : 'bg-white border-[#C8A96B]/15 shadow-sm hover:border-[#C8A96B]/50'
  const labelMutedClass = theme === 'dark' ? 'text-white/40' : 'text-black/50'

  // Map theme filter for dark luxury look of standard embed map
  const mapFilter = theme === 'dark' 
    ? 'invert(90%) hue-rotate(180deg) brightness(95%) contrast(90%)' 
    : 'none'

  // Animation variants
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.15,
        delayChildren: 0.1
      }
    }
  }

  const itemVariants = {
    hidden: { opacity: 0, y: 30 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.8, ease: [0.16, 1, 0.3, 1] }
    }
  }

  const mapContainerVariants = {
    hidden: { opacity: 0, scale: 0.98 },
    visible: {
      opacity: 1,
      scale: 1,
      transition: { duration: 1, ease: [0.16, 1, 0.3, 1] }
    }
  }

  return (
    <section id="location" className={`py-28 px-6 transition-colors duration-500 overflow-hidden ${bgClass}`}>
      <div className="max-w-7xl mx-auto">
        <motion.div 
          className="grid grid-cols-1 lg:grid-cols-12 gap-16 items-stretch"
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, amount: 0.2 }}
        >
          
          {/* Contact coordinates / Details */}
          <div className="lg:col-span-5 flex flex-col justify-between space-y-12">
            <motion.div variants={itemVariants}>
              <span className="text-xs uppercase tracking-[0.4em] text-[#C8A96B] font-bold mb-4 block">
                {t.loc_sub}
              </span>
              <h2 className="text-3xl md:text-5xl font-serif tracking-wide mb-6 leading-tight">
                {t.loc_title}
              </h2>
              <div className="w-12 h-[1px] bg-[#C8A96B] mb-8" />
              <p className={`font-light leading-relaxed text-sm md:text-base ${textMutedClass}`}>
                {t.loc_desc}
              </p>
            </motion.div>

            {/* Info Cards */}
            <div className="space-y-4">
              {/* Address card */}
              <motion.div 
                variants={itemVariants}
                className={`flex items-center space-x-4 p-5 border transition-all duration-500 rounded-none group ${cardClass}`}
              >
                <div className="p-3 bg-[#C8A96B]/10 border border-[#C8A96B]/20 group-hover:bg-[#C8A96B] group-hover:text-[#0A0A0A] transition-all duration-500 text-[#C8A96B]">
                  <MapPin className="w-5 h-5" />
                </div>
                <div>
                  <span className={`text-[9px] uppercase tracking-widest block font-semibold ${labelMutedClass}`}>{t.loc_addr}</span>
                  <span className="text-sm font-medium">12 Amir Temur Square, Tashkent, Uzbekistan</span>
                </div>
              </motion.div>

              {/* Phone card */}
              <motion.div 
                variants={itemVariants}
                className={`flex items-center space-x-4 p-5 border transition-all duration-500 rounded-none group ${cardClass}`}
              >
                <div className="p-3 bg-[#C8A96B]/10 border border-[#C8A96B]/20 group-hover:bg-[#C8A96B] group-hover:text-[#0A0A0A] transition-all duration-500 text-[#C8A96B]">
                  <Phone className="w-5 h-5" />
                </div>
                <div>
                  <span className={`text-[9px] uppercase tracking-widest block font-semibold ${labelMutedClass}`}>{t.loc_phone}</span>
                  <a href="tel:+998712000000" className="text-sm font-medium hover:text-[#C8A96B] transition-colors duration-300">+998 71 200 00 00</a>
                </div>
              </motion.div>

              {/* Email card */}
              <motion.div 
                variants={itemVariants}
                className={`flex items-center space-x-4 p-5 border transition-all duration-500 rounded-none group ${cardClass}`}
              >
                <div className="p-3 bg-[#C8A96B]/10 border border-[#C8A96B]/20 group-hover:bg-[#C8A96B] group-hover:text-[#0A0A0A] transition-all duration-500 text-[#C8A96B]">
                  <Mail className="w-5 h-5" />
                </div>
                <div>
                  <span className={`text-[9px] uppercase tracking-widest block font-semibold ${labelMutedClass}`}>{t.loc_email}</span>
                  <a href="mailto:info@velorahotel.uz" className="text-sm font-medium hover:text-[#C8A96B] transition-colors duration-300">info@velorahotel.uz</a>
                </div>
              </motion.div>

              {/* Clock card */}
              <motion.div 
                variants={itemVariants}
                className={`flex items-center space-x-4 p-5 border transition-all duration-500 rounded-none group ${cardClass}`}
              >
                <div className="p-3 bg-[#C8A96B]/10 border border-[#C8A96B]/20 group-hover:bg-[#C8A96B] group-hover:text-[#0A0A0A] transition-all duration-500 text-[#C8A96B]">
                  <Clock className="w-5 h-5" />
                </div>
                <div>
                  <span className={`text-[9px] uppercase tracking-widest block font-semibold ${labelMutedClass}`}>{t.loc_check}</span>
                  <span className="text-sm font-medium">Check-in: 14:00 | Check-out: 12:00</span>
                </div>
              </motion.div>
            </div>
          </div>

          {/* Map display block */}
          <motion.div 
            variants={mapContainerVariants}
            className="lg:col-span-7 h-[500px] lg:h-auto min-h-[450px] relative border border-[#C8A96B]/25 overflow-hidden group/map shadow-xl flex items-stretch"
          >
            {/* Background luxury accent line */}
            <div className="absolute top-0 left-0 w-full h-[2px] bg-gradient-to-r from-transparent via-[#C8A96B] to-transparent z-10 opacity-65" />
            
            {/* Loader Spinner (when Google maps API is loading and not falling back) */}
            {!mapLoaded && !isIframeFallback && (
              <div className="absolute inset-0 bg-[#0A0A0A] flex flex-col items-center justify-center space-y-4 z-20">
                <div className="w-10 h-10 border-2 border-[#C8A96B]/30 border-t-[#C8A96B] rounded-full animate-spin" />
                <span className="text-xs uppercase tracking-widest text-[#C8A96B] font-serif font-light">{lt.loading}</span>
              </div>
            )}

            {/* Custom Interactive Google Map Container */}
            {!isIframeFallback ? (
              <div 
                ref={mapRef} 
                className="w-full h-full min-h-[450px]" 
              />
            ) : (
              /* Fallback Beautiful Iframe */
              <div className="w-full h-full relative min-h-[450px] overflow-hidden">
                <iframe
                  title="Velora Hotel Location Map"
                  src={fallbackIframeSrc}
                  width="100%"
                  height="100%"
                  style={{ border: 0, filter: mapFilter }}
                  allowFullScreen=""
                  loading="lazy"
                  referrerPolicy="no-referrer-when-downgrade"
                  className="absolute inset-0 w-full h-full transition-transform duration-700 ease-out group-hover/map:scale-[1.02]"
                />
              </div>
            )}

            {/* Floating Luxury Detail Panel (visible on desktop) */}
            <div className="absolute top-6 left-6 z-10 max-w-[280px] bg-[#0A0A0A]/95 border border-[#C8A96B]/30 p-5 backdrop-blur-md shadow-2xl pointer-events-auto hidden sm:block">
              <div className="flex items-center space-x-2 mb-3">
                <Globe className="w-3.5 h-3.5 text-[#C8A96B] animate-pulse" />
                <span className="text-[9px] uppercase tracking-[0.2em] text-[#C8A96B] font-bold">{isIframeFallback ? lt.mapMode : 'Velora Luxury'}</span>
              </div>
              <h3 className="text-lg font-serif text-white tracking-wide mb-2">{lt.hotelName}</h3>
              <p className="text-xs text-white/60 font-light mb-1 leading-relaxed">12 Amir Temur Square, Tashkent, Uzbekistan</p>
              <p className="text-xs text-[#C8A96B]/90 font-medium mb-4">+998 71 200 00 00</p>
              <a
                href={googleMapsUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center space-x-2 text-[10px] uppercase tracking-widest font-bold text-white bg-[#C8A96B]/15 hover:bg-[#C8A96B] hover:text-[#0A0A0A] border border-[#C8A96B]/40 px-4 py-2.5 transition-all duration-300 w-full justify-center"
              >
                <Navigation className="w-3 h-3" />
                <span>{lt.getDirections}</span>
              </a>
            </div>

            {/* "Open in Google Maps" floating button at bottom right */}
            <div className="absolute bottom-6 right-6 z-10">
              <a
                href={googleMapsUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center space-x-2 bg-[#C8A96B] hover:bg-white text-[#0A0A0A] px-5 py-3 text-xs uppercase tracking-widest font-bold transition-all duration-300 shadow-xl border border-transparent hover:border-[#C8A96B]/20"
              >
                <Compass className="w-4 h-4 animate-spin-slow" />
                <span>{lt.openInMaps}</span>
                <ExternalLink className="w-3.5 h-3.5" />
              </a>
            </div>
            
          </motion.div>
        </motion.div>
      </div>
    </section>
  )
}
