import { Navigate } from 'react-router-dom';
import type { ReactNode } from 'react';

import { useAuth } from './useAuth';
import type { Perfil } from '../types';

interface ProtectedRouteProps {
  children: ReactNode;
  allowed?: Perfil[];
}

export function ProtectedRoute({ children, allowed }: ProtectedRouteProps) {
  const { user } = useAuth();

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (allowed && !allowed.includes(user.perfil)) {
    return <Navigate to="/" replace />;
  }

  return children;
}
