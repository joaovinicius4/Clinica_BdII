import { useCallback, useEffect, useMemo, useState } from 'react'
import { requisicao } from './api'

type Paciente = { cpf_paciente: string; nome_paciente: string }
type Profissional = { crm: string; uf_crm: string; nome_prof: string }
type Especialidade = { codigo_especialidade: number; nome_especialidade: string }
type Situacao = 'agendado' | 'confirmado' | 'realizado' | 'cancelado' | 'falta'
type Consulta = { codigo_agendamento: number; cpf_paciente: string; crm: string; uf_crm: string; codigo_especialidade: number; numero_consultorio: number; inicio_consulta: string; situacao: Situacao }
type Props = { onSessaoExpirada: () => void }

const situacoes: Record<Situacao, string> = { agendado: 'Agendada', confirmado: 'Confirmada', realizado: 'Realizada', cancelado: 'Cancelada', falta: 'Falta' }
const chaveProf = (crm: string, uf: string) => `${crm}|${uf}`
const formatarData = (data: string) => {
  const [dia, hora] = data.split('T')
  const [ano, mes, diaMes] = dia.split('-')
  return `${diaMes}/${mes}/${ano} ${hora?.slice(0, 5) || ''}`
}

export function Relatorios({ onSessaoExpirada }: Props) {
  const [consultas, setConsultas] = useState<Consulta[]>([])
  const [pacientes, setPacientes] = useState<Paciente[]>([])
  const [profissionais, setProfissionais] = useState<Profissional[]>([])
  const [especialidades, setEspecialidades] = useState<Especialidade[]>([])
  const [inicio, setInicio] = useState('')
  const [fim, setFim] = useState('')
  const [paciente, setPaciente] = useState('')
  const [profissional, setProfissional] = useState('')
  const [especialidade, setEspecialidade] = useState('')
  const [situacao, setSituacao] = useState('')
  const [carregando, setCarregando] = useState(true)
  const [erro, setErro] = useState('')
  const [pagina, setPagina] = useState(1)

  const carregar = useCallback(async () => {
    setCarregando(true); setErro('')
    try {
      const [ag, pa, pr, es] = await Promise.all([requisicao('/agendamentos'), requisicao('/pacientes'), requisicao('/profissionais'), requisicao('/especialidades')])
      setConsultas(ag as Consulta[]); setPacientes(pa as Paciente[]); setProfissionais(pr as Profissional[]); setEspecialidades(es as Especialidade[])
    } catch (falha) {
      const mensagem = falha instanceof Error ? falha.message : 'Não foi possível carregar os relatórios.'
      if (mensagem === 'SESSAO_EXPIRADA') onSessaoExpirada()
      else setErro(mensagem)
    } finally { setCarregando(false) }
  }, [onSessaoExpirada])
  useEffect(() => { void carregar() }, [carregar])
  useEffect(() => { setPagina(1) }, [inicio, fim, paciente, profissional, especialidade, situacao])

  const nomesPacientes = useMemo(() => new Map(pacientes.map(p => [p.cpf_paciente, p.nome_paciente])), [pacientes])
  const nomesProfissionais = useMemo(() => new Map(profissionais.map(p => [chaveProf(p.crm, p.uf_crm), p.nome_prof])), [profissionais])
  const nomesEspecialidades = useMemo(() => new Map(especialidades.map(e => [e.codigo_especialidade, e.nome_especialidade])), [especialidades])
  const periodoInvalido = Boolean(inicio && fim && inicio > fim)
  const filtradas = useMemo(() => {
    if (periodoInvalido) return []
    const termo = paciente.trim().toLocaleLowerCase('pt-BR')
    const digitos = termo.replace(/\D/g, '')
    return consultas.filter(c => {
      const data = c.inicio_consulta.slice(0, 10)
      const nome = (nomesPacientes.get(c.cpf_paciente) || '').toLocaleLowerCase('pt-BR')
      return (!inicio || data >= inicio) && (!fim || data <= fim)
        && (!termo || nome.includes(termo) || Boolean(digitos && c.cpf_paciente.includes(digitos)))
        && (!profissional || chaveProf(c.crm, c.uf_crm) === profissional)
        && (!especialidade || c.codigo_especialidade === Number(especialidade))
        && (!situacao || c.situacao === situacao)
    }).sort((a, b) => b.inicio_consulta.localeCompare(a.inicio_consulta) || b.codigo_agendamento - a.codigo_agendamento)
  }, [consultas, nomesPacientes, inicio, fim, paciente, profissional, especialidade, situacao, periodoInvalido])

  const resumo = [
    ['Consultas', filtradas.length],
    ['Realizadas', filtradas.filter(c => c.situacao === 'realizado').length],
    ['Canceladas', filtradas.filter(c => c.situacao === 'cancelado').length],
    ['Faltas', filtradas.filter(c => c.situacao === 'falta').length],
  ] as const
  const totalPaginas = Math.max(1, Math.ceil(filtradas.length / 10))
  const paginaAtual = Math.min(pagina, totalPaginas)
  const visiveis = filtradas.slice((paginaAtual - 1) * 10, paginaAtual * 10)

  function limpar() { setInicio(''); setFim(''); setPaciente(''); setProfissional(''); setEspecialidade(''); setSituacao('') }

  return <div className="dashboard-content">
    <div className="page-heading"><div><h1>Relatórios</h1><p>Consulte o histórico de agendamentos da clínica.</p></div><button className="secondary-action" type="button" onClick={() => void carregar()} disabled={carregando}>Atualizar</button></div>
    {erro && <div className="dashboard-error" role="alert">{erro}</div>}
    <section className="agenda-card relatorio-filtros" aria-labelledby="relatorio-filtros-titulo">
      <div className="agenda-header"><div><h2 id="relatorio-filtros-titulo">Filtros</h2><span>Deixe as datas vazias para incluir todo o período.</span></div><button type="button" onClick={limpar}>Limpar filtros</button></div>
      <div className="relatorio-grid">
        <label>Data inicial<input type="date" value={inicio} onChange={e => setInicio(e.target.value)} aria-invalid={periodoInvalido} /></label>
        <label>Data final<input type="date" value={fim} onChange={e => setFim(e.target.value)} aria-invalid={periodoInvalido} /></label>
        <label>Paciente<input type="search" placeholder="Nome ou CPF" value={paciente} onChange={e => setPaciente(e.target.value)} /></label>
        <label>Profissional<select value={profissional} onChange={e => setProfissional(e.target.value)}><option value="">Todos os profissionais</option>{profissionais.map(p => <option key={chaveProf(p.crm, p.uf_crm)} value={chaveProf(p.crm, p.uf_crm)}>{p.nome_prof} — {p.crm}/{p.uf_crm}</option>)}</select></label>
        <label>Especialidade<select value={especialidade} onChange={e => setEspecialidade(e.target.value)}><option value="">Todas as especialidades</option>{especialidades.map(e => <option key={e.codigo_especialidade} value={e.codigo_especialidade}>{e.nome_especialidade}</option>)}</select></label>
        <label>Situação<select value={situacao} onChange={e => setSituacao(e.target.value)}><option value="">Todas as situações</option>{Object.entries(situacoes).map(([valor, nome]) => <option key={valor} value={valor}>{nome}</option>)}</select></label>
      </div>
      {periodoInvalido && <p className="relatorio-erro" role="alert">A data inicial deve ser anterior ou igual à data final.</p>}
    </section>
    <section className="stats" aria-label="Resumo das consultas filtradas">{resumo.map(([titulo, total]) => <div className="stat-card" key={titulo}><span>{titulo}</span><strong>{carregando || erro || periodoInvalido ? '—' : total}</strong><small>Nos filtros selecionados</small></div>)}</section>
    <section className="agenda-card" aria-labelledby="relatorio-lista-titulo">
      <div className="agenda-header"><div><h2 id="relatorio-lista-titulo">Histórico de consultas</h2><span>{carregando || erro || periodoInvalido ? 'Resultado indisponível' : `${filtradas.length} ${filtradas.length === 1 ? 'consulta' : 'consultas'}`}</span></div></div>
      <div className="table-scroll"><table className="agenda-lista"><thead><tr><th>Data e horário</th><th>Paciente</th><th>Profissional</th><th>Especialidade</th><th>Consultório</th><th>Situação</th></tr></thead><tbody>
        {carregando ? <tr><td colSpan={6} className="empty-agenda">Carregando consultas...</td></tr> : erro || periodoInvalido ? <tr><td colSpan={6} className="empty-agenda">Não foi possível exibir as consultas.</td></tr> : visiveis.length === 0 ? <tr><td colSpan={6} className="empty-agenda">Nenhuma consulta encontrada para os filtros selecionados.</td></tr> : visiveis.map(c => <tr key={c.codigo_agendamento}><td>{formatarData(c.inicio_consulta)}</td><td>{nomesPacientes.get(c.cpf_paciente) || c.cpf_paciente}</td><td>{nomesProfissionais.get(chaveProf(c.crm, c.uf_crm)) || `${c.crm}/${c.uf_crm}`}</td><td>{nomesEspecialidades.get(c.codigo_especialidade) || `Código ${c.codigo_especialidade}`}</td><td>{c.numero_consultorio}</td><td><span className={`situacao situacao-${c.situacao}`}>{situacoes[c.situacao]}</span></td></tr>)}
      </tbody></table></div>
      <div className="table-footer"><span>{!erro && !periodoInvalido && filtradas.length ? `Mostrando ${(paginaAtual - 1) * 10 + 1}–${Math.min(paginaAtual * 10, filtradas.length)} de ${filtradas.length}` : 'Nenhuma consulta para exibir'}</span><div><button type="button" disabled={carregando || paginaAtual <= 1} onClick={() => setPagina(paginaAtual - 1)}>Anterior</button><button type="button" disabled>{paginaAtual} / {totalPaginas}</button><button type="button" disabled={carregando || paginaAtual >= totalPaginas} onClick={() => setPagina(paginaAtual + 1)}>Próxima</button></div></div>
    </section>
    <div className="dashboard-footer"><span>Período baseado no início atual da consulta · Horário de Brasília</span></div>
  </div>
}
