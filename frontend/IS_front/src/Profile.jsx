import { useState, useEffect } from 'react';
import axios from 'axios';

function Profile({ token, onLogout }) {
  const userId = 1; // Hardcoded ID
  const [user, setUser] = useState(null); // Дані для перегляду
  const [isEditing, setIsEditing] = useState(false); // Режим редагування

  // Форма редагування
  const [formData, setFormData] = useState({
    nickname: '',
    first_name: '',
    last_name: '',
    date_of_birth: '',
    sex: false,
    status: 'Student'
  });
  
  const [photo, setPhoto] = useState(null);
  const [preview, setPreview] = useState(null);
  const [error, setError] = useState(''); // Загальна помилка
  const [fieldErrors, setFieldErrors] = useState({}); // Помилки конкретних полів

  // Завантаження даних профілю
  const fetchProfile = async () => {
    try {
      const res = await axios.get(`http://127.0.0.1:8000/profile/${userId}`);
      setUser(res.data);
      // Заповнюємо форму поточними даними (Крок 2)
      setFormData({
        nickname: res.data.nickname || '',
        first_name: res.data.first_name || '',
        last_name: res.data.last_name || '',
        date_of_birth: res.data.date_of_birth || '',
        sex: res.data.sex || false,
        status: res.data.status || 'Student'
      });
      if (res.data.photo_path) {
        setPreview(`http://127.0.0.1:8000/${res.data.photo_path}`);
      }
    } catch (err) {
      console.error("Не вдалося завантажити профіль");
    }
  };

  useEffect(() => {
    fetchProfile();
  }, []);

  // Обробка зміни полів
  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
    // Очищаємо помилку поля при вводі
    if (fieldErrors[name]) {
        setFieldErrors(prev => ({...prev, [name]: null}));
    }
  };

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
        setPhoto(file);
        // Попередній перегляд (клієнтський)
        setPreview(URL.createObjectURL(file));
        setFieldErrors(prev => ({...prev, photo: null}));
    }
  };

  // Крок 1: Ініціація редагування
  const handleEditClick = () => {
    setIsEditing(true);
    setError('');
    setFieldErrors({});
  };

  // Крок 3а: Скасування
  const handleCancel = () => {
    setIsEditing(false);
    // Скидаємо прев'ю на старе фото
    if (user.photo_path) {
        setPreview(`http://127.0.0.1:8000/${user.photo_path}`);
    } else {
        setPreview(null);
    }
    setPhoto(null);
    setError('');
    setFieldErrors({});
  };

  // Крок 3: Збереження (З ПОВНОЮ ВАЛІДАЦІЄЮ)
  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setFieldErrors({});

    // --- ПОЧАТОК ВАЛІДАЦІЇ ---
    const newErrors = {};
    let hasError = false;

    // 1. Валідація Нікнейму (Латиниця, цифри, підкреслення)
    const nicknameRegex = /^[a-zA-Z0-9_]+$/; 
    if (!formData.nickname.trim()) {
        newErrors.nickname = "Нікнейм обов'язковий";
        hasError = true;
    } else if (!nicknameRegex.test(formData.nickname)) {
        newErrors.nickname = "Недопустимі символи! (Тільки латиниця, цифри та _)";
        hasError = true;
    }

    // 2. Валідація Імені та Прізвища
    // Дозволяємо: Літери (укр/англ), пробіл, дефіс, апостроф. Ніяких цифр чи дужок.
    const nameRegex = /^[a-zA-Zа-яА-ЯіІїЇєЄґҐ\s\-']+$/;

    if (formData.first_name && !nameRegex.test(formData.first_name)) {
        newErrors.first_name = "Ім'я містить недопустимі символи (цифри або спецсимволи)";
        hasError = true;
    }

    if (formData.last_name && !nameRegex.test(formData.last_name)) {
        newErrors.last_name = "Прізвище містить недопустимі символи (цифри або спецсимволи)";
        hasError = true;
    }

    // 3. Валідація Дати (обов'язкове заповнення)
    if (!formData.date_of_birth) {
        newErrors.date_of_birth = "Введіть дату народження";
        hasError = true;
    }

    // Якщо є помилки - показуємо їх і стоп
    if (hasError) {
        setFieldErrors(newErrors);
        return;
    }
    // --- КІНЕЦЬ ВАЛІДАЦІЇ ---

    try {
        await axios.put(`http://127.0.0.1:8000/profile/${userId}`, formData);
        
        if (photo) {
            const data = new FormData();
            data.append('file', photo);
            await axios.post(`http://127.0.0.1:8000/profile/${userId}/avatar`, data);
        }

        alert("Профіль успішно збережено!");
        
        await fetchProfile();
        setIsEditing(false); 
        setPhoto(null);

    } catch (err) {
        const msg = err.response?.data?.detail || "Failed to save profile";
        
        if (msg === "Nickname is required") {
            setFieldErrors(prev => ({...prev, nickname: msg}));
        } else if (msg === "Maximum size: 1 MB" || msg === "Only image files are allowed") {
            setFieldErrors(prev => ({...prev, photo: msg}));
        } else {
            setError(Array.isArray(msg) ? "Помилка валідації даних" : msg);
        }
    }
  };

  if (!user) return <p>Завантаження...</p>;

  return (
    <div style={{ padding: '20px', maxWidth: '600px', margin: '0 auto', fontFamily: 'Arial' }}>
      
      {/* РЕЖИМ ПЕРЕГЛЯДУ (Dashboard) */}
      {!isEditing ? (
        <div className="view-mode">
            <h1>Мій профіль</h1>
            <div style={{display: 'flex', gap: '20px', alignItems: 'center', marginBottom: '20px'}}>
                {user.photo_path ? (
                    <img src={`http://127.0.0.1:8000/${user.photo_path}`} alt="Avatar" 
                         style={{width: 150, height: 150, borderRadius: '50%', objectFit: 'cover'}} />
                ) : (
                    <div style={{width: 150, height: 150, background: '#ccc', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>No Photo</div>
                )}
                <div>
                    <h2>{user.nickname || user.username}</h2>
                    <p><strong>Статус:</strong> {user.status}</p>
                    <p><strong>Ім'я:</strong> {user.first_name} {user.last_name}</p>
                    <p><strong>Дата народження:</strong> {user.date_of_birth}</p>
                    <p><strong>Стать:</strong> {user.sex ? 'Чоловіча' : 'Жіноча'}</p>
                </div>
            </div>
            <button onClick={handleEditClick} style={{padding: '10px 20px', fontSize: '16px'}}>Редагувати профіль</button>
            <button onClick={onLogout} style={{marginLeft: '10px', padding: '10px 20px'}}>Вийти</button>
        </div>
      ) : (
        /* РЕЖИМ РЕДАГУВАННЯ (Форма) */
        <div className="edit-mode">
          <h2>Редагування профілю</h2>
          
          <form onSubmit={handleSubmit} style={{display: 'flex', flexDirection: 'column', gap: '15px'}}>
            
            {/* Фото */}
            <div style={{textAlign: 'center'}}>
                {preview && <img src={preview} alt="Preview" style={{width: 100, height: 100, borderRadius: '50%', objectFit: 'cover', marginBottom: '10px'}} />}
                <br/>
                <label>
                    Змінити фото:
                    <input type="file" onChange={handleFileChange} accept="image/*" />
                </label>
                {fieldErrors.photo && <p style={{color: 'red', margin: '5px 0'}}>{fieldErrors.photo}</p>}
            </div>

            {/* Нікнейм */}
            <div>
                <label>NickName (Обов'язково):</label>
                <input 
                    name="nickname" 
                    value={formData.nickname} 
                    onChange={handleChange} 
                    style={{width: '100%', padding: '8px', borderColor: fieldErrors.nickname ? 'red' : '#ccc'}} 
                />
                {fieldErrors.nickname && <p style={{color: 'red', margin: '5px 0'}}>{fieldErrors.nickname}</p>}
            </div>

            {/* Ім'я та Прізвище */}
            <div style={{display: 'flex', gap: '10px'}}>
                <div style={{flex: 1}}>
                    <label>Ім'я:</label>
                    <input 
                        name="first_name" 
                        value={formData.first_name} 
                        onChange={handleChange} 
                        style={{
                            width: '100%', 
                            padding: '8px', 
                            borderColor: fieldErrors.first_name ? 'red' : '#ccc'
                        }} 
                    />
                    {/* 👇 Помилка Імені */}
                    {fieldErrors.first_name && <p style={{color: 'red', fontSize: '12px', margin: '5px 0'}}>{fieldErrors.first_name}</p>}
                </div>
                <div style={{flex: 1}}>
                    <label>Прізвище:</label>
                    <input 
                        name="last_name" 
                        value={formData.last_name} 
                        onChange={handleChange} 
                        style={{
                            width: '100%', 
                            padding: '8px',
                            borderColor: fieldErrors.last_name ? 'red' : '#ccc'
                        }} 
                    />
                    {/* 👇 Помилка Прізвища */}
                    {fieldErrors.last_name && <p style={{color: 'red', fontSize: '12px', margin: '5px 0'}}>{fieldErrors.last_name}</p>}
                </div>
            </div>

            {/* Дата народження */}
            <div>
                <label>Дата народження:</label>
                <input 
                    type="date" 
                    name="date_of_birth" 
                    value={formData.date_of_birth} 
                    onChange={handleChange} 
                    style={{
                        width: '100%', 
                        padding: '8px',
                        borderColor: fieldErrors.date_of_birth ? 'red' : '#ccc'
                    }} 
                />
                {fieldErrors.date_of_birth && <p style={{color: 'red', margin: '5px 0'}}>{fieldErrors.date_of_birth}</p>}
            </div>

            {/* Стать */}
            <div style={{ marginBottom: '10px' }}>
                <label style={{ display: 'block', marginBottom: '5px' }}>Стать:</label>
                <div style={{ display: 'flex', gap: '20px' }}>
                    <label style={{ cursor: 'pointer', display: 'flex', alignItems: 'center' }}>
                        <input 
                            type="checkbox" 
                            checked={formData.sex === true} 
                            onChange={() => setFormData(prev => ({ ...prev, sex: true }))}
                            style={{ marginRight: '5px' }}
                        /> 
                        Чоловіча
                    </label>
                    <label style={{ cursor: 'pointer', display: 'flex', alignItems: 'center' }}>
                        <input 
                            type="checkbox" 
                            checked={formData.sex === false} 
                            onChange={() => setFormData(prev => ({ ...prev, sex: false }))}
                            style={{ marginRight: '5px' }}
                        /> 
                        Жіноча
                    </label>
                </div>
            </div>

            {/* Статус */}
            <div>
                <label>Статус:</label>
                <select name="status" value={formData.status} onChange={handleChange} style={{width: '100%', padding: '8px'}}>
                    <option value="Student">Студент</option>
                    <option value="Teacher">Викладач</option>
                </select>
            </div>

            {/* Загальна помилка */}
            {error && <div style={{color: 'red', padding: '10px', background: '#fee', border: '1px solid red'}}>{error}</div>}

            <div style={{marginTop: '20px', display: 'flex', gap: '10px'}}>
                <button type="submit" style={{padding: '10px 20px', background: 'green', color: 'white', border: 'none', cursor: 'pointer'}}>Зберегти</button>
                <button type="button" onClick={handleCancel} style={{padding: '10px 20px', background: 'gray', color: 'white', border: 'none', cursor: 'pointer'}}>Скасувати</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}

export default Profile;