import { useState } from 'react'
import { Routes, Route, useNavigate } from 'react-router-dom'
import Navbar from './components/layout/Navbar'
import PostFeed from './components/feed/PostFeed'
import CreatePost from './components/feed/CreatePost'
import Login from './components/auth/Login'
import Register from './components/auth/Register'
import MapGeo from './components/explore/MapGeo'
import EditProfile from './components/profile/EditProfile'
import './App.css'

function Home() {
  const navigate = useNavigate()

  return (
    <div className="app-home">
      <h1 className="app-home__title">
        Welcome to Tourist Social
      </h1>
      <p className="app-home__subtitle">
        Connect with travelers around the world in real-time.
      </p>
      <div className="app-home__actions">
        <button
          className="ts-btn ts-btn-primary app-home__primary-button"
          onClick={() => navigate('/login')}
        >
          Get Started
        </button>
      </div>
    </div>
  )
}

function FeedPage() {
  const [showCreate, setShowCreate] = useState(false)
  const [refreshKey, setRefreshKey] = useState(0)

  return (
    <div className="app-page">
      <div className="container-main app-page__container">
        <div className="app-page__header">
          <h2 className="app-page__title">Travel Feed</h2>
          <button
            className="ts-btn ts-btn-primary"
            onClick={() => setShowCreate(true)}
          >
            <i className="bi bi-plus-lg"></i>
            Post Experience
          </button>
        </div>

        <PostFeed refreshKey={refreshKey} />

        <CreatePost
          show={showCreate}
          onHide={() => setShowCreate(false)}
          onCreated={() => setRefreshKey(prev => prev + 1)}
        />
      </div>
    </div>
  )
}

function ExplorePage() {
  return (
    <div className="app-page">
      <div className="container-main app-page__container">
        <div className="glass-panel app-explore-panel">
          <p className="app-muted-copy">
            Discover nearby tourists and exciting travel destinations.
          </p>
          <MapGeo />
        </div>
      </div>
    </div>
  )
}

function ChatPage() {
  return (
    <div className="app-page">
      <div className="container-main app-page__container">
        <h2 className="app-page__title">Chat</h2>
        <div className="glass-panel app-chat-panel">
          <p className="app-muted-copy">
            Connect with other travelers and share your journey.
          </p>
        </div>
      </div>
    </div>
  )
}

function EditProfilePage() {
  return (
    <div className="app-page">
      <div className="container-main app-page__container">
        <h2 className="app-page__title">Edit Profile</h2>
        <EditProfile />
      </div>
    </div>
  )
}

function App() {
  return (
    <>
      <Navbar />
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/feed" element={<FeedPage />} />
          <Route path="/explore" element={<ExplorePage />} />
          <Route path="/chat" element={<ChatPage />} />
          <Route path="/profile/edit" element={<EditProfilePage />} />
        </Routes>
      </main>
    </>
  )
}

export default App
