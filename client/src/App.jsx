import { Link, Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './auth.jsx'
import Submit from './pages/Submit.jsx'
import Track from './pages/Track.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Login from './pages/Login.jsx'
import Officer from './pages/Officer.jsx'
import MyReports from './pages/MyReports.jsx'

function Staff({ children }) {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" />
  if (user.role === 'citizen') return <p className="card">Officers only.</p>
  return children
}

export default function App() {
  const { user, logout } = useAuth()
  return (
    <>
      <header>
        <Link to="/" className="brand">Speak Up</Link>
        <nav>
          <Link to="/">Report</Link>
          <Link to="/track">Track</Link>
          <Link to="/dashboard">Dashboard</Link>
          {user && <Link to="/mine">My reports</Link>}
          {user && user.role !== 'citizen' && <Link to="/officer">Officer queue</Link>}
          {user ? <button onClick={logout}>Log out ({user.name})</button> : <Link to="/login">Log in</Link>}
        </nav>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Submit />} />
          <Route path="/track" element={<Track />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/login" element={<Login />} />
          <Route path="/mine" element={user ? <MyReports /> : <Navigate to="/login" />} />
          <Route path="/officer" element={<Staff><Officer /></Staff>} />
        </Routes>
      </main>
      <footer>Supporting SDG 16: Peace, Justice and Strong Institutions</footer>
    </>
  )
}
