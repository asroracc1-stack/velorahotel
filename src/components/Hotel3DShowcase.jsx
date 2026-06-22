import React, { Suspense, useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Stars } from '@react-three/drei'
import * as THREE from 'three'

// Procedural 3D Luxury Hotel Building Model
function HotelBuilding({ theme }) {
  const buildingRef = useRef()

  // Auto rotate the hotel model slowly
  useFrame((state) => {
    if (buildingRef.current) {
      buildingRef.current.rotation.y = state.clock.getElapsedTime() * 0.12
    }
  })

  const mainTowerFloors = 9
  const mainTowerColumns = 4
  const sideTowerFloors = 6
  const sideTowerColumns = 3

  // Adjust material colors based on theme for maximum contrast and realism
  const wallColor = theme === 'dark' ? '#1F1F1F' : '#E0E0E0'
  const sideWallColor = theme === 'dark' ? '#1A1A1A' : '#D5D5D5'
  const platformColor = theme === 'dark' ? '#1A1A1A' : '#ECEAE4'
  const glassColor = theme === 'dark' ? '#0B2B4C' : '#3A75B4'

  return (
    <group ref={buildingRef} position={[0, -1.2, 0]}>
      {/* 1. Base Platform (Lobby Ground) */}
      <mesh position={[0, 0.1, 0]} receiveShadow>
        <boxGeometry args={[4.2, 0.2, 3.2]} />
        <meshStandardMaterial color={platformColor} roughness={0.6} metalness={0.7} />
      </mesh>
      
      {/* Platform Gold Border Rim */}
      <mesh position={[0, 0.21, 0]}>
        <boxGeometry args={[4.25, 0.03, 3.25]} />
        <meshStandardMaterial color="#C8A96B" roughness={0.1} metalness={0.9} />
      </mesh>

      {/* 2. Grand Entrance Canopy & Lobby Columns */}
      <group position={[-0.8, 0.2, 1.2]}>
        {/* Columns */}
        {[-0.8, 0.8].map((x, i) => (
          <mesh key={i} position={[x, 0.3, 0.1]}>
            <cylinderGeometry args={[0.04, 0.04, 0.6, 8]} />
            <meshStandardMaterial color="#C8A96B" roughness={0.1} metalness={0.9} />
          </mesh>
        ))}
        {/* Canopy Roof */}
        <mesh position={[0, 0.6, 0.2]}>
          <boxGeometry args={[1.8, 0.05, 0.8]} />
          <meshStandardMaterial color={theme === 'dark' ? '#111111' : '#F5F5F5'} roughness={0.3} metalness={0.8} />
        </mesh>
        {/* Canopy Gold Trim */}
        <mesh position={[0, 0.63, 0.2]}>
          <boxGeometry args={[1.82, 0.02, 0.82]} />
          <meshStandardMaterial color="#C8A96B" roughness={0.1} metalness={0.9} />
        </mesh>
      </group>

      {/* 3. Main Central Tower */}
      <group position={[-0.6, 1.9, 0]}>
        {/* Core Concrete Structure */}
        <mesh castShadow receiveShadow>
          <boxGeometry args={[2.0, 3.4, 1.8]} />
          <meshStandardMaterial color={wallColor} roughness={0.5} metalness={0.5} />
        </mesh>

        {/* Outer Glass Facade Wrap */}
        <mesh scale={[1.02, 1.001, 1.02]}>
          <boxGeometry args={[2.0, 3.38, 1.8]} />
          <meshStandardMaterial 
            color={glassColor} 
            transparent 
            opacity={theme === 'dark' ? 0.4 : 0.55} 
            roughness={0.05} 
            metalness={0.95} 
          />
        </mesh>

        {/* Vertical Gold Structural Lines */}
        {[-1.01, 1.01].map((x, i) => (
          <mesh key={i} position={[x, 0, 0]}>
            <boxGeometry args={[0.04, 3.4, 1.82]} />
            <meshStandardMaterial color="#C8A96B" roughness={0.15} metalness={0.9} />
          </mesh>
        ))}

        {/* Horizontal Gold Floor Dividers */}
        {Array.from({ length: mainTowerFloors }).map((_, f) => (
          <mesh key={f} position={[0, -1.7 + (f * 0.38), 0]}>
            <boxGeometry args={[2.05, 0.03, 1.85]} />
            <meshStandardMaterial color="#C8A96B" roughness={0.15} metalness={0.9} />
          </mesh>
        ))}

        {/* Main Tower Window Lights */}
        {Array.from({ length: mainTowerFloors }).map((_, f) => {
          const yPos = -1.52 + (f * 0.38)
          return (
            <group key={f}>
              {/* Front Facade Windows */}
              {Array.from({ length: mainTowerColumns }).map((_, col) => {
                const xPos = -0.7 + (col * 0.46)
                const isLit = (f + col) % 3 !== 0
                return (
                  <mesh key={col} position={[xPos, yPos, 0.91]}>
                    <planeGeometry args={[0.3, 0.22]} />
                    <meshStandardMaterial 
                      color={isLit ? "#FFE082" : "#222222"} 
                      emissive={isLit ? "#FFC107" : "#000000"} 
                      emissiveIntensity={isLit ? 1.8 : 0}
                      roughness={0.1}
                      metalness={0.9}
                    />
                  </mesh>
                )
              })}
              {/* Back Facade Windows */}
              {Array.from({ length: mainTowerColumns }).map((_, col) => {
                const xPos = -0.7 + (col * 0.46)
                const isLit = (f * col + 1) % 3 === 0
                return (
                  <mesh key={col} position={[xPos, yPos, -0.91]} rotation={[0, Math.PI, 0]}>
                    <planeGeometry args={[0.3, 0.22]} />
                    <meshStandardMaterial 
                      color={isLit ? "#FFE082" : "#222222"} 
                      emissive={isLit ? "#FFC107" : "#000000"} 
                      emissiveIntensity={isLit ? 1.8 : 0}
                      roughness={0.1}
                      metalness={0.9}
                    />
                  </mesh>
                )
              })}
            </group>
          )
        })}

        {/* Main Spire */}
        <group position={[0, 1.7, 0]}>
          <mesh rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[0.5, 0.03, 8, 32]} />
            <meshStandardMaterial color="#C8A96B" roughness={0.1} metalness={0.9} />
          </mesh>
          <mesh position={[0, 0.4, 0]}>
            <cylinderGeometry args={[0.01, 0.03, 0.8, 8]} />
            <meshStandardMaterial color="#C8A96B" roughness={0.1} metalness={0.9} />
          </mesh>
          <mesh position={[0, 0.8, 0]}>
            <sphereGeometry args={[0.04, 8, 8]} />
            <meshBasicMaterial color="#FFC107" />
          </mesh>
        </group>
      </group>

      {/* 4. Side Tower */}
      <group position={[0.8, 1.3, 0.1]}>
        <mesh castShadow receiveShadow>
          <boxGeometry args={[1.0, 2.2, 1.6]} />
          <meshStandardMaterial color={sideWallColor} roughness={0.5} metalness={0.6} />
        </mesh>

        <mesh scale={[1.02, 1.001, 1.02]}>
          <boxGeometry args={[1.0, 2.18, 1.6]} />
          <meshStandardMaterial 
            color={glassColor} 
            transparent 
            opacity={theme === 'dark' ? 0.4 : 0.55} 
            roughness={0.05} 
            metalness={0.95} 
          />
        </mesh>

        {/* Gold Trim Lines */}
        {[-0.51, 0.51].map((x, i) => (
          <mesh key={i} position={[x, 0, 0]}>
            <boxGeometry args={[0.02, 2.2, 1.62]} />
            <meshStandardMaterial color="#C8A96B" roughness={0.15} metalness={0.9} />
          </mesh>
        ))}

        {/* Floor Dividers */}
        {Array.from({ length: sideTowerFloors }).map((_, f) => (
          <mesh key={f} position={[0, -1.1 + (f * 0.36), 0]}>
            <boxGeometry args={[1.05, 0.02, 1.65]} />
            <meshStandardMaterial color="#C8A96B" roughness={0.15} metalness={0.9} />
          </mesh>
        ))}

        {/* Side Tower Windows */}
        {Array.from({ length: sideTowerFloors }).map((_, f) => {
          const yPos = -0.92 + (f * 0.36)
          return (
            <group key={f}>
              {Array.from({ length: sideTowerColumns }).map((_, col) => {
                const xPos = -0.3 + (col * 0.3)
                const isLit = (f + col * 2) % 3 === 0
                return (
                  <mesh key={col} position={[xPos, yPos, 0.81]}>
                    <planeGeometry args={[0.2, 0.2]} />
                    <meshStandardMaterial 
                      color={isLit ? "#FFE082" : "#222222"} 
                      emissive={isLit ? "#FFC107" : "#000000"} 
                      emissiveIntensity={isLit ? 1.8 : 0}
                      roughness={0.1}
                      metalness={0.9}
                    />
                  </mesh>
                )
              })}
            </group>
          )
        })}

        {/* 5. Rooftop Pool */}
        <group position={[0, 1.1, 0]}>
          <mesh position={[0, 0.01, 0]} rotation={[-Math.PI / 2, 0, 0]}>
            <planeGeometry args={[0.8, 1.4]} />
            <meshStandardMaterial 
              color="#00BCD4" 
              emissive="#00BCD4" 
              emissiveIntensity={1.5} 
              transparent 
              opacity={0.7} 
            />
          </mesh>
          <mesh position={[0, 0.1, 0]}>
            <boxGeometry args={[0.9, 0.2, 1.5]} fill="none" />
            <meshStandardMaterial color="#C8A96B" roughness={0.1} metalness={0.9} wireframe />
          </mesh>
        </group>
      </group>

      {/* 6. Landscape Detail */}
      <group position={[0, 0.2, 0]}>
        {/* Tree 1 */}
        <group position={[1.4, 0, 1.1]}>
          <mesh position={[0, 0.15, 0]}>
            <cylinderGeometry args={[0.02, 0.02, 0.3, 8]} />
            <meshStandardMaterial color="#4E3629" />
          </mesh>
          <mesh position={[0, 0.4, 0]}>
            <coneGeometry args={[0.18, 0.4, 8]} />
            <meshStandardMaterial color="#C8A96B" roughness={0.3} metalness={0.8} />
          </mesh>
        </group>
        {/* Tree 2 */}
        <group position={[-1.5, 0, 1.2]}>
          <mesh position={[0, 0.15, 0]}>
            <cylinderGeometry args={[0.02, 0.02, 0.3, 8]} />
            <meshStandardMaterial color="#4E3629" />
          </mesh>
          <mesh position={[0, 0.4, 0]}>
            <coneGeometry args={[0.2, 0.45, 8]} />
            <meshStandardMaterial color="#C8A96B" roughness={0.3} metalness={0.8} />
          </mesh>
        </group>
      </group>
    </group>
  )
}

