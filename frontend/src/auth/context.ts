import { createContext } from 'react';

import type { Perfil, User } from '../types';

export interface RegisterInput {
  nome: string;
  email: string;
  senha: string;
  perfil: Exclude<Perfil, 'ADMIN'>;
}

export interface AuthContextValue {
  user: User | null;
  token: string | null;
  login: (email: string, senha: string) => Promise<void>;
  register: (payload: RegisterInput) => Promise<void>;
  logout: () => void;
}

export const AuthContext = createContext<AuthContextValue | undefined>(undefined);
