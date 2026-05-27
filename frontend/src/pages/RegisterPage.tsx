import { useState } from 'react';
import type { FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { useAuth } from '../auth/useAuth';

export function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ nome: '', email: '', senha: '', perfil: 'ALUNO' as 'ALUNO' | 'PROFESSOR' });
  const [erro, setErro] = useState('');

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setErro('');
    try {
      await register(form);
      navigate('/');
    } catch {
      setErro('Não foi possível cadastrar');
    }
  };

  return (
    <div className="mx-auto mt-20 w-full max-w-md rounded bg-white p-6 shadow">
      <h1 className="mb-4 text-2xl font-bold">Cadastro</h1>
      <form className="space-y-4" onSubmit={handleSubmit}>
        <input className="w-full rounded border p-2" placeholder="Nome" value={form.nome} onChange={(e) => setForm({ ...form, nome: e.target.value })} required />
        <input className="w-full rounded border p-2" placeholder="Email" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
        <input className="w-full rounded border p-2" placeholder="Senha" type="password" value={form.senha} onChange={(e) => setForm({ ...form, senha: e.target.value })} required />
        <select className="w-full rounded border p-2" value={form.perfil} onChange={(e) => setForm({ ...form, perfil: e.target.value as 'ALUNO' | 'PROFESSOR' })}>
          <option value="ALUNO">Aluno</option>
          <option value="PROFESSOR">Professor</option>
        </select>
        {erro ? <p className="text-sm text-red-600">{erro}</p> : null}
        <button className="w-full rounded bg-blue-600 p-2 font-semibold text-white" type="submit">Cadastrar</button>
      </form>
      <p className="mt-4 text-sm">
        Já possui conta? <Link className="text-blue-600" to="/login">Entrar</Link>
      </p>
    </div>
  );
}
