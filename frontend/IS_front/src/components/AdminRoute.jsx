import { Navigate } from 'react-router-dom';

const AdminRoute = ({ user, children }) => {
    if (!user) {
        return <Navigate to="/login" replace />;
    }

    if (user.role !== 'admin') {
        alert("Access denied: Admins only");
        return <Navigate to="/" replace />;
    }

    return children;
};

export default AdminRoute;