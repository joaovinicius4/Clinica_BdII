import { useState } from 'react'
import { Pacientes } from './Pacientes'
import { Cadastros } from './Cadastros'
import { Agenda } from './Agenda'
import { Relatorios } from './Relatorios'

type DashboardProps = { nome: string; onSair: () => void; erro: string; onSessaoExpirada: () => void }

function Icone({ tipo }: { tipo: string }) {
  const formas: Record<string, React.ReactNode> = {
    inicio: <><path d="m3 10 9-7 9 7" /><path d="M5 9v11h14V9M9 20v-6h6v6" /></>,
    agenda: <><rect x="4" y="6" width="16" height="15" rx="2" /><path d="M8 3v6m8-6v6M4 11h16" /></>,
    pacientes: <><circle cx="9" cy="8" r="3" /><path d="M3 20v-2a6 6 0 0 1 12 0v2m2-12a3 3 0 0 1 0 6m0 2a5 5 0 0 1 4 4" /></>,
    profissionais: <><circle cx="12" cy="7" r="3" /><path d="M5 21v-3a7 7 0 0 1 14 0v3M10 16h4m-2-2v4" /></>,
    especialidades: <path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z" />,
    consultorios: <><path d="M5 21V4h14v17M3 21h18M9 8h2m3 0h2M9 12h2m3 0h2M10 21v-5h4v5" /></>,
    relatorios: <><path d="M5 3h14v18H5zM8 8h8M8 12h8M8 16h5" /></>,
    logo: <><path d="M9 2h6v6h6v6h-6v6H9v-6H3V8h6z" fill="currentColor" stroke="none" /><path d="M13 13c2-4 7-3 7 0 0 3-3 5-6 7-3-2-5-4-5-7 0-3 3-4 4 0Z" fill="#83d5a9" stroke="#004f3c" strokeWidth="1.3" /></>,
  }
  return <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{formas[tipo]}</svg>
}

const itens = [
  ['inicio', 'Início'], ['agenda', 'Agenda'], ['pacientes', 'Pacientes'],
  ['profissionais', 'Profissionais'], ['especialidades', 'Especialidades'], ['consultorios', 'Consultórios'],
  ['relatorios', 'Relatórios'],
]
export function Dashboard({ nome, onSair, erro, onSessaoExpirada }: DashboardProps) {
  const [pagina, setPagina] = useState<'inicio' | 'agenda' | 'pacientes' | 'profissionais' | 'especialidades' | 'consultorios' | 'relatorios'>('inicio')
  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-brand"><Icone tipo="logo" /><span>Clínica<span>Vida</span></span></div>
        <nav aria-label="Menu principal" className="sidebar-nav">
          {itens.map(([tipo, texto]) => (
            <button key={tipo} className={`nav-item ${pagina === tipo ? 'active' : ''}`} type="button" aria-current={pagina === tipo ? 'page' : undefined} onClick={() => { if (tipo === 'inicio' || tipo === 'agenda' || tipo === 'pacientes' || tipo === 'profissionais' || tipo === 'especialidades' || tipo === 'consultorios' || tipo === 'relatorios') setPagina(tipo) }}>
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
        {pagina === 'pacientes' ? <Pacientes onSessaoExpirada={onSessaoExpirada} /> : pagina === 'inicio' || pagina === 'agenda' ? <Agenda key={pagina} resumo={pagina === 'inicio'} onSessaoExpirada={onSessaoExpirada} /> : pagina === 'relatorios' ? <Relatorios onSessaoExpirada={onSessaoExpirada} /> : <Cadastros key={pagina} tipo={pagina} onSessaoExpirada={onSessaoExpirada} />}
      </div>
    </main>
  )
}
