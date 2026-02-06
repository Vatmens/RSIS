import axios from 'axios';

const API_URL = 'http://127.0.0.1:8000';

// --- AUTH ---

export const login = async (username, password) => {
    // ВАЖНО: Убедитесь, что ваш бэкенд возвращает token и user
    const response = await axios.post(`${API_URL}/login`, { username, password });
    return response;
};

export const register = async (userData) => {
    const response = await axios.post(`${API_URL}/register`, userData);
    return response;
};

export const getProfile = async (token) => {
    // ВАЖЛИВО: Використовуємо /profile/me, а не /profile/{id}
    const response = await axios.get(`${API_URL}/profile/me`, {
        headers: { Authorization: `Bearer ${token}` }
    });
    return response;
};

// --- NOTES ---

export const getNotes = async (token) => {
    const response = await axios.get(`${API_URL}/notes`, {
        headers: { Authorization: `Bearer ${token}` }
    });
    return response;
};

export const createNote = async (noteData, token) => {
    const response = await axios.post(`${API_URL}/notes`, noteData, {
        headers: { Authorization: `Bearer ${token}` }
    });
    return response;
};

export const updateNote = async (noteId, noteData, token) => {
    const response = await axios.put(`${API_URL}/notes/${noteId}`, noteData, {
        headers: { Authorization: `Bearer ${token}` }
    });
    return response;
};

export const deleteNote = async (noteId, token) => {
    const response = await axios.delete(`${API_URL}/notes/${noteId}`, {
        headers: { Authorization: `Bearer ${token}` }
    });
    return response;
};

// --- ADMIN (НОВЫЕ ФУНКЦИИ ДЛЯ ЛАБ 4) ---

export const getAllUsers = async (token) => {
    const response = await axios.get(`${API_URL}/admin/users`, {
        headers: { Authorization: `Bearer ${token}` }
    });
    return response.data;
};

export const createUser = async (userData, token) => {
    const response = await axios.post(`${API_URL}/admin/users`, userData, {
        headers: { Authorization: `Bearer ${token}` }
    });
    return response.data;
};

export const updateUser = async (userId, userData, token) => {
    // Для админа путь /admin/users/{id}
    const response = await axios.put(`${API_URL}/admin/users/${userId}`, userData, {
        headers: { Authorization: `Bearer ${token}` }
    });
    return response.data;
};

export const deleteUser = async (userId, token) => {
    const response = await axios.delete(`${API_URL}/admin/users/${userId}`, {
        headers: { Authorization: `Bearer ${token}` }
    });
    return response.data;
};