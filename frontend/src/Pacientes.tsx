import { useCallback, useEffect, useMemo, useState } from 'react'
import type { FormEvent } from 'react'

type Paciente = { cpf_paciente: string; nome_paciente: string; data_nascimento: string; telefone: string; email: string | null; ativo: boolean | number }
type Formulario = { cpf_paciente: string; nome_paciente: string; data_nascimento: string; telefone: string; email: string }
type Props = { onSessaoExpirada: () => void }
const vazio: Formulario = { cpf_paciente: '', nome_paciente: '', data_nascimento: '', telefone: '', email: '' }

function formatarCpf(cpf: string) {
  const digitos = cpf.replace(/\D/g, '')
  return digitos.length === 11 ? digitos.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4') : cpf
}

function dataBrasileira(data: string) {
  const [ano, mes, dia] = data.slice(0, 10).split('-')
  return ano && mes && dia ? `${dia}/${mes}/${ano}` : data
}

async function requisicao(caminho: string, opcoes?: RequestInit) {
  let resposta: Response
  try {
    resposta = await fetch(`/api${caminho}`, { credentials: 'same-origin', ...opcoes })
  } catch {
    throw new Error('Não foi possível conectar ao servidor. Verifique se o backend está em execução.')
  }
  if (resposta.status === 401) throw new Error('SESSAO_EXPIRADA')
  if (!resposta.ok) {
    const dados: unknown = await resposta.json().catch(() => null)
    const detail = dados && typeof dados === 'object' && 'detail' in dados ? dados.detail : null
    if (typeof detail === 'string') throw new Error(detail)
    if (resposta.status === 422) throw new Error('Confira os campos informados. O CPF deve ser válido e o telefone deve conter somente números e separadores usuais.')
    throw new Error('Não foi possível concluir a operação. Tente novamente.')
  }
  return resposta.status === 204 ? null : resposta.json()
}

