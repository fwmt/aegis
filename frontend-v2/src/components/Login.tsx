'use client'

import { useState } from 'react'
import { useAuthStore } from '@/lib/store'
import { Shield, LogIn, AlertCircle } from 'lucide-react'

export function Login() {
    const login = useAuthStore(state => state.login)
    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')
    const [error, setError] = useState<string | null>(null)
    const [loading, setLoading] = useState(false)

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()
        setError(null)
        setLoading(true)

        try {
            await login(email, password)
        } catch (err: any) {
            setError(err.message || 'Authentication failed')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="flex items-center justify-center min-h-screen bg-background">
            <div className="w-full max-w-sm">
                <div className="flex items-center justify-center gap-2 mb-8 animate-in fade-in slide-in-from-bottom-2 duration-500">
                    <Shield className="w-8 h-8 text-primary" />
                    <span className="text-2xl font-black text-foreground tracking-tight">Aegis OS</span>
                </div>

                <div className="bg-card border-2 border-border/80 rounded-xl p-8 shadow-2xl animate-in fade-in duration-500 relative overflow-hidden">
                    <div className="absolute top-0 right-0 w-32 h-32 bg-primary/10 rounded-full blur-[40px] pointer-events-none -mr-16 -mt-16" />

                    <div className="mb-6 relative">
                        <h1 className="text-xl font-black text-foreground tracking-tight mb-1">Institutional Access</h1>
                        <p className="text-xs font-bold text-muted-foreground uppercase tracking-widest border-l-2 border-primary pl-2">
                            Verification of Foundational Identity
                        </p>
                    </div>

                    {error && (
                        <div className="bg-destructive/10 border-2 border-destructive/50 rounded-lg p-3 mb-6 flex items-start gap-2 animate-in fade-in">
                            <AlertCircle className="w-4 h-4 text-destructive mt-0.5 shrink-0" />
                            <p className="text-xs font-bold text-destructive">{error}</p>
                        </div>
                    )}

                    <form onSubmit={handleSubmit} className="space-y-4 relative">
                        <div>
                            <label className="text-xs font-black uppercase tracking-widest text-muted-foreground block mb-1">Identity (Email)</label>
                            <input
                                id="login-email"
                                type="email"
                                value={email}
                                onChange={e => setEmail(e.target.value)}
                                className="w-full bg-input border-2 border-border/50 rounded-lg px-4 py-2.5 text-sm font-medium text-foreground focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition-colors"
                                placeholder="founder@aegis.os"
                                required
                            />
                        </div>
                        <div>
                            <label className="text-xs font-black uppercase tracking-widest text-muted-foreground block mb-1">Passkey</label>
                            <input
                                id="login-password"
                                type="password"
                                value={password}
                                onChange={e => setPassword(e.target.value)}
                                className="w-full bg-input border-2 border-border/50 rounded-lg px-4 py-2.5 text-sm font-medium text-foreground focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition-colors"
                                placeholder="••••••••"
                                required
                            />
                        </div>
                        <button
                            id="login-submit"
                            type="submit"
                            disabled={loading}
                            className="w-full bg-primary text-primary-foreground rounded-lg px-4 py-3 text-sm font-black uppercase tracking-widest hover:brightness-110 transition-all disabled:opacity-50 flex items-center justify-center gap-2 mt-4 shadow-sm"
                        >
                            <LogIn className="w-4 h-4" />
                            {loading ? 'Verifying...' : 'Establish Domain Connection'}
                        </button>
                    </form>

                    <p className="text-[10px] font-mono font-bold text-muted-foreground mt-6 text-center bg-muted/50 py-1.5 rounded border border-border/50">
                        FOUNDATIONAL ACT PARAMETERS: [ founder@aegis.os / aegis2025 ]
                    </p>
                </div>

                <p className="text-[10px] font-bold text-muted-foreground mt-6 text-center uppercase tracking-widest opacity-60">
                    This login identifies you. It grants no authority.
                    <br />
                    All permissions are strictly institutional.
                </p>
            </div>
        </div>
    )
}
