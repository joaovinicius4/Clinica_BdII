import { useState } from 'react'
import { Pacientes } from './Pacientes'
import { Cadastros } from './Cadastros'

type DashboardProps = { nome: string; onSair: () => void; erro: string; onSessaoExpirada: () => void }

function Icone({ tipo }: { tipo: string }) {
  const formas: Record<string, React.ReactNode> = {
    inicio: <><path d="m3 10 9-7 9 7" /><path d="M5 9v11h14V9M9 20v-6h6v6" /></>,
    agenda: <><rect x="4" y="6" width="16" height="15" rx="2" /><path d="M8 3v6m8-6v6M4 11h16" /></>,
    pacientes: <><circle cx="9" cy="8" r="3" /><path d="M3 20v-2a6 6 0 0 1 12 0v2m2-12a3 3 0 0 1 0 6m0 2a5 5 0 0 1 4 4" /></>,
    profissionais: <><circle cx="12" cy="7" r="3" /><path d="M5 21v-3a7 7 0 0 1 14 0v3M10 16h4m-2-2v4" /></>,
    especialidades: <path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z" />,
    consultorios: <><path d="M5 21V4h14v17M3 21h18M9 8h2m3 0h2M9 12h2m3 0h2M10 21v-5h4v5" /></>,
    logo: <><path d="M9 2h6v6h6v6h-6v6H9v-6H3V8h6z" fill="currentColor" stroke="none" /><path d="M13 13c2-4 7-3 7 0 0 3-3 5-6 7-3-2-5-4-5-7 0-3 3-4 4 0Z" fill="#83d5a9" stroke="#004f3c" strokeWidth="1.3" /></>,
  }
  return <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{formas[tipo]}</svg>
}

const itens = [
  ['inicio', 'Início'], ['agenda', 'Agenda'], ['pacientes', 'Pacientes'],
  ['profissionais', 'Profissionais'], ['especialidades', 'Especialidades'], ['consultorios', 'Consultórios'],
]
const indicadores = [
  ['Consultas previstas', 'Agendadas para hoje'], ['Confirmadas', 'Consultas confirmadas'],
  ['Realizadas', 'Atendimentos concluídos'], ['Canceladas', 'Consultas canceladas'],
]

export function Dashboard({ nome, onSair, erro, onSessaoExpirada }: DashboardProps) {
  const [pagina, setPagina] = useState<'inicio' | 'pacientes' | 'profissionais' | 'especialidades' | 'consultorios'>('inicio')
  const hoje = new Intl.DateTimeFormat('pt-BR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'America/Sao_Paulo' }).format(new Date())
  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-brand"><Icone tipo="logo" /><span>Clínica<span>Vida</span></span></div>
        <nav aria-label="Menu principal" className="sidebar-nav">
          {itens.map(([tipo, texto]) => (
            <button key={tipo} className={`nav-item ${pagina === tipo ? 'active' : ''}`} type="button" disabled={tipo === 'agenda'} aria-current={pagina === tipo ? 'page' : undefined} onClick={() => { if (tipo === 'inicio' || tipo === 'pacientes' || tipo === 'profissionais' || tipo === 'especialidades' || tipo === 'consultorios') setPagina(tipo) }} title={tipo === 'agenda' ? 'Tela ainda não disponível' : undefined}>
              <Icone tipo={tipo} /><span>{texto}</span>
            </button>
          ))}
        </nav>
      </aside>
      <div className="app-main">
        <header className="app-header">
          <strong>Clínica Vida</strong>
          <div className="account"><span>{nome}</span><button className="account-button" disabled title="Tela ainda não disponível">Minha conta</button><button className="logout-button" onClick={onSair}>Sair</button></div>
        </header>
        {erro && <div className="dashboard-error" role="alert">{erro}</div>}
        {pagina === 'pacientes' ? <Pacientes onSessaoExpirada={onSessaoExpirada} /> : pagina !== 'inicio' ? <Cadastros key={pagina} tipo={pagina} onSessaoExpirada={onSessaoExpirada} /> : <div className="dashboard-content">
          <div className="page-heading"><div><h1>Visão geral</h1><p>{hoje}</p></div><button className="new-appointment" disabled title="Agendamentos ainda não disponíveis">+ Novo agendamento</button></div>
          <section className="stats" aria-label="Resumo de consultas">
            {indicadores.map(([titulo, legenda]) => <div className="stat-card" key={titulo}><span>{titulo}</span><strong>—</strong><small>{legenda}</small></div>)}
          </section>
          <section className="agenda-card" aria-labelledby="agenda-title">
            <div className="agenda-header"><div><h2 id="agenda-title">Agenda do dia</h2><span>Indisponível</span></div><button disabled>Atualizar</button></div>
            <div className="agenda-filters">
              <label>Data <input type="date" disabled aria-label="Data" /></label><button disabled>Hoje</button>
              <label>Buscar paciente<input type="search" placeholder="Nome ou CPF" disabled /></label>
              <label>Profissional<select disabled><option>Todos os profissionais</option></select></label>
              <label>Situação<select disabled><option>Todas as situações</option></select></label>
            </div>
            <div className="table-scroll"><table><thead><tr><th>Horário</th><th>Paciente</th><th>Profissional</th><th>Especialidade</th><th>Consultório</th><th>Situação</th><th>Ação</th></tr></thead><tbody><tr><td colSpan={7} className="empty-agenda"><strong>Agenda em preparação</strong><span>Os agendamentos estarão disponíveis nesta tela em breve.</span></td></tr></tbody></table></div>
            <div className="table-footer"><span>Nenhuma consulta para exibir</span><div><button disabled>Anterior</button><button disabled>1</button><button disabled>Próxima</button></div></div>
          </section>
          <div className="dashboard-footer"><span>Horários no fuso de Brasília</span><span>Clínica Vida</span></div>
        </div>}
      </div>
    </main>
  )
}
