import React, { useEffect, useState } from 'react';
import { getAllUsers, deleteUser, updateUser } from '../api';
import UserModal from '../components/UserModal';
import '../styles/AdminPanel.css';

const AdminPanel = ({ token }) => {
    const [users, setUsers] = useState([]);
    const [isModalOpen, setIsModalOpen] = useState(false);
    const [currentUser, setCurrentUser] = useState(null);

    useEffect(() => {
        if (token) loadUsers();
    }, [token]);

    const loadUsers = async () => {
        try {
            const data = await getAllUsers(token);
            setUsers(data);
        } catch (err) {
            console.error("Failed to load users", err);
        }
    };

    const handleDelete = async (id) => {
        if (!window.confirm("Are you sure you want to delete this user?")) return;
        try {
            await deleteUser(id, token);
            setUsers(users.filter(u => u._id !== id));
        } catch (err) {
            alert("Error deleting user");
        }
    };

    const handleBlockToggle = async (user) => {
        try {
            await updateUser(user._id, { is_active: !user.is_active }, token);
            setUsers(users.map(u => 
                u._id === user._id ? { ...u, is_active: !u.is_active } : u
            ));
        } catch (err) {
            alert("Error updating status");
        }
    };

    const openEditModal = (user) => {
        setCurrentUser(user);
        setIsModalOpen(true);
    };

    const openCreateModal = () => {
        setCurrentUser(null);
        setIsModalOpen(true);
    };

    // Хелпер для форматування дати
    const formatDate = (dateString) => {
        if (!dateString) return '-';
        return new Date(dateString).toLocaleDateString();
    };

    // Хелпер для статі
    const formatSex = (sex) => {
        if (sex === true) return 'Male';
        if (sex === false) return 'Female';
        return '-';
    };

    return (
        <div className="admin-container">
            <div className="admin-header">
                <h1>User Management</h1>
                <button className="btn-create" onClick={openCreateModal}>+ Create New User</button>
            </div>
            
            {/* Обгортка для скролу, бо таблиця широка */}
            <div className="table-responsive">
                <table className="users-table">
                    <thead>
                        <tr>
                            <th>Login</th>
                            <th>Role</th>
                            <th>Active</th>
                            <th>Nickname</th>
                            <th>Full Name</th>
                            <th>Date of Birth</th>
                            <th>Sex</th>
                            <th>Type</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {users.map(user => (
                            <tr key={user._id} className={!user.is_active ? 'blocked-row' : ''}>
                                <td><strong>{user.username}</strong></td>
                                <td>
                                    <span className={`badge ${user.role}`}>{user.role}</span>
                                </td>
                                <td>
                                    <span className={`status-dot ${user.is_active ? 'active' : 'blocked'}`}></span>
                                    {user.is_active ? "Active" : "Blocked"}
                                </td>
                                <td>{user.nickname || '-'}</td>
                                <td>{`${user.first_name || ''} ${user.last_name || ''}`}</td>
                                <td>{formatDate(user.date_of_birth)}</td>
                                <td>{formatSex(user.sex)}</td>
                                <td>{user.status || '-'}</td>
                                <td className="actions-cell">
                                    <button onClick={() => openEditModal(user)} className="btn-action edit">Edit</button>
                                    <button onClick={() => handleBlockToggle(user)} className={`btn-action ${user.is_active ? 'block' : 'unblock'}`}>
                                        {user.is_active ? "Block" : "Unblock"}
                                    </button>
                                    <button onClick={() => handleDelete(user._id)} className="btn-action delete">Delete</button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {isModalOpen && (
                <UserModal 
                    isOpen={isModalOpen} 
                    onClose={() => setIsModalOpen(false)} 
                    user={currentUser}
                    token={token}
                    onSave={loadUsers} 
                />
            )}
        </div>
    );
};

export default AdminPanel;