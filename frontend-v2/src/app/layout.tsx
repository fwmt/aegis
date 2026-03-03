import type { Metadata } from 'next'
import { Providers } from '@/components/Providers'
import { Navigation } from '@/components/Navigation'
import { AuthGate } from '@/components/AuthGate'
import './globals.css'

export const metadata: Metadata = {
  title: 'Aegis OS | Decision Cockpit',
  description: 'Institutional Decision & Capability Management',
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  // Enforcing premium deep dark mode by default on the html tag
  return (
    <html lang="en" className="dark">
      <body className="antialiased min-h-screen bg-background text-foreground selection:bg-primary/30 flex flex-col relative overflow-x-hidden">
        {/* Atmospheric Layers */}
        <div className="scanline" />
        <div className="fixed inset-0 grid-atmosphere pointer-events-none z-0" />

        <Providers>
          <AuthGate>
            <Navigation />
            <main className="flex-1 relative z-10 p-6 md:p-8 lg:p-10 container mx-auto max-w-7xl">
              {children}
            </main>
          </AuthGate>
        </Providers>
      </body>
    </html>
  )
}
