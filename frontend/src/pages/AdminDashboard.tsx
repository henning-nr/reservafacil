import { useCallback, useEffect, useState } from 'react';

import { api } from '../api';
import type { Solicitacao } from '../types';

export function AdminDashboard() {
  const [pendentes, setPendentes] = useState<Solicitacao[]>([]);
  const [historico, setHistorico] = useState<Solicitacao[]>([]);

  const load = useCallback(async () => {
    const [pendentesRes, historicoRes] = await Promise.all([
      api.get<Solicitacao[]>('/solicitacoes/pendentes'),
      api.get<Solicitacao[]>('/solicitacoes'),
    ]);
    setPendentes(pendentesRes.data);
    setHistorico(historicoRes.data);
  }, []);

  useEffect(() => {
    const initialTimer = setTimeout(() => {
      void load();
    }, 0);
    const timer = setInterval(() => {
      void load();
    }, 5000);
    return () => {
      clearTimeout(initialTimer);
      clearInterval(timer);
    };
  }, [load]);

  const decidir = async (id: number, tipo: 'aprovar' | 'reprovar') => {
    await api.post(`/solicitacoes/${id}/${tipo}`);
    await load();
  };

  return (
    <div className="space-y-8">
      <section className="rounded bg-white p-6 shadow">
        <h2 className="mb-4 text-xl font-semibold">Solicitações pendentes</h2>
        <div className="space-y-3">
          {pendentes.map((sol) => (
            <div key={sol.id} className="flex items-center justify-between rounded border p-3">
              <span>{sol.usuario.nome} solicitou {sol.material.nome}</span>
              <div className="space-x-2">
                <button className="rounded bg-green-600 px-3 py-1 text-white" onClick={() => decidir(sol.id, 'aprovar')}>Aceitar</button>
                <button className="rounded bg-red-600 px-3 py-1 text-white" onClick={() => decidir(sol.id, 'reprovar')}>Reprovar</button>
              </div>
            </div>
          ))}
          {pendentes.length === 0 ? <p className="text-sm text-gray-500">Sem solicitações pendentes.</p> : null}
        </div>
      </section>

      <section className="rounded bg-white p-6 shadow">
        <h2 className="mb-4 text-xl font-semibold">Histórico de movimentações</h2>
        <ul className="space-y-2">
          {historico.map((sol) => (
            <li key={sol.id} className="rounded border p-3">
              #{sol.id} - {sol.usuario.nome} / {sol.material.nome} / <strong>{sol.status}</strong>{' '}
              {sol.codigo_liberacao ? ` (código: ${sol.codigo_liberacao})` : ''}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
