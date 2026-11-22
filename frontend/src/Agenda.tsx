import { useCallback, useEffect, useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { requisicao } from './api'

type Paciente = { cpf_paciente: string; nome_paciente: string; ativo: boolean | number }
type Profissional = { crm: string; uf_crm: string; nome_prof: string; duracao_consulta: number; ativo: boolean | number }
type Especialidade = { codigo_especialidade: number; nome_especialidade: string; ativo: boolean | number }
type Consultorio = { numero_consultorio: number; descricao: string | null; ativo: boolean | number }
type Situacao = 'agendado' | 'confirmado' | 'realizado' | 'cancelado' | 'falta'
type Consulta = { codigo_agendamento: number; cpf_paciente: string; crm: string; uf_crm: string; codigo_especialidade: number; numero_consultorio: number; inicio_consulta: string; fim_consulta: string; situacao: Situacao; login_criador: string }
type Historico = { codigo_historico: number; inicio_anterior: string; fim_anterior: string; inicio_novo: string; fim_novo: string; alterado_em: string; login_operador: string }
type Formulario = { cpf: string; profissional: string; especialidade: string; consultorio: string; inicio: string; duracao: string }
type Props = { onSessaoExpirada: () => void; resumo?: boolean }
const situacoes: Record<Situacao, string> = { agendado: 'Agendado', confirmado: 'Confirmado', realizado: 'Realizado', cancelado: 'Cancelado', falta: 'Falta' }
const vazio: Formulario = { cpf: '', profissional: '', especialidade: '', consultorio: '', inicio: '', duracao: '' }
const chaveProf = (crm: string, uf: string) => `${crm}|${uf}`
const dataHoje = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Sao_Paulo', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date())
const formatarDataHora = (valor: string) => { const [data, hora] = valor.split('T'); const [ano, mes, dia] = data.split('-'); return `${dia}/${mes}/${ano} ${hora?.slice(0, 5) || ''}` }

export function Agenda({ onSessaoExpirada, resumo = false }: Props) {
  const [consultas, setConsultas] = useState<Consulta[]>([])
  const [pacientes, setPacientes] = useState<Paciente[]>([])
  const [profissionais, setProfissionais] = useState<Profissional[]>([])
  const [especialidades, setEspecialidades] = useState<Especialidade[]>([])
  const [consultorios, setConsultorios] = useState<Consultorio[]>([])
  const [vinculos, setVinculos] = useState<Especialidade[]>([])
  const [carregandoVinculos, setCarregandoVinculos] = useState(false)
  const [data, setData] = useState(dataHoje)
  const [busca, setBusca] = useState('')
  const [filtroProf, setFiltroProf] = useState('')
  const [filtroSituacao, setFiltroSituacao] = useState('')
  const [pagina, setPagina] = useState(1)
  const [carregando, setCarregando] = useState(true)
  const [salvando, setSalvando] = useState(false)
  const [erro, setErro] = useState('')
  const [aviso, setAviso] = useState('')
  const [formAberto, setFormAberto] = useState(false)
  const [formulario, setFormulario] = useState<Formulario>(vazio)
  const [selecionada, setSelecionada] = useState<Consulta | null>(null)
  const [historico, setHistorico] = useState<Historico[] | null>(null)
  const [novoInicio, setNovoInicio] = useState('')
  const [mostrarReagendamento, setMostrarReagendamento] = useState(false)

  const falhar = useCallback((falha: unknown) => {
    const mensagem = falha instanceof Error ? falha.message : 'Não foi possível concluir a operação.'
    if (mensagem === 'SESSAO_EXPIRADA') onSessaoExpirada()
    else setErro(mensagem)
  }, [onSessaoExpirada])
  const carregar = useCallback(async () => {
    setCarregando(true); setErro('')
    try {
      const [ag, pa, pr, es, co] = await Promise.all([requisicao('/agendamentos'), requisicao('/pacientes'), requisicao('/profissionais'), requisicao('/especialidades'), requisicao('/consultorios')])
      setConsultas(ag as Consulta[]); setPacientes(pa as Paciente[]); setProfissionais(pr as Profissional[]); setEspecialidades(es as Especialidade[]); setConsultorios(co as Consultorio[])
    } catch (falha) { falhar(falha) } finally { setCarregando(false) }
  }, [falhar])
  useEffect(() => { void carregar() }, [carregar])
  useEffect(() => {
    if (!formulario.profissional) { setVinculos([]); setCarregandoVinculos(false); return }
    let ativo = true
    const [crm, uf] = formulario.profissional.split('|')
    setVinculos([]); setCarregandoVinculos(true)
    requisicao(`/profissionais/${encodeURIComponent(crm)}/${encodeURIComponent(uf)}/especialidades`).then((dados) => { if (ativo) setVinculos(dados as Especialidade[]) }).catch((falha) => { if (ativo) falhar(falha) }).finally(() => { if (ativo) setCarregandoVinculos(false) })
    return () => { ativo = false }
  }, [formulario.profissional, falhar])

  const nomePaciente = (cpf: string) => pacientes.find((p) => p.cpf_paciente === cpf)?.nome_paciente || cpf
  const nomeProf = (crm: string, uf: string) => profissionais.find((p) => p.crm === crm && p.uf_crm === uf)?.nome_prof || `${crm}/${uf}`
  const nomeEspecialidade = (codigo: number) => especialidades.find((e) => e.codigo_especialidade === codigo)?.nome_especialidade || `Código ${codigo}`
  const doDia = consultas.filter((c) => c.inicio_consulta.slice(0, 10) === data)
  const filtradas = useMemo(() => {
    const termo = busca.trim().toLocaleLowerCase('pt-BR')
    return consultas.filter((c) => {
      const paciente = pacientes.find((p) => p.cpf_paciente === c.cpf_paciente)
      return c.inicio_consulta.slice(0, 10) === data && (!filtroProf || chaveProf(c.crm, c.uf_crm) === filtroProf) && (!filtroSituacao || c.situacao === filtroSituacao) && (!termo || (paciente?.nome_paciente || '').toLocaleLowerCase('pt-BR').includes(termo) || c.cpf_paciente.includes(termo.replace(/\D/g, '') || termo))
    }).sort((a, b) => a.inicio_consulta.localeCompare(b.inicio_consulta) || a.codigo_agendamento - b.codigo_agendamento)
  }, [consultas, pacientes, data, filtroProf, filtroSituacao, busca])
  useEffect(() => { setPagina(1) }, [data, filtroProf, filtroSituacao, busca])
  const totalPaginas = Math.max(1, Math.ceil(filtradas.length / 8))
  const paginaAtual = Math.min(pagina, totalPaginas)
  const visiveis = filtradas.slice((paginaAtual - 1) * 8, paginaAtual * 8)
  const profissionalSelecionado = profissionais.find((p) => chaveProf(p.crm, p.uf_crm) === formulario.profissional)

  function abrirNovo() { setFormulario(vazio); setSelecionada(null); setHistorico(null); setErro(''); setAviso(''); setFormAberto(true) }
  async function salvar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault(); setErro(''); setAviso(''); setSalvando(true)
    const profissional = profissionais.find((p) => chaveProf(p.crm, p.uf_crm) === formulario.profissional)
    if (!profissional) { setErro('Selecione um profissional.'); setSalvando(false); return }
    const dados = { cpf_paciente: formulario.cpf, crm: profissional.crm, uf_crm: profissional.uf_crm, codigo_especialidade: Number(formulario.especialidade), numero_consultorio: Number(formulario.consultorio), inicio_consulta: formulario.inicio, ...(formulario.duracao ? { duracao_minutos: Number(formulario.duracao) } : {}) }
    try {
      await requisicao('/agendamentos', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(dados) })
      setFormAberto(false); setData(formulario.inicio.slice(0, 10)); await carregar(); setAviso('Consulta agendada com sucesso.')
    } catch (falha) { falhar(falha) } finally { setSalvando(false) }
  }
  async function mudarSituacao(consulta: Consulta, acao: 'confirmar' | 'cancelar' | 'realizar' | 'falta') {
    const rotulos = { confirmar: 'Confirmar', cancelar: 'Cancelar', realizar: 'Marcar como realizada', falta: 'Registrar falta em' }
    if (!window.confirm(`${rotulos[acao]} a consulta de ${nomePaciente(consulta.cpf_paciente)}?`)) return
    setErro(''); setAviso(''); setSalvando(true)
    try { const atual = await requisicao(`/agendamentos/${consulta.codigo_agendamento}/${acao}`, { method: 'PATCH' }) as Consulta; setSelecionada(atual); await carregar(); setAviso('Situação da consulta atualizada.') }
    catch (falha) { falhar(falha) } finally { setSalvando(false) }
  }
  async function reagendar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault(); if (!selecionada) return
    setErro(''); setAviso(''); setSalvando(true)
    try {
      const atual = await requisicao(`/agendamentos/${selecionada.codigo_agendamento}/reagendar`, { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ inicio_consulta: novoInicio }) }) as Consulta
      setSelecionada(atual); setData(atual.inicio_consulta.slice(0, 10)); setMostrarReagendamento(false); setHistorico(null); await carregar(); setAviso('Consulta reagendada com sucesso.')
    } catch (falha) { falhar(falha) } finally { setSalvando(false) }
  }
  async function abrirHistorico() {
    if (!selecionada) return
    setErro(''); setSalvando(true)
    try { setHistorico(await requisicao(`/agendamentos/${selecionada.codigo_agendamento}/historico`) as Historico[]) }
    catch (falha) { falhar(falha) } finally { setSalvando(false) }
  }
  return <div className="dashboard-content agenda-page">
    <div className="page-heading patients-heading"><div><h1>{resumo ? 'Visão geral' : 'Agenda'}</h1><p>Consultas e horários da clínica</p></div><button type="button" className="primary-action" onClick={abrirNovo}>+ Novo agendamento</button></div>
    {erro && <div className="notice notice-error" role="alert">{erro}</div>}{aviso && <div className="notice notice-success" role="status">{aviso}</div>}
    {resumo && <section className="stats" aria-label="Resumo da data selecionada">{[['Consultas previstas', doDia.length], ['Confirmadas', doDia.filter(c => c.situacao === 'confirmado').length], ['Realizadas', doDia.filter(c => c.situacao === 'realizado').length], ['Canceladas', doDia.filter(c => c.situacao === 'cancelado').length]].map(([titulo, total]) => <div className="stat-card" key={titulo}><span>{titulo}</span><strong>{carregando ? '—' : total}</strong><small>Na data selecionada</small></div>)}</section>}
    {formAberto && <section className="patient-form-card" aria-labelledby="agendamento-form-title"><div className="patient-form-heading"><div><h2 id="agendamento-form-title">Novo agendamento</h2><p>Escolha os dados da consulta. Horários locais de Brasília.</p></div><button type="button" className="icon-close" aria-label="Fechar formulário" onClick={() => setFormAberto(false)}>×</button></div>
      <form className="patient-form" onSubmit={(e) => void salvar(e)}>
        <label><span>Paciente <b>*</b></span><select required value={formulario.cpf} onChange={e => setFormulario(f => ({ ...f, cpf: e.target.value }))}><option value="">Selecione um paciente</option>{pacientes.filter(p => p.ativo).map(p => <option key={p.cpf_paciente} value={p.cpf_paciente}>{p.nome_paciente} — {p.cpf_paciente}</option>)}</select></label>
        <label><span>Profissional <b>*</b></span><select required value={formulario.profissional} onChange={e => setFormulario(f => ({ ...f, profissional: e.target.value, especialidade: '' }))}><option value="">Selecione um profissional</option>{profissionais.filter(p => p.ativo).map(p => <option key={chaveProf(p.crm, p.uf_crm)} value={chaveProf(p.crm, p.uf_crm)}>{p.nome_prof} — {p.crm}/{p.uf_crm}</option>)}</select></label>
        <label><span>Especialidade <b>*</b></span><select required disabled={!formulario.profissional || carregandoVinculos} value={formulario.especialidade} onChange={e => setFormulario(f => ({ ...f, especialidade: e.target.value }))}><option value="">{carregandoVinculos ? 'Carregando...' : 'Selecione uma especialidade'}</option>{vinculos.filter(v => v.ativo).map(v => <option key={v.codigo_especialidade} value={v.codigo_especialidade}>{v.nome_especialidade}</option>)}</select>{formulario.profissional && !carregandoVinculos && !vinculos.some(v => v.ativo) && <small>Nenhuma especialidade ativa vinculada.</small>}</label>
        <label><span>Consultório <b>*</b></span><select required value={formulario.consultorio} onChange={e => setFormulario(f => ({ ...f, consultorio: e.target.value }))}><option value="">Selecione um consultório</option>{consultorios.filter(c => c.ativo).map(c => <option key={c.numero_consultorio} value={c.numero_consultorio}>{c.numero_consultorio}{c.descricao ? ` — ${c.descricao}` : ''}</option>)}</select></label>
        <label><span>Início da consulta <b>*</b></span><input required type="datetime-local" value={formulario.inicio} onChange={e => setFormulario(f => ({ ...f, inicio: e.target.value }))} /></label>
        <label><span>Duração em minutos <small>Opcional</small></span><input type="number" min="1" max="1440" step="1" value={formulario.duracao} onChange={e => setFormulario(f => ({ ...f, duracao: e.target.value }))} placeholder={profissionalSelecionado ? `Padrão: ${profissionalSelecionado.duracao_consulta} min` : 'Usar padrão do profissional'} /><small>Em branco, usa a duração padrão do profissional.</small></label>
        <div className="form-actions full-width"><button type="button" className="secondary-action" disabled={salvando} onClick={() => setFormAberto(false)}>Cancelar</button><button type="submit" className="primary-action" disabled={salvando || carregandoVinculos}>{salvando ? 'Salvando...' : 'Agendar consulta'}</button></div>
      </form></section>}
    {selecionada && <section className="patient-form-card" aria-labelledby="consulta-detalhes"><div className="patient-form-heading"><div><h2 id="consulta-detalhes">Consulta #{selecionada.codigo_agendamento}</h2><p>{nomePaciente(selecionada.cpf_paciente)} · {nomeProf(selecionada.crm, selecionada.uf_crm)}</p></div><button type="button" className="icon-close" aria-label="Fechar detalhes" onClick={() => setSelecionada(null)}>×</button></div>
      <div className="consulta-detalhes"><p><strong>Horário:</strong> {formatarDataHora(selecionada.inicio_consulta)} até {formatarDataHora(selecionada.fim_consulta)}</p><p><strong>Especialidade:</strong> {nomeEspecialidade(selecionada.codigo_especialidade)} · <strong>Consultório:</strong> {selecionada.numero_consultorio}</p><p><strong>Situação:</strong> {situacoes[selecionada.situacao]} · <strong>Criado por:</strong> {selecionada.login_criador}</p></div>
      <div className="consulta-acoes">{selecionada.situacao === 'agendado' && <button className="secondary-action" disabled={salvando} onClick={() => void mudarSituacao(selecionada, 'confirmar')}>Confirmar</button>}{['agendado', 'confirmado'].includes(selecionada.situacao) && <><button className="secondary-action" disabled={salvando} onClick={() => void mudarSituacao(selecionada, 'cancelar')}>Cancelar consulta</button><button className="secondary-action" disabled={salvando} onClick={() => void mudarSituacao(selecionada, 'realizar')}>Marcar realizada</button><button className="secondary-action" disabled={salvando} onClick={() => void mudarSituacao(selecionada, 'falta')}>Registrar falta</button><button className="secondary-action" disabled={salvando} onClick={() => { setMostrarReagendamento(!mostrarReagendamento); setNovoInicio('') }}>Reagendar</button></>}<button className="secondary-action" disabled={salvando} onClick={() => void abrirHistorico()}>Ver histórico</button></div>
      {mostrarReagendamento && <form className="patient-form" onSubmit={e => void reagendar(e)}><label><span>Novo início <b>*</b></span><input required type="datetime-local" value={novoInicio} onChange={e => setNovoInicio(e.target.value)} /><small>A duração original será mantida.</small></label><div className="form-actions"><button type="submit" className="primary-action" disabled={salvando}>Salvar novo horário</button></div></form>}
      {historico && <div className="historico-lista"><h3>Histórico de reagendamentos</h3>{historico.length === 0 ? <p>Nenhum reagendamento registrado.</p> : historico.map(h => <p key={h.codigo_historico}>De {formatarDataHora(h.inicio_anterior)}–{formatarDataHora(h.fim_anterior)} para {formatarDataHora(h.inicio_novo)}–{formatarDataHora(h.fim_novo)} · {h.login_operador} em {formatarDataHora(h.alterado_em)}</p>)}</div>}
    </section>}
    <section className="agenda-card" aria-labelledby="agenda-title"><div className="agenda-header"><div><h2 id="agenda-title">Agenda do dia</h2><span>{filtradas.length} {filtradas.length === 1 ? 'consulta' : 'consultas'}</span></div><button type="button" onClick={() => void carregar()} disabled={carregando}>Atualizar</button></div>
      <div className="agenda-filters"><label>Data<input type="date" value={data} onChange={e => setData(e.target.value)} /></label><button type="button" onClick={() => setData(dataHoje())}>Hoje</button><label>Buscar paciente<input type="search" placeholder="Nome ou CPF" value={busca} onChange={e => setBusca(e.target.value)} /></label><label>Profissional<select value={filtroProf} onChange={e => setFiltroProf(e.target.value)}><option value="">Todos os profissionais</option>{profissionais.map(p => <option key={chaveProf(p.crm, p.uf_crm)} value={chaveProf(p.crm, p.uf_crm)}>{p.nome_prof} — {p.crm}/{p.uf_crm}</option>)}</select></label><label>Situação<select value={filtroSituacao} onChange={e => setFiltroSituacao(e.target.value)}><option value="">Todas as situações</option>{Object.entries(situacoes).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label></div>
      <div className="table-scroll"><table className="agenda-lista"><thead><tr><th>Horário</th><th>Paciente</th><th>Profissional</th><th>Especialidade</th><th>Consultório</th><th>Situação</th><th>Ação</th></tr></thead><tbody>{carregando ? <tr><td colSpan={7} className="empty-agenda">Carregando agenda...</td></tr> : visiveis.length === 0 ? <tr><td colSpan={7} className="empty-agenda">{erro ? 'Não foi possível carregar a agenda.' : 'Nenhuma consulta encontrada.'}</td></tr> : visiveis.map(c => <tr key={c.codigo_agendamento}><td>{c.inicio_consulta.slice(11, 16)}</td><td>{nomePaciente(c.cpf_paciente)}</td><td>{nomeProf(c.crm, c.uf_crm)}</td><td>{nomeEspecialidade(c.codigo_especialidade)}</td><td>{c.numero_consultorio}</td><td><span className={`situacao situacao-${c.situacao}`}>{situacoes[c.situacao]}</span></td><td><button type="button" className="agenda-link" onClick={() => { setSelecionada(c); setFormAberto(false); setHistorico(null); setMostrarReagendamento(false); setErro(''); setAviso('') }}>Ver detalhes →</button></td></tr>)}</tbody></table></div>
      <div className="table-footer"><span>{filtradas.length ? `Mostrando ${(paginaAtual - 1) * 8 + 1}–${Math.min(paginaAtual * 8, filtradas.length)} de ${filtradas.length}` : 'Nenhuma consulta para exibir'}</span><div><button type="button" disabled={paginaAtual <= 1} onClick={() => setPagina(paginaAtual - 1)}>Anterior</button><button type="button" disabled>{paginaAtual} / {totalPaginas}</button><button type="button" disabled={paginaAtual >= totalPaginas} onClick={() => setPagina(paginaAtual + 1)}>Próxima</button></div></div>
    </section><div className="dashboard-footer"><span>Horários no fuso de Brasília</span><span>Clínica Vida</span></div>
  </div>
}
