import { useState } from 'react';
import axios from 'axios';
import './App.css';
import Profile from './Profile';
import Notes from './Notes'; // Переконайтеся, що файл Notes.jsx існує в тій же папці

function App() {
  // --- Стан Авторизації ---
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [userToken, setUserToken] = useState(null);
  const [error, setError] = useState('');

  // --- Стан Навігації (Нове) ---
  // 'profile' - показуємо профіль, 'notes' - показуємо нотатки
  const [currentView, setCurrentView] = useState('profile'); 

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    
    try {
      const response = await axios.post('http://127.0.0.1:8000/login', {
        username: username,
        password: password
      });
      // Успішний вхід
      setUserToken(response.data.token);
      setCurrentView('profile'); // При вході відразу показуємо профіль
    } catch (err) {
      setError('Помилка входу: Невірний логін або пароль');
    }
  };

  const handleLogout = () => {
    setUserToken(null);
    setUsername('');
    setPassword('');
    setCurrentView('profile');
  };

  // --- ГОЛОВНЕ ВІКНО (ПІСЛЯ ВХОДУ) ---
  if (userToken) {
      return (
        <div className="app-container">
            {/* Меню навігації */}
            <nav style={{ 
                padding: '15px', 
                backgroundColor: '#f4f4f4', 
                marginBottom: '20px', 
                display: 'flex', 
                justifyContent: 'center', 
                gap: '15px',
                borderBottom: '1px solid #ddd'
            }}>
                <button 
                    onClick={() => setCurrentView('profile')}
                    style={{ 
                        padding: '10px 20px',
                        fontWeight: currentView === 'profile' ? 'bold' : 'normal',
                        backgroundColor: currentView === 'profile' ? '#e0e0e0' : 'white',
                        border: '1px solid #ccc',
                        cursor: 'pointer'
                    }}
                >
                    👤 Профіль
                </button>

                <button 
                    onClick={() => setCurrentView('notes')}
                    style={{ 
                        padding: '10px 20px',
                        fontWeight: currentView === 'notes' ? 'bold' : 'normal',
                        backgroundColor: currentView === 'notes' ? '#e0e0e0' : 'white',
                        border: '1px solid #ccc',
                        cursor: 'pointer'
                    }}
                >
                    📝 Мої Нотатки
                </button>

                <button 
                    onClick={handleLogout}
                    style={{ 
                        padding: '10px 20px', 
                        backgroundColor: '#ff4d4f', 
                        color: 'white', 
                        border: 'none', 
                        marginLeft: '20px',
                        cursor: 'pointer'
                    }}
                >
                    Вийти
                </button>
            </nav>

            {/* Вміст сторінки залежно від вибору в меню */}
            <div style={{ padding: '0 20px' }}>
                {currentView === 'profile' && <Profile token={userToken} onLogout={handleLogout} />}
                {currentView === 'notes' && <Notes token={userToken} />}
            </div>
        </div>
      );
  }

  // --- ФОРМА ВХОДУ (ЯКЩО НЕМАЄ ТОКЕНА) ---
  return (
    <div style={{ maxWidth: '400px', margin: '5rem auto', textAlign: 'center', fontFamily: 'Arial' }}>
      <h2>Вхід до системи</h2>
      <form onSubmit={handleLogin} style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
        <input 
          type="text" 
          placeholder="Логін (наприклад: testuser)" 
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          style={{ padding: '10px', fontSize: '16px' }}
        />
        <input 
          type="password" 
          placeholder="Пароль (наприклад: fakehash)" 
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          style={{ padding: '10px', fontSize: '16px' }}
        />
        <button type="submit" style={{ padding: '10px', fontSize: '16px', backgroundColor: '#007bff', color: 'white', border: 'none', cursor: 'pointer' }}>
            Увійти
        </button>
      </form>
      
      {error && (
        <p style={{ color: 'red', marginTop: '10px', fontWeight: 'bold' }}>{error}</p>
      )}
      
      <p style={{ marginTop: '20px', color: '#666', fontSize: '12px' }}>
        (Для тесту використовуйте логін: <b>testuser</b>, пароль: <b>fakehash</b>)
      </p>
    </div>
  );
}

export default App;