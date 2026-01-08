import { useState } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [userToken, setUserToken] = useState(null)
  const [error, setError] = useState('')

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
    } catch (err) {
      // Обробка помилки (401 Unauthorized)
      setError('Помилка входу: Невірний логін або пароль');
    }
  }

  const handleLogout = () => {
    setUserToken(null);
    setUsername('');
    setPassword('');
  }

  // Головне вікно (відображається після входу)
  if (userToken) {
    return (
      <div style={{ padding: '2rem' }}>
        <h1>Головне вікно "Remote Notebook"</h1>
        <p>Вітаємо, {username}!</p>
        <p>Ваш токен: {userToken}</p>
        <button onClick={handleLogout}>Вийти</button>
      </div>
    )
  }

  // Форма входу
  return (
    <div style={{ maxWidth: '400px', margin: '2rem auto', textAlign: 'center' }}>
      <h2>Вхід до системи</h2>
      <form onSubmit={handleLogin} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
        <input 
          type="text" 
          placeholder="Логін " 
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />
        <input 
          type="password" 
          placeholder="Пароль" 
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <button type="submit">Увійти</button>
      </form>
      
      {error && (
        <p style={{ color: 'red', marginTop: '10px' }}>{error}</p>
      )}
    </div>
  )
}

export default App