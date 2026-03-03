'use client'

import { AlertTriangle } from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { useQuery } from "@tanstack/react-query"
import { apiClient } from "@/lib/api"
import { useState, useEffect } from "react"
import { motion } from "framer-motion"

export function Navigation() {
    const pathname = usePathname()

    const { data, isLoading } = useQuery({
        queryKey: ['systemMode'],
        queryFn: apiClient.getSystemMode,
        refetchInterval: 5000,
        staleTime: 4000,
        refetchOnWindowFocus: false
    })

    const systemMode = data ?? 'UNKNOWN'
    const isSafeMode = systemMode === 'SAFE_MODE'

    const [isDevMode, setIsDevMode] = useState(false)

    useEffect(() => {
        setIsDevMode(process.env.NODE_ENV === 'development')
    }, [])

    const navLinkClass = (path: string) =>
        `transition-all duration-300 pb-1 border-b-[1px] ${pathname === path
            ? 'text-cyan-400 border-cyan-500 text-glow-cyan'
            : 'text-zinc-500 border-transparent hover:text-zinc-300'
        }`

    return (
        <div className="flex flex-col w-full shrink-0">
            {isDevMode && (
                <div className="bg-cyan-500/10 text-cyan-500/80 px-4 py-1 flex items-center justify-center text-[9px] font-black tracking-[0.2em] z-[60] border-b border-cyan-500/20 uppercase">
                    Institutional Dev Environment // Aegis OS
                </div>
            )}

            {isSafeMode && (
                <div className="bg-rose-500 text-white px-4 py-2 flex items-center justify-center gap-2 text-sm font-black uppercase tracking-[0.2em] relative z-[70] animate-pulse">
                    <AlertTriangle className="w-5 h-5 text-white" />
                    <span>System Critical: SAFE_MODE Active // Execution Suspended</span>
                </div>
            )}

            <motion.header
                initial={{ y: -64, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ duration: 0.8, ease: "circOut" }}
                className="sticky top-0 z-50 w-full border-b border-white/5 bg-background/80 backdrop-blur-xl"
            >
                <div className="container mx-auto max-w-7xl flex h-16 items-center px-6 md:px-8">
                    {/* Brand */}
                    <div className="flex items-center gap-4 mr-12">
                        <div className="w-6 h-6 bg-gradient-to-br from-cyan-500 to-emerald-500 rounded-sm rotate-45 flex-shrink-0 shadow-[0_0_15px_rgba(34,211,238,0.3)]" />
                        <div className="flex flex-col">
                            <span className="text-sm font-black tracking-tighter text-white uppercase italic">
                                AEGIS OS
                            </span>
                            <span className="text-[9px] font-bold text-zinc-500 tracking-[0.2em] -mt-1 uppercase">
                                Institutional Cockpit
                            </span>
                        </div>
                    </div>

                    {/* Navigation */}
                    <nav className="flex items-center space-x-8 text-[10px] font-black uppercase tracking-[0.3em]">
                        <Link href="/" className={navLinkClass("/")}>
                            Roadmap
                        </Link>
                        <Link href="/create" className={navLinkClass("/create")}>
                            Drafting
                        </Link>
                        <Link href="/dashboards" className={navLinkClass("/dashboards")}>
                            Dashboards
                        </Link>
                        <Link href="/status" className={navLinkClass("/status")}>
                            Status
                        </Link>
                    </nav>

                    {/* Right side */}
                    <div className="flex flex-1 items-center justify-end space-x-8 text-right">
                        <div className="flex flex-col items-end">
                            <span className="text-[9px] font-black text-zinc-500 uppercase tracking-widest">
                                Operator Identity
                            </span>
                            <span className="text-[10px] font-black text-white uppercase tracking-widest leading-none">
                                Founder // L5
                            </span>
                        </div>

                        <div className="h-8 w-[1px] bg-white/5" />

                        <div className="flex items-center gap-3">
                            <span className="text-[9px] font-black text-zinc-500 uppercase tracking-[0.2em]">
                                State:
                            </span>

                            {isLoading ? (
                                <span className="text-[10px] text-zinc-600 animate-pulse font-black uppercase tracking-widest">
                                    Syncing
                                </span>
                            ) : (
                                <span
                                    className={`text-[10px] font-black uppercase tracking-[0.2em] flex items-center gap-2 ${isSafeMode ? 'text-rose-500' : 'text-emerald-400'
                                        }`}
                                >
                                    <span
                                        className={`w-1.5 h-1.5 rounded-full pulse-institutional ${isSafeMode
                                            ? 'bg-rose-500 shadow-[0_0_10px_rgba(244,63,94,0.5)]'
                                            : 'bg-emerald-500 shadow-[0_0_10px_rgba(52,211,153,0.5)]'
                                            }`}
                                    />
                                    {systemMode}
                                </span>
                            )}
                        </div>
                    </div>
                </div>
            </motion.header>
        </div>
    )
}