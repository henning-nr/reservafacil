export type Perfil = 'ADMIN' | 'PROFESSOR' | 'ALUNO';

export interface User {
  id: number;
  nome: string;
  email: string;
  perfil: Perfil;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Material {
  id: number;
  nome: 'Armário' | 'Pilhão' | 'Chave' | 'Controle';
  status: 'DISPONIVEL' | 'INDISPONIVEL';
}

export interface Solicitacao {
  id: number;
  usuario: User;
  material: Material;
  status: 'PENDENTE' | 'APROVADO' | 'REPROVADO' | 'RETIRADO' | 'DEVOLVIDO';
  codigo_liberacao: string | null;
  data_solicitacao: string;
  data_devolucao: string | null;
}

export interface Turma {
  id: number;
  curso: { id: number; nome: string };
  sala: { id: number; nome: string };
  professor: { id: number; usuario: User };
  alunos: Array<{ id: number; usuario: User }>;
}
