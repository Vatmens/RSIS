import React, { useState, useEffect } from 'react';
import { createUser, updateUser } from '../api';

const UserModal = ({ isOpen, onClose, user, token, onSave }) => {
    const [formData, setFormData] = useState({
        username: '',
        password: '', // Тільки для створення
        role: 'user',
        is_active: true,
        // Нові поля
        nickname: '',
        first_name: '',
        last_name: '',
        date_of_birth: '',
        sex: false, // false - Жіноча, true - Чоловіча
        status: 'student'
    });

    useEffect(() => {
        if (user) {
            // Режим редагування: заповнюємо даними
            setFormData({
                username: user.username,
                role: user.role,
                is_active: user.is_active,
                password: '', 
                nickname: user.nickname || '',
                first_name: user.first_name || '',
                last_name: user.last_name || '',
                // Форматуємо дату для input type="date" (YYYY-MM-DD)
                date_of_birth: user.date_of_birth ? user.date_of_birth.split('T')[0] : '',
                sex: user.sex || false,
                status: user.status || 'student'
            });
        } else {
            // Режим створення: дефолтні значення
            setFormData({ 
                username: '', 
                password: '', 
                role: 'user', 
                is_active: true,
                nickname: '',
                first_name: '',
                last_name: '',
                date_of_birth: '',
                sex: false,
                status: 'student'
            });
        }
    }, [user]);

    const handleChange = (e) => {
        const { name, value, type, checked } = e.target;
        
        // Спеціальна обробка для boolean (стать) через select або radio
        if (name === 'sex') {
             setFormData({ ...formData, [name]: value === 'true' });
             return;
        }

        setFormData({
            ...formData,
            [name]: type === 'checkbox' ? checked : value
        });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            // При створенні треба видалити пусті необов'язкові поля, щоб не було помилок
            // Але для простоти відправляємо як є, Pydantic розбереться
            if (user) {
                await updateUser(user._id, formData, token);
            } else {
                await createUser(formData, token);
            }
            onSave(); 
            onClose(); 
        } catch (err) {
            console.error(err);
            alert(err.response?.data?.detail || "Error saving user");
        }
    };

    if (!isOpen) return null;

    return (
        <div className="modal-overlay">
            <div className="modal-content" style={{ maxHeight: '90vh', overflowY: 'auto' }}>
                <h2>{user ? 'Edit User' : 'Create New User'}</h2>
                <form onSubmit={handleSubmit} className="admin-form">
                    
                    {/* --- Основні налаштування --- */}
                    <div className="form-group">
                        <label>Username (Login):</label>
                        <input 
                            name="username"
                            value={formData.username} 
                            onChange={handleChange}
                            required 
                        />
                    </div>

                    {!user && (
                        <div className="form-group">
                            <label>Password:</label>
                            <input 
                                type="password"
                                name="password"
                                value={formData.password} 
                                onChange={handleChange}
                                required 
                            />
                        </div>
                    )}

                    <div className="form-row">
                         <div className="form-group">
                            <label>Role:</label>
                            <select name="role" value={formData.role} onChange={handleChange}>
                                <option value="user">User</option>
                                <option value="admin">Admin</option>
                            </select>
                        </div>
                        <div className="form-group checkbox-group">
                            <label>
                                <input 
                                    type="checkbox" 
                                    name="is_active"
                                    checked={formData.is_active} 
                                    onChange={handleChange}
                                />
                                Account Active
                            </label>
                        </div>
                    </div>

                    <hr />
                    <h3>Profile Details</h3>

                    <div className="form-group">
                        <label>Nickname:</label>
                        <input 
                            name="nickname"
                            value={formData.nickname} 
                            onChange={handleChange}
                        />
                    </div>

                    <div className="form-row">
                        <div className="form-group">
                            <label>First Name:</label>
                            <input 
                                name="first_name"
                                value={formData.first_name} 
                                onChange={handleChange}
                            />
                        </div>
                        <div className="form-group">
                            <label>Last Name:</label>
                            <input 
                                name="last_name"
                                value={formData.last_name} 
                                onChange={handleChange}
                            />
                        </div>
                    </div>

                    <div className="form-row">
                        <div className="form-group">
                            <label>Date of Birth:</label>
                            <input 
                                type="date"
                                name="date_of_birth"
                                value={formData.date_of_birth} 
                                onChange={handleChange}
                            />
                        </div>
                         <div className="form-group">
                            <label>Status:</label>
                            <select name="status" value={formData.status} onChange={handleChange}>
                                <option value="student">Student</option>
                                <option value="teacher">Teacher</option>
                            </select>
                        </div>
                    </div>

                    <div className="form-group">
                        <label>Sex:</label>
                        <select name="sex" value={String(formData.sex)} onChange={handleChange}>
                            <option value="true">Male</option>
                            <option value="false">Female</option>
                        </select>
                    </div>

                    <div className="modal-actions">
                        <button type="button" onClick={onClose} className="btn-cancel">Cancel</button>
                        <button type="submit" className="btn-save">Save</button>
                    </div>
                </form>
            </div>
            
            {/* Додамо трохи інлайн стилів для форми, щоб виглядало гарно */}
            <style jsx>{`
                .admin-form { display: flex; flex-direction: column; gap: 10px; }
                .form-group { display: flex; flex-direction: column; gap: 5px; }
                .form-row { display: flex; gap: 15px; }
                .form-row .form-group { flex: 1; }
                .checkbox-group { flex-direction: row; align-items: center; padding-top: 25px;}
                input, select { padding: 8px; border: 1px solid #ccc; border-radius: 4px; }
                .modal-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 20px; }
                .btn-save { background: #48bb78; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
                .btn-cancel { background: #a0aec0; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
            `}</style>
        </div>
    );
};

export default UserModal;