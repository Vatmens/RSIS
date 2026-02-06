import { useState, useEffect } from 'react';
import axios from 'axios';

function Notes({ token }) {
    const userId = 1; // Hardcoded ID для спрощення
    
    // Стан (State)
    const [notes, setNotes] = useState([]);
    const [filteredNotes, setFilteredNotes] = useState([]);
    
    // Фільтри (UC3.4)
    const [filterTitle, setFilterTitle] = useState('');
    const [filterDate, setFilterDate] = useState('');

    // Форма
    const [isCreating, setIsCreating] = useState(false);
    const [editingNote, setEditingNote] = useState(null); // Якщо null - не редагуємо
    const [formData, setFormData] = useState({ title: '', content: '' });
    const [error, setError] = useState('');

    // Завантаження нотаток
    const fetchNotes = async () => {
        try {
            const res = await axios.get(`http://127.0.0.1:8000/notes?user_id=${userId}`);
            setNotes(res.data);
        } catch (err) {
            console.error("Error loading notes");
        }
    };

    useEffect(() => {
        fetchNotes();
    }, []);

    // UC3.4: Логіка фільтрації (Rule1, Rule2)
    useEffect(() => {
        let result = notes;

        // Rule1: Частковий збіг у назві
        if (filterTitle) {
            result = result.filter(n => n.title.toLowerCase().includes(filterTitle.toLowerCase()));
        }

        // Rule2: Точний збіг дати (YYYY-MM-DD)
        if (filterDate) {
            result = result.filter(n => n.created_at.startsWith(filterDate));
        }

        setFilteredNotes(result);
    }, [notes, filterTitle, filterDate]);

    // Обробка інпутів форми
    const handleFormChange = (e) => {
        setFormData({ ...formData, [e.target.name]: e.target.value });
        setError(''); // Скидаємо помилку при вводі
    };

    // UC3.1: Початок створення
    const handleCreateClick = () => {
        setIsCreating(true);
        setEditingNote(null);
        setFormData({ title: '', content: '' });
        setError('');
    };

    // UC3.2: Початок редагування
    const handleEditClick = (note) => {
        setEditingNote(note);
        setIsCreating(false);
        setFormData({ title: note.title, content: note.content });
        setError('');
    };

    // UC3.1 / UC3.2: Збереження (Create or Update)
    const handleSave = async (e) => {
        e.preventDefault();
        
        // Frontend Validation (UC3.1/4a)
        if (!formData.title.trim()) {
            setError("Note title is required");
            return;
        }

        try {
            if (isCreating) {
                // UC3.1 Create
                await axios.post(`http://127.0.0.1:8000/notes?user_id=${userId}`, formData);
                alert("Note successfully created");
            } else if (editingNote) {
                // UC3.2 Update
                await axios.put(`http://127.0.0.1:8000/notes/${editingNote.id}?user_id=${userId}`, formData);
                alert("Note successfully updated");
            }

            // UC3.1/7: Оновлення списку та очищення
            await fetchNotes();
            handleCancel(); 

        } catch (err) {
            // UC3.1/5a: Error Handling
            const msg = err.response?.data?.detail || "Error saving note";
            setError(msg);
        }
    };

    // UC3.3: Видалення
    const handleDelete = async (noteId) => {
        // UC3.3/2: Підтвердження
        if (!window.confirm("Are you sure you want to delete this note?")) {
            return; // UC3.3/3a
        }

        try {
            await axios.delete(`http://127.0.0.1:8000/notes/${noteId}?user_id=${userId}`);
            alert("Note successfully deleted");
            await fetchNotes();
            
            // Якщо ми видалили ту нотатку, яку зараз редагували - закриваємо форму
            if (editingNote && editingNote.id === noteId) {
                handleCancel();
            }
        } catch (err) {
            alert("Error deleting note");
        }
    };

    // Кнопка Скасувати
    const handleCancel = () => {
        setIsCreating(false);
        setEditingNote(null);
        setFormData({ title: '', content: '' });
        setError('');
    };

    // Скидання фільтрів (UC3.4/1a)
    const clearFilters = () => {
        setFilterTitle('');
        setFilterDate('');
    };

    return (
        <div style={{ display: 'flex', gap: '20px', padding: '20px', fontFamily: 'Arial' }}>
            
            {/* ЛІВА ЧАСТИНА: СПИСОК НОТАТОК */}
            <div style={{ width: '40%', borderRight: '1px solid #ccc', paddingRight: '20px' }}>
                <h2>My Notes</h2>
                
                {/* UC3.4: Filters */}
                <div style={{ marginBottom: '15px', background: '#f9f9f9', padding: '10px' }}>
                    <input 
                        placeholder="Filter by title..." 
                        value={filterTitle}
                        onChange={(e) => setFilterTitle(e.target.value)}
                        style={{ display: 'block', width: '90%', marginBottom: '5px' }}
                    />
                    <input 
                        type="date" 
                        value={filterDate}
                        onChange={(e) => setFilterDate(e.target.value)}
                        style={{ display: 'block', width: '90%', marginBottom: '5px' }}
                    />
                    <button onClick={clearFilters} style={{ fontSize: '12px' }}>Clear filters</button>
                </div>

                <button onClick={handleCreateClick} style={{ width: '100%', padding: '10px', background: '#007bff', color: 'white', border: 'none', cursor: 'pointer', marginBottom: '10px' }}>
                    + New Note
                </button>

                {filteredNotes.length === 0 ? (
                    <p style={{ color: '#777' }}>No notes match the selected filters</p>
                ) : (
                    <ul style={{ listStyle: 'none', padding: 0 }}>
                        {filteredNotes.map(note => (
                            <li key={note.id} style={{ 
                                border: '1px solid #ddd', 
                                padding: '10px', 
                                marginBottom: '5px',
                                background: editingNote?.id === note.id ? '#e6f7ff' : 'white',
                                cursor: 'pointer'
                            }}>
                                <div onClick={() => handleEditClick(note)}>
                                    <strong>{note.title}</strong>
                                    <div style={{ fontSize: '12px', color: '#555' }}>
                                        {new Date(note.created_at).toLocaleString()}
                                    </div>
                                </div>
                                <button 
                                    onClick={(e) => { e.stopPropagation(); handleDelete(note.id); }}
                                    style={{ marginTop: '5px', background: 'red', color: 'white', border: 'none', fontSize: '12px', padding: '3px 8px', cursor: 'pointer' }}
                                >
                                    Delete
                                </button>
                            </li>
                        ))}
                    </ul>
                )}
            </div>

            {/* ПРАВА ЧАСТИНА: ФОРМА (Створення / Редагування) */}
            <div style={{ flex: 1 }}>
                {(isCreating || editingNote) ? (
                    <div style={{ border: '1px solid #ccc', padding: '20px', borderRadius: '5px' }}>
                        <h3>{isCreating ? 'Create New Note' : 'Edit Note'}</h3>
                        
                        {error && <div style={{ color: 'red', marginBottom: '10px', padding: '5px', border: '1px solid red', background: '#fff0f0' }}>{error}</div>}

                        <form onSubmit={handleSave}>
                            <div style={{ marginBottom: '10px' }}>
                                <label style={{ display: 'block' }}>Title *</label>
                                <input 
                                    name="title" 
                                    value={formData.title} 
                                    onChange={handleFormChange} 
                                    style={{ width: '100%', padding: '8px', borderColor: error.includes('title') ? 'red' : '#ccc' }} 
                                />
                            </div>
                            
                            <div style={{ marginBottom: '10px' }}>
                                <label style={{ display: 'block' }}>Content</label>
                                <textarea 
                                    name="content" 
                                    value={formData.content} 
                                    onChange={handleFormChange} 
                                    rows="10"
                                    style={{ width: '100%', padding: '8px' }} 
                                />
                            </div>

                            <div style={{ display: 'flex', gap: '10px' }}>
                                <button type="submit" style={{ padding: '10px 20px', background: 'green', color: 'white', border: 'none', cursor: 'pointer' }}>
                                    Save
                                </button>
                                <button type="button" onClick={handleCancel} style={{ padding: '10px 20px', background: 'gray', color: 'white', border: 'none', cursor: 'pointer' }}>
                                    Cancel
                                </button>
                            </div>
                        </form>
                    </div>
                ) : (
                    <div style={{ textAlign: 'center', marginTop: '50px', color: '#888' }}>
                        <p>Select a note to view/edit or create a new one.</p>
                    </div>
                )}
            </div>
        </div>
    );
}

export default Notes;