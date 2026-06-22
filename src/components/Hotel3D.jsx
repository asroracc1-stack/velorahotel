import React, { Suspense, useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Stars } from '@react-three/drei'

function AbstractHotelModel() {
  const groupRef = useRef()

  // Animate the rotation of the abstract model
  useFrame((state) => {
    const t = state.clock.getElapsedTime()
    if (groupRef.current) {
      groupRef.current.rotation.y = t * 0.15
      groupRef.current.position.y = Math.sin(t * 0.5) * 0.15
    }
  })

  return (
    <group ref={groupRef}>
      {/* Foundation Platform */}
      <mesh position={[0, -1.2, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[2.5, 2.7, 0.2, 32]} />
        <meshStandardMaterial color="#111111" roughness={0.4} metalness={0.8} />
      </mesh>
      
      {/* Outer Rotating Luxury Rings */}
      <mesh position={[0, 0, 0]} rotation={[Math.PI / 6, 0, 0]}>
        <torusGeometry args={[2.0, 0.05, 16, 100]} />
        <meshStandardMaterial color="#C8A96B" roughness={0.1} metalness={0.9} />
      </mesh>
      <mesh position={[0, 0, 0]} rotation={[-Math.PI / 4, Math.PI / 3, 0]}>
        <torusGeometry args={[1.7, 0.04, 16, 100]} />
        <meshStandardMaterial color="#ffffff" roughness={0.1} metalness={0.9} />
      </mesh>

      {/* Central Pillar Structure (Abstract Luxury Hotel Facade) */}
      <mesh position={[0, 0, 0]}>
        <cylinderGeometry args={[0.8, 0.8, 2.0, 8, 1, true]} />
        <meshStandardMaterial color="#C8A96B" wireframe roughness={0.2} metalness={0.9} />
      </mesh>

      {/* Inner Glowing Core */}
      <mesh position={[0, 0, 0]}>
        <octahedronGeometry args={[0.5]} />
        <meshStandardMaterial color="#C8A96B" emissive="#C8A96B" emissiveIntensity={1.5} roughness={0.1} metalness={1.0} />
      </mesh>

      {/* Hanging Architectural Pillars */}
      {[-1.2, -0.4, 0.4, 1.2].map((x, i) => (
        <mesh key={i} position={[x, -0.2, 1.0]} rotation={[0, 0, 0]}>
          <boxGeometry args={[0.1, 1.6, 0.1]} />
          <meshStandardMaterial color="#C8A96B" roughness={0.3} metalness={0.85} />
        </mesh>
      ))}

      {/* Decorative Golden Spire */}
      <mesh position={[0, 1.3, 0]}>
        <coneGeometry args={[0.1, 0.6, 16]} />
        <meshStandardMaterial color="#C8A96B" roughness={0.1} metalness={0.9} />
      </mesh>
    </group>
  )
}

export default function Hotel3D({ lang, theme, t }) {
  const bgClass = theme === 'dark' ? 'bg-[#0A0A0A] text-white border-b border-[#C8A96B]/15' : 'bg-[#FAF9F6] text-[#111111] border-b border-[#C8A96B]/25'
  const textMutedClass = theme === 'dark' ? 'text-white/60' : 'text-black/60'
  const canvasWrapperClass = theme === 'dark'
    ? 'bg-[#111111]/40 border-[#C8A96B]/20'
    : 'bg-white border-[#C8A96B]/25 shadow-md'

  const borderLightClass = theme === 'dark' ? 'border-white/10' : 'border-black/10'
  const labelMutedClass = theme === 'dark' ? 'text-white/40' : 'text-black/50'

  return (
    <section className={`relative w-full py-24 px-6 overflow-hidden transition-colors duration-500 ${bgClass}`}>
      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-16 items-center">
        
        {/* Text Details */}
        <div className="order-2 lg:order-1 flex flex-col justify-center">
          <span className="text-xs uppercase tracking-[0.4em] text-[#C8A96B] font-bold mb-4">
            {t.three_sub}
          </span>
          <h2 className="text-3xl md:text-5xl font-serif tracking-wide mb-6 leading-tight">
            {t.three_title}
          </h2>
          <p className={`font-light leading-relaxed mb-8 text-base ${textMutedClass}`}>
            {t.three_desc}
          </p>
          
          <div className={`grid grid-cols-2 gap-6 border-t pt-8 ${borderLightClass}`}>
            <div>
              <span className="text-2xl font-serif text-[#C8A96B]">Orbit Control</span>
              <p className={`text-xs mt-1 uppercase tracking-widest ${labelMutedClass}`}>{t.three_rotate}</p>
            </div>
            <div>
              <span className="text-2xl font-serif text-[#C8A96B]">Dynamic Zoom</span>
              <p className={`text-xs mt-1 uppercase tracking-widest ${labelMutedClass}`}>{t.three_zoom}</p>
            </div>
          </div>
        </div>

        {/* 3D Canvas Box */}
        <div className={`order-1 lg:order-2 relative h-[450px] sm:h-[550px] w-full backdrop-blur-sm overflow-hidden transition-colors duration-500 ${canvasWrapperClass}`}>
          
          {/* Canvas loading hint */}
          <div className="absolute top-4 left-4 z-10 bg-black/60 border border-[#C8A96B]/30 px-3 py-1 text-[10px] text-[#C8A96B] uppercase tracking-widest font-mono">
            {t.three_render}
          </div>

          <Suspense fallback={
            <div className="absolute inset-0 flex items-center justify-center bg-[#0A0A0A]">
              <div className="flex flex-col items-center">
                <div className="w-12 h-12 border-2 border-[#C8A96B] border-t-transparent rounded-full animate-spin mb-4" />
                <span className="text-xs text-white/60 tracking-widest uppercase">{t.three_engine}</span>
              </div>
            </div>
          }>
            <Canvas camera={{ position: [0, 0, 5], fov: 50 }}>
              <color attach="background" args={[theme === 'dark' ? '#111111' : '#F5F3ED']} />
              <ambientLight intensity={theme === 'dark' ? 0.6 : 0.8} />
              <directionalLight position={[10, 10, 5]} intensity={1.5} castShadow />
              <pointLight position={[-10, -10, -5]} intensity={0.5} />
              <pointLight position={[0, 5, 0]} intensity={1.0} color="#C8A96B" />
              
              <AbstractHotelModel />
              
              {theme === 'dark' && (
                <Stars radius={100} depth={50} count={1000} factor={4} saturation={0.5} fade speed={1} />
              )}
              
              <OrbitControls 
                enableZoom={true} 
                enablePan={false}
                minDistance={3}
                maxDistance={8}
                maxPolarAngle={Math.PI / 2 + 0.1}
                minPolarAngle={Math.PI / 4}
              />
            </Canvas>
          </Suspense>
        </div>

      </div>
    </section>
  )
}