export default function Hotel3DShowcase({ lang, theme, t }) {
  const bgClass = theme === 'dark' 
    ? 'bg-[#0A0A0A] text-white border-b border-[#C8A96B]/15' 
    : 'bg-[#FAF9F6] text-[#111111] border-b border-[#C8A96B]/25'

  const textMutedClass = theme === 'dark' ? 'text-white/60' : 'text-black/60'
  
  const canvasWrapperClass = theme === 'dark'
    ? 'bg-[#111111]/40 border-[#C8A96B]/20'
    : 'bg-white border-[#C8A96B]/25 shadow-md'

  const borderLightClass = theme === 'dark' ? 'border-white/10' : 'border-black/10'
  const labelMutedClass = theme === 'dark' ? 'text-white/40' : 'text-black/50'

  return (
    <section className={`relative w-full py-24 px-6 overflow-hidden transition-colors duration-500 ${bgClass}`}>
      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-16 items-center">
        
        {/* Left column: Text Details */}
        <div className="order-2 lg:order-1 flex flex-col justify-center">
          <span className="text-xs uppercase tracking-[0.4em] text-[#C8A96B] font-bold mb-4">
            {lang === 'uz' ? 'Premium 3D Arxitektura' : lang === 'ru' ? 'Премиум 3D Архитектура' : 'Premium 3D Architecture'}
          </span>
          <h2 className="text-3xl md:text-5xl font-serif tracking-wide mb-6 leading-tight">
            {lang === 'uz' ? 'HAShAMATLI BINO MAKETI' : lang === 'ru' ? 'МАКЕТ РОСКОШНОГО ЗДАНИЯ' : 'LUXURY BUILDING MODEL'}
          </h2>
          <p className={`font-light leading-relaxed mb-8 text-base ${textMutedClass}`}>
            {lang === 'uz' 
              ? 'Velora mehmonxonasining haqiqiy arxitekturasini interaktiv 3D formatda oʻrganing. Shisha fasad va oltin chiroqlar uygʻunligi bizning premium brendimiz timsolidir.' 
              : lang === 'ru' 
              ? 'Исследуйте реалистичную архитектуру отеля Velora в интерактивном 3D-формате. Стеклянный фасад и золотое освещение олицетворяют наш премиальный статус.' 
              : 'Explore the realistic architecture of Velora Hotel in interactive 3D. The harmony of glass facade and gold lighting represents our premium status.'}
          </p>
          
          <div className={`grid grid-cols-2 gap-6 border-t pt-8 ${borderLightClass}`}>
            <div>
              <span className="text-2xl font-serif text-[#C8A96B]">360° View</span>
              <p className={`text-xs mt-1 uppercase tracking-widest ${labelMutedClass}`}>
                {t.three_rotate || 'Drag to rotate building'}
              </p>
            </div>
            <div>
              <span className="text-2xl font-serif text-[#C8A96B]">Dynamic Zoom</span>
              <p className={`text-xs mt-1 uppercase tracking-widest ${labelMutedClass}`}>
                {t.three_zoom || 'Scroll to zoom in/out'}
              </p>
            </div>
          </div>
        </div>

        {/* Right column: 3D Canvas Box */}
        <div className={`order-1 lg:order-2 relative h-[450px] sm:h-[550px] w-full backdrop-blur-sm overflow-hidden transition-all duration-500 rounded-lg border ${canvasWrapperClass}`}>
          
          {/* Label top-left */}
          <div className={`absolute top-4 left-4 z-10 border border-[#C8A96B]/30 px-3 py-1.5 text-[10px] text-[#C8A96B] uppercase tracking-widest font-mono rounded ${
            theme === 'dark' ? 'bg-black/80' : 'bg-white/80'
          }`}>
            {t.three_render || 'Interactive 3D Render'}
          </div>

          <Canvas 
            camera={{ position: [0, 1.5, 5.5], fov: 45 }}
            shadows
          >
            {/* Background color based on theme */}
            <color attach="background" args={[theme === 'dark' ? '#0A0A0A' : '#FAF9F6']} />
            
            {/* Stars only visible in dark mode */}
            {theme === 'dark' && (
              <Stars radius={100} depth={50} count={1200} factor={4} saturation={0.5} fade speed={1.5} />
            )}
            
            {/* Adjust ambient light based on theme */}
            <ambientLight intensity={theme === 'dark' ? 0.4 : 0.8} />
            
            {/* Golden sunset light (cast shadows) */}
            <directionalLight 
              position={[5, 10, 5]} 
              intensity={theme === 'dark' ? 2.2 : 1.6} 
              color="#F3E5AB"
              castShadow 
              shadow-mapSize-width={1024} 
              shadow-mapSize-height={1024}
            />
            
            {/* Fill blue sky light */}
            <directionalLight 
              position={[-5, 5, -5]} 
              intensity={theme === 'dark' ? 1.2 : 0.8} 
              color={theme === 'dark' ? '#FFFFFF' : '#E3F2FD'} 
            />
            
            {/* Accent point light */}
            <pointLight 
              position={[0, 2, 0]} 
              intensity={theme === 'dark' ? 2.5 : 1.5} 
              distance={10} 
              color="#C8A96B" 
            />
            
            <Suspense fallback={null}>
              <HotelBuilding theme={theme} />
            </Suspense>
            
            <OrbitControls 
              enableZoom={true} 
              enablePan={false}
              minDistance={3}
              maxDistance={10}
              maxPolarAngle={Math.PI / 2 + 0.05}
              minPolarAngle={Math.PI / 6}
            />
          </Canvas>
        </div>

      </div>
    </section>
  )
}
