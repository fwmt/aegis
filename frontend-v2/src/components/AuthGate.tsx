'use client'

import { useState, useEffect } from 'react'
import { useAuthStore } from '@/lib/store'
import { Login } from '@/components/Login'

export function AuthGate({ children }: { children: React.ReactNode }) {
    const isAuthenticated = useAuthStore(state => state.isAuthenticated)
    const [mounted, setMounted] = useState(false)

    // Prevent hydration mismatch by waiting for client to mount
    useEffect(() => {
        setMounted(true)
    }, [])

    if (!mounted) {
        // Return nothing or a spinner while Zustand hydrates from localStorage
        return <div className="min-h-screen bg-background" />
    }

    if (!isAuthenticated) {
        return <Login />
    }

    return <>{children}</>
}
