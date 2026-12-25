import { useState } from 'react'
import LoginPage from './pages/LoginPage'
import Dashboard from './pages/Dashboard'
import type { User } from './services/auth'

interface Session {
  user: User
  token: string
}

export default function App() {
  const [session, setSession] = useState<Session | null>(null)

  if (!session) {
    return (
      <LoginPage
        onLogin={(user, token) => setSession({ user, token })}
      />
    )
  }

  return (
    <Dashboard
      user={session.user}
      token={session.token}
      onLogout={() => setSession(null)}
    />
  )
}
