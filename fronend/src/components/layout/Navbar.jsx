/**
 * Top navigation bar component with glassmorphism design.
 */

import { useState, useEffect, useMemo, useRef } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import axios from 'axios';
import './Navbar.css';

export default function Navbar() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [isAuthenticated, setIsAuthenticated] = useState(localStorage.getItem('isAuthenticated') === 'true');
  const [profile, setProfile] = useState(() => {
    const raw = localStorage.getItem('authProfile');
    return raw ? JSON.parse(raw) : null;
  });
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  const profileMenuRef = useRef(null);
  const navigate = useNavigate();

  const avatarLabel = useMemo(() => {
    if (profile?.username) {
      return profile.username[0]?.toUpperCase();
    }
    return 'U';
  }, [profile]);

  useEffect(() => {
    const handleAuthChange = () => {
      setIsAuthenticated(localStorage.getItem('isAuthenticated') === 'true');
      const raw = localStorage.getItem('authProfile');
      setProfile(raw ? JSON.parse(raw) : null);
    };
    window.addEventListener('auth-change', handleAuthChange);
    return () => window.removeEventListener('auth-change', handleAuthChange);
  }, []);

  useEffect(() => {
    const handleDocumentClick = (event) => {
      if (!profileMenuRef.current) {
        return;
      }
      if (!profileMenuRef.current.contains(event.target)) {
        setIsProfileOpen(false);
      }
    };

    document.addEventListener('mousedown', handleDocumentClick);
    return () => document.removeEventListener('mousedown', handleDocumentClick);
  }, []);

  const handleLogout = async () => {
    try {
      await axios.post('/api/auth/logout/');
    } catch (error) {
      console.error('Logout failed:', error);
    } finally {
      localStorage.removeItem('isAuthenticated');
      localStorage.removeItem('authProfile');
      setIsAuthenticated(false);
      setProfile(null);
      setIsProfileOpen(false);
      navigate('/');
    }
  };

  const closeMobileMenu = () => setIsMenuOpen(false);

  return (
    <nav className="ts-navbar">
      <div className="navbar-inner">
        {/* Brand */}
        <NavLink
          to="/"
          className="ts-navbar-brand"
        >
          <i className="bi bi-globe-americas navbar-brand-icon"></i>
          <span>Tourist Social</span>
        </NavLink>

        <div className="navbar-right">
          {/* Navigation Links */}
          <div className={`navbar-nav ${isMenuOpen ? 'open' : ''}`}>
          <NavLink
            to="/"
            end
            className={({ isActive }) =>
              `ts-nav-link ${isActive ? 'active' : ''}`
            }
            onClick={closeMobileMenu}
          >
            <i className="bi bi-house"></i>
            <span>Home</span>
          </NavLink>

          <NavLink
            to="/feed"
            className={({ isActive }) =>
              `ts-nav-link ${isActive ? 'active' : ''}`
            }
            onClick={closeMobileMenu}
          >
            <i className="bi bi-card-text"></i>
            <span>Feed</span>
          </NavLink>

          <NavLink
            to="/explore"
            className={({ isActive }) =>
              `ts-nav-link ${isActive ? 'active' : ''}`
            }
            onClick={closeMobileMenu}
          >
            <i className="bi bi-compass"></i>
            <span>Explore</span>
          </NavLink>

          <NavLink
            to="/chat"
            className={({ isActive }) =>
              `ts-nav-link ${isActive ? 'active' : ''}`
            }
            onClick={closeMobileMenu}
          >
            <i className="bi bi-chat-dots"></i>
            <span>Chat</span>
          </NavLink>

          {!isAuthenticated && (
            <NavLink
              to="/login"
              className={({ isActive }) =>
                `ts-nav-link ${isActive ? 'active' : ''}`
              }
              onClick={closeMobileMenu}
            >
              <i className="bi bi-person"></i>
              <span>Login</span>
            </NavLink>
          )}

          </div>

          <div className="navbar-actions">
            {isAuthenticated && (
              <div className="profile-menu" ref={profileMenuRef}>
                <button
                  type="button"
                  className="profile-menu__trigger"
                  onClick={() => setIsProfileOpen((prev) => !prev)}
                  aria-label="Open profile menu"
                >
                  {profile?.profile_picture ? (
                    <img
                      src={profile.profile_picture}
                      alt="Profile avatar"
                      className="profile-menu__avatar-image"
                    />
                  ) : (
                    <span>{avatarLabel}</span>
                  )}
                </button>

                <div className={`profile-menu__dropdown ${isProfileOpen ? 'open' : ''}`}>
                  <button
                    type="button"
                    className="profile-menu__item"
                    onClick={() => {
                      setIsProfileOpen(false);
                      setIsMenuOpen(false);
                      navigate('/profile/edit');
                    }}
                  >
                    Edit Profile
                  </button>
                  <button
                    type="button"
                    className="profile-menu__item profile-menu__item--logout"
                    onClick={handleLogout}
                  >
                    Logout
                  </button>
                </div>
              </div>
            )}

            <button
              className="navbar-toggle"
              onClick={() => setIsMenuOpen(!isMenuOpen)}
              aria-label="Toggle navigation"
            >
              <i className="bi bi-list"></i>
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
}
