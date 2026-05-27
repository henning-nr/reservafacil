import { Link, Navigate, Route, Routes } from 'react-router-dom';
import type { ReactNode } from 'react';

import { useAuth } from './auth/useAuth';
import { ProtectedRoute } from './auth/ProtectedRoute';
import { AdminDashboard } from './pages/AdminDashboard';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { UserDashboard } from './pages/UserDashboard';

function HomeRedirect() {
  const { user } = useAuth();

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return <Navigate to={user.perfil === 'ADMIN' ? '/admin' : '/usuario'} replace />;
}

function Layout({ children }: { children: ReactNode }) {
  const { logout, user } = useAuth();

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="flex items-center justify-between bg-white p-4 shadow">
        <Link className="font-bold" to="/">ReservaFácil</Link>
        {user ? (
          <div className="flex items-center gap-3">
            <span className="text-sm">{user.nome} ({user.perfil})</span>
            <button className="rounded bg-gray-800 px-3 py-1 text-white" onClick={logout}>Sair</button>
          </div>
        ) : null}
      </header>
      <main className="mx-auto max-w-5xl p-6">{children}</main>
    </div>
  );
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<HomeRedirect />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/cadastro" element={<RegisterPage />} />
      <Route
        path="/admin"
        element={
          <ProtectedRoute allowed={[ 'ADMIN' ]}>
            <Layout><AdminDashboard /></Layout>
          </ProtectedRoute>
        }
      />
      <Route
        path="/usuario"
        element={
          <ProtectedRoute allowed={[ 'ALUNO', 'PROFESSOR' ]}>
            <Layout><UserDashboard /></Layout>
          </ProtectedRoute>
        }
      />
    </Routes>
  );
}

export default App;
