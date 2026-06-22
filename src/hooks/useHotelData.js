import { useState, useEffect } from 'react'

const BACKEND_URL = 'http://localhost:8000'

const MOCK_ROOMS = [
  {
    "Room Number": "101",
    "Room Type": "Deluxe Suite",
    "Price": 150,
    "Status": "Available",
    "Description": "Luxurious suite with king size bed, ocean view, private balcony, and minibar.",
    "Image URL": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&q=80"
  },
  {
    "Room Number": "102",
    "Room Type": "Premium Suite",
    "Price": 250,
    "Status": "Available",
    "Description": "Elegant premium suite featuring panoramic floor-to-ceiling windows, smart automation, and jacuzzi.",
    "Image URL": "https://images.unsplash.com/photo-1566665797739-1674de7a421a?auto=format&fit=crop&w=800&q=80"
  },
  {
    "Room Number": "201",
    "Room Type": "Presidential Penthouse",
    "Price": 500,
    "Status": "Available",
    "Description": "Ultimate luxury penthouse with private infinity pool, butler service, chef kitchen, and private elevator.",
    "Image URL": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80"
  }
]

const MOCK_STATS = {
  available_rooms: 3,
  total_rooms: 5,
  bookings_count: 12,
  guests_count: 24
}

export function useHotelData() {
  const [rooms, setRooms] = useState(MOCK_ROOMS)
  const [stats, setStats] = useState(MOCK_STATS)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let isMounted = true

    const fetchData = async () => {
      try {
        setLoading(true)
        // Fetch rooms
        const roomsRes = await fetch(`${BACKEND_URL}/api/rooms`)
        if (!roomsRes.ok) throw new Error('Failed to fetch rooms')
        const roomsData = await roomsRes.json()

        // Fetch stats
        const statsRes = await fetch(`${BACKEND_URL}/api/stats`)
        if (!statsRes.ok) throw new Error('Failed to fetch stats')
        const statsData = await statsRes.json()

        if (isMounted) {
          setRooms(roomsData.length > 0 ? roomsData : MOCK_ROOMS)
          setStats(statsData)
          setError(null)
        }
      } catch (err) {
        console.warn('FastAPI backend not reachable, using localized mock fallback data:', err.message)
        if (isMounted) {
          // Fall back to mocks
          setRooms(MOCK_ROOMS)
          setStats(MOCK_STATS)
          setError(err.message)
        }
      } finally {
        if (isMounted) {
          setLoading(false)
        }
      }
    }

    fetchData()
    // Poll every 10 seconds for real-time room status updates
    const interval = setInterval(fetchData, 10000)

    return () => {
      isMounted = false
      clearInterval(interval)
    }
  }, [])

  return { rooms, stats, loading, error }
}
