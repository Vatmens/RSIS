import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, Navigate, useLocation } from 'react-router-dom';
import axios from 'axios';
import './App.css';

// Компоненти
import Profile from './Profile';
import Notes from './Notes';
import AdminPanel from './pages/AdminPanel'; // Створіть цей файл (код був вище)

// API функції (переконайтесь, що вони експортуються з api.js)
import { login } from './api';

function App() {
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [user, setUser] = useState(JSON.parse(localStorage.getItem('user')));
  const [loading, setLoading] = useState(false);

  // --- ЛОГІКА АВТОРИЗАЦІЇ ---

  const handleLogin = async (username, password) => {
    try {
      setLoading(true);
      // Припускаємо, що api.login тепер повертає { token, user }
      // Вам треба оновити backend login endpoint, щоб він повертав роль юзера
      // АБО зробити запит за профілем відразу після входу.
      
      const response = await axios.post('http://127.0.0.1:8000/login', { username, password });
      const newToken = response.data.token;
      
      // Отримуємо дані профілю, щоб знати роль (Admin чи User)
      const profileResponse = await axios.get('http://127.0.0.1:8000/profile/me', {
          headers: { Authorization: `Bearer ${newToken}` }
      });
      const userData = profileResponse.data;

      if (!userData.is_active) {
          alert("Account is blocked!");
          setLoading(false);
          return;
      }

      setToken(newToken);
      setUser(userData);
      
      // Зберігаємо в LocalStorage, щоб не злітало при F5
      localStorage.setItem('token', newToken);
      localStorage.setItem('user', JSON.stringify(userData));
      
      setLoading(false);
    } catch (err) {
      setLoading(false);
      alert('Login failed');
    }
  };

  const handleLogout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('token');
    localStorage.removeItem('user');
  };

  // --- ЗАХИЩЕНІ МАРШРУТИ ---
  
  const ProtectedRoute = ({ children, allowedRoles }) => {
    if (!token) return <Navigate to="/login" replace />;
    if (allowedRoles && !allowedRoles.includes(user?.role)) {
       return <div style={{padding: 20, color: 'red'}}>Access Denied. Admins only.</div>;
    }
    return children;
  };

  // --- UI ВХОДУ ---
  if (!token) {
    return <LoginScreen onLogin={handleLogin} loading={loading} />;
  }

  // --- ГОЛОВНИЙ UI (З НАВІГАЦІЄЮ) ---
  return (
    <Router>
      <div className="app-container">
        {/* Верхнє меню */}
        <nav className="main-nav">
          <div className="nav-links">
            <Link to="/" className="nav-link">👤 Profile</Link>
            <Link to="/notes" className="nav-link">📝 Notes</Link>
            {user?.role === 'admin' && (
                <Link to="/admin" className="nav-link admin-link">🛡️ Admin Panel</Link>
            )}
          </div>
          
          <div className="user-info">
             <span>Hello, {user?.username} ({user?.role})</span>
             <button onClick={handleLogout} className="btn-logout">Logout</button>
          </div>
        </nav>

        {/* Контент сторінок */}
        <div className="content">
          <Routes>
            <Route path="/" element={<Profile token={token} />} />
            <Route path="/notes" element={<Notes token={token} />} />
            
            {/* Захищений роут для адміна */}
            <Route 
                path="/admin" 
                element={
                    <ProtectedRoute allowedRoles={['admin']}>
                        <AdminPanel token={token} />
                    </ProtectedRoute>
                } 
            />
            
            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
        </div>
      </div>
    </Router>
  );
}

// Окремий компонент для форми входу (щоб не засмічувати App)
function LoginScreen({ onLogin, loading }) {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');

    const handleSubmit = (e) => {
        e.preventDefault();
        onLogin(username, password);
    };

    return (
        <div className="login-wrapper">
            <div className="login-card">
                <h2>Welcome Back</h2>
                <form onSubmit={handleSubmit}>
                    <input 
                        placeholder="Username" 
                        value={username} 
                        onChange={e => setUsername(e.target.value)} 
                        disabled={loading}
                    />
                    <input 
                        type="password" 
                        placeholder="Password" 
                        value={password} 
                        onChange={e => setPassword(e.target.value)}
                        disabled={loading} 
                    />
                    <button type="submit" disabled={loading}>
                        {loading ? 'Signing in...' : 'Login'}
                    </button>
                </form>
                <div className="login-hint">
                    <p>Default Admin: <b>admin / admin123</b></p>
                    <p>Default User: <b>user / user123</b></p>
                </div>
            </div>
        </div>
    );
}

export default App;