import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { useAuth } from '../auth/useAuth';

export function LoginPage() {
  const { login, user } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [senha, setSenha] = useState('');
  const [erro, setErro] = useState('');

  useEffect(() => {
    if (user) {
      navigate(user.perfil === 'ADMIN' ? '/admin' : '/usuario');
    }
  }, [navigate, user]);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setErro('');
    try {
      await login(email, senha);
      navigate('/');
    } catch {
      setErro('Email ou senha inválidos');
    }
  };

  return (
    <div className="mx-auto mt-20 w-full max-w-md rounded bg-white p-6 shadow">
      <h1 className="mb-4 text-2xl font-bold">Entrar</h1>
      <form className="space-y-4" onSubmit={handleSubmit}>
        <input className="w-full rounded border p-2" placeholder="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <input className="w-full rounded border p-2" placeholder="Senha" type="password" value={senha} onChange={(e) => setSenha(e.target.value)} required />
        {erro ? <p className="text-sm text-red-600">{erro}</p> : null}
        <button className="w-full rounded bg-blue-600 p-2 font-semibold text-white" type="submit">Login</button>
      </form>
      <p className="mt-4 text-sm">
        Não tem conta? <Link className="text-blue-600" to="/cadastro">Cadastre-se</Link>
      </p>
    </div>
  );
}
