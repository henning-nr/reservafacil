import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';

import { api } from '../api';
import type { Material, Solicitacao, Turma } from '../types';

export function UserDashboard() {
  const [turmas, setTurmas] = useState<Turma[]>([]);
  const [materiais, setMateriais] = useState<Material[]>([]);
  const [solicitacoes, setSolicitacoes] = useState<Solicitacao[]>([]);
  const [materialId, setMaterialId] = useState<number | null>(null);
  const [codigo, setCodigo] = useState<Record<number, string>>({});

  const load = useCallback(async () => {
    const [turmasRes, materiaisRes, solicitacoesRes] = await Promise.all([
      api.get<Turma[]>('/turmas/minha'),
      api.get<Material[]>('/materiais'),
      api.get<Solicitacao[]>('/solicitacoes/minhas'),
    ]);

    setTurmas(turmasRes.data);
    setMateriais(materiaisRes.data.filter((m) => m.status === 'DISPONIVEL'));
    setSolicitacoes(solicitacoesRes.data);
    if (!materialId && materiaisRes.data.length > 0) {
      setMaterialId(materiaisRes.data[0].id);
    }
  }, [materialId]);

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

  const solicitar = async (event: FormEvent) => {
    event.preventDefault();
    if (!materialId) return;
    await api.post('/solicitacoes', { material_id: materialId });
    await load();
  };

  const retirar = async (solicitacaoId: number) => {
    await api.post(`/solicitacoes/${solicitacaoId}/retirar`, { codigo_liberacao: codigo[solicitacaoId] ?? '' });
    await load();
  };

  const devolver = async (solicitacaoId: number) => {
    await api.post(`/solicitacoes/${solicitacaoId}/devolver`);
    await load();
  };

  return (
    <div className="space-y-8">
      <section className="rounded bg-white p-6 shadow">
        <h2 className="mb-4 text-xl font-semibold">Minha turma atual</h2>
        <ul className="space-y-2">
          {turmas.map((turma) => (
            <li key={turma.id} className="rounded border p-3">
              {turma.curso.nome} - Sala {turma.sala.nome}
            </li>
          ))}
          {turmas.length === 0 ? <p className="text-sm text-gray-500">Sem turma vinculada.</p> : null}
        </ul>
      </section>

      <section className="rounded bg-white p-6 shadow">
        <h2 className="mb-4 text-xl font-semibold">Solicitar material</h2>
        <form className="flex gap-2" onSubmit={solicitar}>
          <select className="rounded border p-2" value={materialId ?? ''} onChange={(e) => setMaterialId(Number(e.target.value))}>
            {materiais.map((material) => (
              <option key={material.id} value={material.id}>{material.nome}</option>
            ))}
          </select>
          <button className="rounded bg-blue-600 px-4 py-2 text-white" type="submit">Solicitar</button>
        </form>
      </section>

      <section className="rounded bg-white p-6 shadow">
        <h2 className="mb-4 text-xl font-semibold">Minhas solicitações</h2>
        <div className="space-y-3">
          {solicitacoes.map((sol) => (
            <div className="rounded border p-3" key={sol.id}>
              <p><strong>{sol.material.nome}</strong> - {sol.status}</p>
              {sol.status === 'APROVADO' ? (
                <div className="mt-2 space-y-2">
                  <p>Código de liberação: <strong>{sol.codigo_liberacao}</strong></p>
                  <div className="flex gap-2">
                    <input
                      className="rounded border p-2"
                      placeholder="Digite o código para pegar"
                      value={codigo[sol.id] ?? ''}
                      onChange={(e) => setCodigo((prev) => ({ ...prev, [sol.id]: e.target.value }))}
                    />
                    <button className="rounded bg-green-600 px-3 py-2 text-white" onClick={() => retirar(sol.id)}>Pegar</button>
                  </div>
                </div>
              ) : null}
              {sol.status === 'RETIRADO' ? (
                <button className="mt-2 rounded bg-orange-600 px-3 py-2 text-white" onClick={() => devolver(sol.id)}>Devolver</button>
              ) : null}
            </div>
          ))}
          {solicitacoes.length === 0 ? <p className="text-sm text-gray-500">Nenhuma solicitação registrada.</p> : null}
        </div>
      </section>
    </div>
  );
}
