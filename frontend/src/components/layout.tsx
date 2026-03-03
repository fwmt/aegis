import type { ReactNode } from "react"
import { Shield, AlertTriangle, User as UserIcon, LogOut } from "lucide-react"
import { Link } from "react-router-dom"
import { useQuery } from "@tanstack/react-query"
import { apiClient } from "@/api/client"
import { useAuth } from "@/auth/AuthContext"

export function Layout({ children }: { children: ReactNode }) {
    const { data: systemMode, isLoading } = useQuery({
        queryKey: ['systemMode'],
        queryFn: apiClient.getSystemMode,
        refetchInterval: 5000
    })

    const { email, logout } = useAuth()
    const isSafeMode = systemMode === 'SAFE_MODE'
    const isDevMode = import.meta.env.VITE_AEGIS_ENV === 'dev'

    return (
        <div className="flex h-screen w-full bg-background flex-col font-sans">
            {isDevMode && (
                <div className="bg-slate-200 text-slate-600 px-4 py-1 flex items-center justify-center text-[10px] font-mono tracking-wider z-40 border-b border-slate-300">
                    DEV MODE — Non-production environment
                </div>
            )}

            {isSafeMode && (
                <div className="bg-destructive text-destructive-foreground px-4 py-2 flex items-center justify-center gap-2 text-sm font-bold uppercase tracking-widest relative z-50">
                    <AlertTriangle className="w-5 h-5" />
                    <span>System is in SAFE_MODE. Execution is suspended.</span>
                </div>
            )}

            <header className="flex items-center justify-between h-14 border-b border-border/50 px-6 shrink-0 text-sm font-medium bg-card">
                <Link to="/" className="flex items-center gap-2 hover:opacity-80 transition-opacity">
                    <Shield className={`w-4 h-4 ${isSafeMode ? 'text-destructive' : 'text-emerald-500'}`} />
                    <span className="font-semibold text-foreground tracking-wide">Aegis OS</span>
                    <span className="text-muted-foreground font-normal ml-2">/ institutional cockpit</span>
                </Link>

                <nav className="flex items-center gap-6">
                    <div className="flex flex-col items-end mr-4">
                        <span className="text-xs text-muted-foreground uppercase tracking-widest font-semibold flex items-center gap-1">
                            <UserIcon className="w-3 h-3" />
                            {email || 'Unknown'}
                        </span>
                    </div>

                    <Link to="/" className="text-muted-foreground hover:text-foreground transition-colors">Roadmap</Link>
                    <Link to="/create" className="text-muted-foreground hover:text-foreground transition-colors">Draft Possibility</Link>
                    <Link to="/dashboards" className="text-muted-foreground hover:text-foreground transition-colors">Dashboards</Link>
                    <Link to="/status" className="text-muted-foreground hover:text-foreground transition-colors">Status</Link>

                    <div className="flex items-center gap-2">
                        <span className="text-xs text-muted-foreground">State:</span>
                        {isLoading ? (
                            <span className="text-xs">LOADING</span>
                        ) : (
                            <span className={`text-xs font-bold ${isSafeMode ? 'text-destructive' : 'text-emerald-500'}`}>
                                {systemMode}
                            </span>
                        )}
                    </div>

                    <button onClick={logout} className="text-muted-foreground hover:text-foreground transition-colors flex items-center gap-1 text-xs" title="Sign out">
                        <LogOut className="w-3 h-3" />
                    </button>
                </nav>
            </header>

            <main className="flex-1 overflow-auto p-6 md:p-8 lg:p-10 container mx-auto max-w-7xl">
                {children}
            </main>
        </div>
    )
}