export function Pacientes({ onSessaoExpirada }: Props) {
  const [pacientes, setPacientes] = useState<Paciente[]>([])
  const [busca, setBusca] = useState('')
  const [situacao, setSituacao] = useState('todos')
  const [carregando, setCarregando] = useState(true)
  const [salvando, setSalvando] = useState(false)
  const [erro, setErro] = useState('')
  const [aviso, setAviso] = useState('')
  const [formulario, setFormulario] = useState<Formulario>(vazio)
  const [editando, setEditando] = useState<Paciente | null>(null)
  const [formAberto, setFormAberto] = useState(false)

  const carregar = useCallback(async () => {
    setCarregando(true)
    setErro('')
    try {
      const dados = await requisicao('/pacientes') as Paciente[]
      setPacientes(dados)
    } catch (falha) {
      const mensagem = falha instanceof Error ? falha.message : 'Não foi possível carregar os pacientes.'
      if (mensagem === 'SESSAO_EXPIRADA') onSessaoExpirada()
      else setErro(mensagem)
    } finally { setCarregando(false) }
  }, [onSessaoExpirada])

  useEffect(() => { void carregar() }, [carregar])
  const filtrados = useMemo(() => {
    const termo = busca.trim().toLocaleLowerCase('pt-BR')
    const numeros = termo.replace(/\D/g, '')
    return pacientes.filter((p) => {
      const corresponde = !termo || p.nome_paciente.toLocaleLowerCase('pt-BR').includes(termo) || (numeros.length > 0 && p.cpf_paciente.includes(numeros))
      return corresponde && (situacao === 'todos' || (situacao === 'ativos' ? Boolean(p.ativo) : !p.ativo))
    })
  }, [pacientes, busca, situacao])

  function abrirNovo() { setEditando(null); setFormulario(vazio); setErro(''); setAviso(''); setFormAberto(true) }
  function abrirEdicao(paciente: Paciente) {
    setEditando(paciente)
    setFormulario({ ...paciente, email: paciente.email ?? '' })
    setErro(''); setAviso(''); setFormAberto(true)
  }
  function alterar(campo: keyof Formulario, valor: string) { setFormulario((atual) => ({ ...atual, [campo]: valor })) }
  function tratarFalha(falha: unknown) {
    const mensagem = falha instanceof Error ? falha.message : 'Não foi possível concluir a operação.'
    if (mensagem === 'SESSAO_EXPIRADA') onSessaoExpirada()
    else setErro(mensagem)
  }
  async function salvar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault()
    setErro(''); setAviso(''); setSalvando(true)
    const dados = { nome_paciente: formulario.nome_paciente.trim(), data_nascimento: formulario.data_nascimento, telefone: formulario.telefone.trim(), email: formulario.email.trim() || null }
    try {
      await requisicao(editando ? `/pacientes/${encodeURIComponent(editando.cpf_paciente)}` : '/pacientes', {
        method: editando ? 'PUT' : 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(editando ? dados : { ...dados, cpf_paciente: formulario.cpf_paciente.trim() }),
      })
      setFormAberto(false)
      await carregar()
      setAviso(editando ? 'Dados do paciente atualizados.' : 'Paciente cadastrado com sucesso.')
    } catch (falha) { tratarFalha(falha) } finally { setSalvando(false) }
  }
  async function executar(paciente: Paciente, acao: 'inativar' | 'reativar' | 'excluir') {
    const texto = acao === 'excluir' ? `Excluir ${paciente.nome_paciente}? Essa ação não pode ser desfeita.` : `${acao === 'inativar' ? 'Inativar' : 'Reativar'} ${paciente.nome_paciente}?`
    if (!window.confirm(texto)) return
    setErro(''); setAviso(''); setSalvando(true)
    try {
      await requisicao(`/pacientes/${encodeURIComponent(paciente.cpf_paciente)}${acao === 'excluir' ? '' : `/${acao}`}`, { method: acao === 'excluir' ? 'DELETE' : 'PATCH' })
      await carregar()
      setAviso(acao === 'excluir' ? 'Paciente excluído.' : acao === 'inativar' ? 'Paciente inativado.' : 'Paciente reativado.')
    } catch (falha) { tratarFalha(falha) } finally { setSalvando(false) }
  }

  return (
    <div className="dashboard-content patients-page">
      <div className="patient-breadcrumb">Cadastros <span>/</span> Pacientes</div>
      <div className="page-heading patients-heading"><div><h1>Pacientes</h1><p>Consulte e gerencie os pacientes da clínica.</p></div><button className="primary-action" type="button" onClick={abrirNovo}>+ Novo paciente</button></div>
      {erro && <div className="notice notice-error" role="alert">{erro}</div>}
      {aviso && <div className="notice notice-success" role="status">{aviso}</div>}
      {formAberto && <section className="patient-form-card" aria-labelledby="patient-form-title">
        <div className="patient-form-heading"><div><h2 id="patient-form-title">{editando ? 'Editar paciente' : 'Novo paciente'}</h2><p>Preencha os dados para o cadastro.</p></div><button className="icon-close" type="button" onClick={() => setFormAberto(false)} aria-label="Fechar formulário">×</button></div>
        <form onSubmit={salvar} className="patient-form">
          <label><span>Nome completo <b>*</b></span><input autoFocus required maxLength={60} value={formulario.nome_paciente} onChange={(e) => alterar('nome_paciente', e.target.value)} placeholder="Nome do paciente" /></label>
          <label><span>CPF <b>*</b></span><input required disabled={!!editando} maxLength={14} value={formulario.cpf_paciente} onChange={(e) => alterar('cpf_paciente', e.target.value)} placeholder="000.000.000-00" inputMode="numeric" />{editando && <small>O CPF identifica o cadastro e não pode ser alterado.</small>}</label>
          <label><span>Data de nascimento <b>*</b></span><input required type="date" value={formulario.data_nascimento} onChange={(e) => alterar('data_nascimento', e.target.value)} /></label>
          <label><span>Telefone <b>*</b></span><input required maxLength={20} value={formulario.telefone} onChange={(e) => alterar('telefone', e.target.value)} placeholder="(00) 00000-0000" inputMode="tel" /></label>
          <label className="full-width"><span>E-mail <small>Opcional</small></span><input type="email" maxLength={60} value={formulario.email} onChange={(e) => alterar('email', e.target.value)} placeholder="nome@exemplo.com" /></label>
          <div className="form-actions full-width"><button className="secondary-action" type="button" onClick={() => setFormAberto(false)} disabled={salvando}>Cancelar</button><button className="primary-action" type="submit" disabled={salvando}>{salvando ? 'Salvando...' : editando ? 'Salvar alterações' : 'Cadastrar paciente'}</button></div>
        </form>
      </section>}
      <section className="patient-card" aria-labelledby="patient-list-title">
        <div className="patient-card-heading"><div><h2 id="patient-list-title">Lista de pacientes</h2><p>Encontre e acompanhe os cadastros da clínica.</p></div><button type="button" className="secondary-action" onClick={() => void carregar()} disabled={carregando}>Atualizar</button></div>
        <div className="patient-filters"><label>Buscar paciente<input type="search" placeholder="Buscar por nome ou CPF" value={busca} onChange={(e) => setBusca(e.target.value)} /></label><label>Situação<select value={situacao} onChange={(e) => setSituacao(e.target.value)}><option value="todos">Todas as situações</option><option value="ativos">Ativos</option><option value="inativos">Inativos</option></select></label></div>
        <div className="table-scroll"><table className="patient-table"><thead><tr><th>Paciente</th><th>CPF</th><th>Nascimento</th><th>Telefone</th><th>Situação</th><th>Ações</th></tr></thead><tbody>
          {carregando ? <tr><td colSpan={6} className="patient-empty">Carregando pacientes...</td></tr> : filtrados.length === 0 ? <tr><td colSpan={6} className="patient-empty">{erro ? 'Não foi possível carregar os dados.' : 'Nenhum paciente encontrado.'}</td></tr> : filtrados.map((p) => <tr key={p.cpf_paciente}><td><strong>{p.nome_paciente}</strong><small>{p.email || 'E-mail não informado'}</small></td><td>{formatarCpf(p.cpf_paciente)}</td><td>{dataBrasileira(p.data_nascimento)}</td><td>{p.telefone}</td><td><span className={`patient-status ${p.ativo ? 'status-active' : 'status-inactive'}`}>{p.ativo ? 'Ativo' : 'Inativo'}</span></td><td><div className="row-actions"><button type="button" onClick={() => abrirEdicao(p)} disabled={salvando}>Editar</button><button type="button" onClick={() => void executar(p, p.ativo ? 'inativar' : 'reativar')} disabled={salvando}>{p.ativo ? 'Inativar' : 'Reativar'}</button><button type="button" className="delete-action" onClick={() => void executar(p, 'excluir')} disabled={salvando}>Excluir</button></div></td></tr>)}
        </tbody></table></div>
        <div className="patient-list-footer">{filtrados.length} {filtrados.length === 1 ? 'paciente encontrado' : 'pacientes encontrados'}</div>
      </section>
      <div className="dashboard-footer"><span>Cadastros da clínica</span><span>Clínica Vida</span></div>
    </div>
  )
}
