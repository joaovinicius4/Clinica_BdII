import { useCallback, useEffect, useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { requisicao } from './api'
import { Bloqueios } from './Bloqueios'
import { Disponibilidade } from './Disponibilidade'

type Tipo = 'profissionais' | 'especialidades' | 'consultorios'
type Registro = { ativo: boolean | number; crm?: string; uf_crm?: string; nome_prof?: string; telefone?: string; email?: string | null; duracao_consulta?: number; codigo_especialidade?: number; nome_especialidade?: string; numero_consultorio?: number; descricao?: string | null }
type Campos = Record<string, string>
type Campo = { chave: string; titulo: string; tipo?: string; obrigatorio?: boolean; max?: number; min?: number; maxNumero?: number; identidade?: boolean }
type Config = { titulo: string; singular: string; campos: Campo[] }

const configs: Record<Tipo, Config> = {
  profissionais: { titulo: 'Profissionais', singular: 'profissional', campos: [
    { chave: 'nome_prof', titulo: 'Nome completo', obrigatorio: true, max: 60 },
    { chave: 'crm', titulo: 'CRM', obrigatorio: true, max: 10, identidade: true },
    { chave: 'uf_crm', titulo: 'UF do CRM', obrigatorio: true, max: 2, identidade: true },
    { chave: 'telefone', titulo: 'Telefone', obrigatorio: true, max: 20, tipo: 'tel' },
    { chave: 'email', titulo: 'E-mail', max: 60, tipo: 'email' },
    { chave: 'duracao_consulta', titulo: 'Duração padrão da consulta (minutos)', obrigatorio: true, tipo: 'number', min: 1, maxNumero: 255 },
  ] },
  especialidades: { titulo: 'Especialidades', singular: 'especialidade', campos: [
    { chave: 'codigo_especialidade', titulo: 'Código', obrigatorio: true, tipo: 'number', min: 0, maxNumero: 255, identidade: true },
    { chave: 'nome_especialidade', titulo: 'Nome da especialidade', obrigatorio: true, max: 60 },
  ] },
  consultorios: { titulo: 'Consultórios', singular: 'consultório', campos: [
    { chave: 'numero_consultorio', titulo: 'Número do consultório', obrigatorio: true, tipo: 'number', min: 0, maxNumero: 255, identidade: true },
    { chave: 'descricao', titulo: 'Descrição', max: 60 },
  ] },
}

function nome(tipo: Tipo, item: Registro) {
  return tipo === 'profissionais' ? item.nome_prof || '' : tipo === 'especialidades' ? item.nome_especialidade || '' : item.descricao || `Consultório ${item.numero_consultorio}`
}
function caminho(tipo: Tipo, item: Registro) {
  if (tipo === 'profissionais') return `/profissionais/${encodeURIComponent(item.crm || '')}/${encodeURIComponent(item.uf_crm || '')}`
  return `/${tipo}/${tipo === 'especialidades' ? item.codigo_especialidade : item.numero_consultorio}`
}

export function Cadastros({ tipo, onSessaoExpirada }: { tipo: Tipo; onSessaoExpirada: () => void }) {
  const config = configs[tipo]
  const [registros, setRegistros] = useState<Registro[]>([])
  const [busca, setBusca] = useState('')
  const [situacao, setSituacao] = useState('todos')
  const [carregando, setCarregando] = useState(true)
  const [salvando, setSalvando] = useState(false)
  const [erro, setErro] = useState('')
  const [aviso, setAviso] = useState('')
  const [formulario, setFormulario] = useState<Campos>({})
  const [editando, setEditando] = useState<Registro | null>(null)
  const [formAberto, setFormAberto] = useState(false)
  const [profissional, setProfissional] = useState<Registro | null>(null)
  const [profissionalBloqueios, setProfissionalBloqueios] = useState<Registro | null>(null)
  const [profissionalDisponibilidade, setProfissionalDisponibilidade] = useState<Registro | null>(null)
  const [especialidades, setEspecialidades] = useState<Registro[]>([])
  const [vinculos, setVinculos] = useState<Registro[]>([])
  const [especialidade, setEspecialidade] = useState('')

  const tratarFalha = useCallback((falha: unknown) => {
    const mensagem = falha instanceof Error ? falha.message : 'Não foi possível concluir a operação.'
    if (mensagem === 'SESSAO_EXPIRADA') onSessaoExpirada()
    else setErro(mensagem)
  }, [onSessaoExpirada])

  const carregar = useCallback(async () => {
    setCarregando(true); setErro('')
    try { setRegistros(await requisicao(`/${tipo}`) as Registro[]) }
    catch (falha) { tratarFalha(falha) }
    finally { setCarregando(false) }
  }, [tipo, tratarFalha])
  useEffect(() => { void carregar() }, [carregar])

  const filtrados = useMemo(() => {
    const termo = busca.trim().toLocaleLowerCase('pt-BR')
    return registros.filter((item) => {
      const texto = [nome(tipo, item), item.crm, item.uf_crm, item.codigo_especialidade, item.numero_consultorio].join(' ').toLocaleLowerCase('pt-BR')
      return texto.includes(termo) && (situacao === 'todos' || (situacao === 'ativos' ? Boolean(item.ativo) : !item.ativo))
    })
  }, [registros, busca, situacao, tipo])

  function abrirFormulario(item: Registro | null) {
    const valores: Campos = {}
    for (const campo of config.campos) valores[campo.chave] = item ? String(item[campo.chave as keyof Registro] ?? '') : ''
    setEditando(item); setFormulario(valores); setErro(''); setAviso(''); setProfissional(null); setProfissionalBloqueios(null); setProfissionalDisponibilidade(null); setFormAberto(true)
  }
  async function salvar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault(); setErro(''); setAviso(''); setSalvando(true)
    const dados: Record<string, string | number | null> = {}
    for (const campo of config.campos) {
      if (editando && campo.identidade) continue
      const valor = (formulario[campo.chave] || '').trim()
      dados[campo.chave] = campo.tipo === 'number' ? Number(valor) : campo.chave === 'email' || campo.chave === 'descricao' ? valor || null : campo.chave === 'uf_crm' ? valor.toUpperCase() : valor
    }
    try {
      await requisicao(editando ? caminho(tipo, editando) : `/${tipo}`, { method: editando ? 'PUT' : 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(dados) })
      setFormAberto(false); await carregar(); setAviso(editando ? 'Cadastro atualizado.' : 'Cadastro criado com sucesso.')
    } catch (falha) { tratarFalha(falha) } finally { setSalvando(false) }
  }
  async function executar(item: Registro, acao: 'inativar' | 'reativar' | 'excluir') {
    if (!window.confirm(`${acao === 'excluir' ? 'Excluir' : acao === 'inativar' ? 'Inativar' : 'Reativar'} ${nome(tipo, item)}?${acao === 'excluir' ? ' Essa ação não pode ser desfeita.' : ''}`)) return
    setErro(''); setAviso(''); setSalvando(true)
    try {
      await requisicao(`${caminho(tipo, item)}${acao === 'excluir' ? '' : `/${acao}`}`, { method: acao === 'excluir' ? 'DELETE' : 'PATCH' })
      await carregar(); setAviso(acao === 'excluir' ? 'Cadastro excluído.' : acao === 'inativar' ? 'Cadastro inativado.' : 'Cadastro reativado.')
      if (profissional && caminho(tipo, profissional) === caminho(tipo, item) && acao === 'excluir') setProfissional(null)
      if (profissionalBloqueios && caminho(tipo, profissionalBloqueios) === caminho(tipo, item) && acao === 'excluir') setProfissionalBloqueios(null)
      if (profissionalDisponibilidade && caminho(tipo, profissionalDisponibilidade) === caminho(tipo, item) && acao === 'excluir') setProfissionalDisponibilidade(null)
    } catch (falha) { tratarFalha(falha) } finally { setSalvando(false) }
  }
  async function abrirEspecialidades(item: Registro) {
    setErro(''); setAviso(''); setFormAberto(false); setSalvando(true); setProfissional(null); setProfissionalBloqueios(null); setProfissionalDisponibilidade(null)
    try {
      const [todas, vinculadas] = await Promise.all([requisicao('/especialidades'), requisicao(`${caminho('profissionais', item)}/especialidades`)])
      setEspecialidades(todas as Registro[]); setVinculos(vinculadas as Registro[]); setEspecialidade(''); setProfissional(item)
    } catch (falha) { tratarFalha(falha) } finally { setSalvando(false) }
  }
  async function alterarVinculo(codigo: number, remover: boolean) {
    if (!profissional) return
    if (remover && !window.confirm('Remover esta especialidade do profissional?')) return
    setErro(''); setAviso(''); setSalvando(true)
    const base = `${caminho('profissionais', profissional)}/especialidades`
    try {
      await requisicao(`${base}/${codigo}`, { method: remover ? 'DELETE' : 'POST' })
      setVinculos(await requisicao(base) as Registro[]); setEspecialidade('')
      setAviso(remover ? 'Especialidade desvinculada.' : 'Especialidade vinculada.')
    } catch (falha) { tratarFalha(falha) } finally { setSalvando(false) }
  }
  const disponiveis = especialidades.filter((e) => Boolean(e.ativo) && !vinculos.some((v) => v.codigo_especialidade === e.codigo_especialidade))

  return <div className="dashboard-content patients-page">
    <div className="patient-breadcrumb">Cadastros <span>/</span> {config.titulo}</div>
    <div className="page-heading patients-heading"><div><h1>{config.titulo}</h1><p>Consulte e gerencie os cadastros da clínica.</p></div><button className="primary-action" type="button" onClick={() => abrirFormulario(null)}>+ {tipo === 'especialidades' ? 'Nova' : 'Novo'} {config.singular}</button></div>
    {erro && <div className="notice notice-error" role="alert">{erro}</div>}
    {aviso && <div className="notice notice-success" role="status">{aviso}</div>}
    {formAberto && <section className="patient-form-card" aria-labelledby="cadastro-form-title">
      <div className="patient-form-heading"><div><h2 id="cadastro-form-title">{editando ? 'Editar' : tipo === 'especialidades' ? 'Nova' : 'Novo'} {config.singular}</h2><p>Preencha os dados para o cadastro.</p></div><button className="icon-close" type="button" onClick={() => setFormAberto(false)} aria-label="Fechar formulário">×</button></div>
      <form onSubmit={salvar} className="patient-form">
        {config.campos.map((campo) => <label key={campo.chave}><span>{campo.titulo} {campo.obrigatorio ? <b>*</b> : <small>Opcional</small>}</span><input required={campo.obrigatorio} disabled={!!editando && campo.identidade} type={campo.tipo || 'text'} maxLength={campo.max} min={campo.min} max={campo.maxNumero} step={campo.tipo === 'number' ? 1 : undefined} value={formulario[campo.chave] || ''} onChange={(e) => setFormulario((atual) => ({ ...atual, [campo.chave]: e.target.value }))} />{editando && campo.identidade && <small>Este campo identifica o cadastro e não pode ser alterado.</small>}</label>)}
        <div className="form-actions full-width"><button className="secondary-action" type="button" onClick={() => setFormAberto(false)} disabled={salvando}>Cancelar</button><button className="primary-action" type="submit" disabled={salvando}>{salvando ? 'Salvando...' : editando ? 'Salvar alterações' : 'Cadastrar'}</button></div>
      </form>
    </section>}
    {profissional && <section className="patient-form-card" aria-labelledby="vinculos-title">
      <div className="patient-form-heading"><div><h2 id="vinculos-title">Especialidades de {profissional.nome_prof}</h2><p>Gerencie as especialidades vinculadas a este profissional.</p></div><button className="icon-close" type="button" onClick={() => setProfissional(null)} aria-label="Fechar especialidades">×</button></div>
      <div className="vinculo-list">{vinculos.length === 0 ? <p>Nenhuma especialidade vinculada.</p> : vinculos.map((item) => <div className="vinculo-item" key={item.codigo_especialidade}><span>{item.nome_especialidade} {!item.ativo && '(inativa)'}</span><button type="button" className="secondary-action" disabled={salvando} onClick={() => void alterarVinculo(item.codigo_especialidade!, true)}>Desvincular</button></div>)}</div>
      <form className="vinculo-form" onSubmit={(evento) => { evento.preventDefault(); if (especialidade !== '') void alterarVinculo(Number(especialidade), false) }}><label>Adicionar especialidade<select required value={especialidade} onChange={(e) => setEspecialidade(e.target.value)}><option value="">Selecione uma especialidade</option>{disponiveis.map((item) => <option key={item.codigo_especialidade} value={item.codigo_especialidade}>{item.nome_especialidade}</option>)}</select></label><button type="submit" className="primary-action" disabled={salvando || !especialidade}>Vincular</button></form>
      {disponiveis.length === 0 && <p className="vinculo-hint">Não há especialidades ativas disponíveis para vincular.</p>}
    </section>}
    {profissionalBloqueios && <Bloqueios key={caminho('profissionais', profissionalBloqueios)} crm={profissionalBloqueios.crm || ''} uf={profissionalBloqueios.uf_crm || ''} nome={profissionalBloqueios.nome_prof || ''} onFechar={() => setProfissionalBloqueios(null)} onSessaoExpirada={onSessaoExpirada} />}
    {profissionalDisponibilidade && <Disponibilidade key={caminho('profissionais', profissionalDisponibilidade)} crm={profissionalDisponibilidade.crm || ''} uf={profissionalDisponibilidade.uf_crm || ''} nome={profissionalDisponibilidade.nome_prof || ''} onFechar={() => setProfissionalDisponibilidade(null)} onSessaoExpirada={onSessaoExpirada} />}
    <section className="patient-card" aria-labelledby="cadastro-list-title">
      <div className="patient-card-heading"><div><h2 id="cadastro-list-title">Lista de {config.titulo.toLocaleLowerCase('pt-BR')}</h2><p>Encontre e acompanhe os cadastros da clínica.</p></div><button type="button" className="secondary-action" onClick={() => void carregar()} disabled={carregando}>Atualizar</button></div>
      <div className="patient-filters"><label>Buscar<input type="search" placeholder="Buscar por nome ou identificação" value={busca} onChange={(e) => setBusca(e.target.value)} /></label><label>Situação<select value={situacao} onChange={(e) => setSituacao(e.target.value)}><option value="todos">Todas as situações</option><option value="ativos">Ativos</option><option value="inativos">Inativos</option></select></label></div>
      <div className="table-scroll"><table className="patient-table"><thead><tr><th>{tipo === 'consultorios' ? 'Consultório' : 'Nome'}</th><th>Identificação</th>{tipo === 'profissionais' && <th>Telefone / Duração</th>}<th>Situação</th><th>Ações</th></tr></thead><tbody>
        {carregando ? <tr><td colSpan={5} className="patient-empty">Carregando...</td></tr> : filtrados.length === 0 ? <tr><td colSpan={5} className="patient-empty">{erro ? 'Não foi possível carregar os dados.' : 'Nenhum cadastro encontrado.'}</td></tr> : filtrados.map((item) => <tr key={caminho(tipo, item)}><td><strong>{nome(tipo, item)}</strong>{tipo === 'profissionais' && <small>{item.email || 'E-mail não informado'}</small>}</td><td>{tipo === 'profissionais' ? `${item.crm} / ${item.uf_crm}` : tipo === 'especialidades' ? item.codigo_especialidade : item.numero_consultorio}</td>{tipo === 'profissionais' && <td>{item.telefone}<small>{item.duracao_consulta} minutos</small></td>}<td><span className={`patient-status ${item.ativo ? 'status-active' : 'status-inactive'}`}>{item.ativo ? 'Ativo' : 'Inativo'}</span></td><td><div className="row-actions"><button type="button" disabled={salvando} onClick={() => abrirFormulario(item)}>Editar</button>{tipo === 'profissionais' && <><button type="button" disabled={salvando} onClick={() => void abrirEspecialidades(item)}>Especialidades</button><button type="button" disabled={salvando} onClick={() => { setErro(''); setAviso(''); setFormAberto(false); setProfissional(null); setProfissionalDisponibilidade(null); setProfissionalBloqueios(item) }}>Férias e ausências</button><button type="button" disabled={salvando} onClick={() => { setErro(''); setAviso(''); setFormAberto(false); setProfissional(null); setProfissionalBloqueios(null); setProfissionalDisponibilidade(item) }}>Disponibilidade</button></>}<button type="button" disabled={salvando} onClick={() => void executar(item, item.ativo ? 'inativar' : 'reativar')}>{item.ativo ? 'Inativar' : 'Reativar'}</button><button type="button" className="delete-action" disabled={salvando} onClick={() => void executar(item, 'excluir')}>Excluir</button></div></td></tr>)}
      </tbody></table></div><div className="patient-list-footer">{filtrados.length} {filtrados.length === 1 ? 'cadastro encontrado' : 'cadastros encontrados'}</div>
    </section><div className="dashboard-footer"><span>Cadastros da clínica</span><span>Clínica Vida</span></div>
  </div>
}
