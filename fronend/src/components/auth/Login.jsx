import { useState } from 'react';
import axios from 'axios';
import { useNavigate, Link } from 'react-router-dom';
import './Login.css';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post('/api/auth/login/', { email, password });
      // On success, redirect to feed
      localStorage.setItem('isAuthenticated', 'true');
      if (response.data?.profile) {
        localStorage.setItem('authProfile', JSON.stringify(response.data.profile));
      }
      navigate('/feed');
      // Trigger a re-render in Navbar by updating a custom event or context
      window.dispatchEvent(new Event('auth-change'));
    } catch (err) {
      setError('Invalid email or password.');
    }
  };

  return (
    <div className="login-page">
      <div className="glass-panel login-card">
        <h2 className="login-card__title">Welcome Back</h2>
        {error && <div className="login-card__error">{error}</div>}
        <form onSubmit={handleLogin} className="login-form">
          <input
            type="email"
            placeholder="Email"
            className="ts-input"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <input
            type="password"
            placeholder="Password"
            className="ts-input"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          <button type="submit" className="ts-btn ts-btn-primary login-form__submit">
            Login
          </button>
        </form>
        <div className="login-card__footer">
          Don't have an account? <Link to="/register" className="login-card__link">Register</Link>
        </div>
      </div>
    </div>
  );
}
