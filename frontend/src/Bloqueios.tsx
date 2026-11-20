import { useCallback, useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { requisicao } from './api'

type Bloqueio = { inicio_bloqueio: string; fim_bloqueio: string; motivo: string }
type Props = { crm: string; uf: string; nome: string; onFechar: () => void; onSessaoExpirada: () => void }
const vazio: Bloqueio = { inicio_bloqueio: '', fim_bloqueio: '', motivo: '' }

function formatarData(valor: string) {
  const [data, hora] = valor.split('T')
  const [ano, mes, dia] = data.split('-')
  return `${dia}/${mes}/${ano} às ${hora || ''}`
}

export function Bloqueios({ crm, uf, nome, onFechar, onSessaoExpirada }: Props) {
  const [bloqueios, setBloqueios] = useState<Bloqueio[]>([])
  const [formulario, setFormulario] = useState<Bloqueio>(vazio)
  const [inicioOriginal, setInicioOriginal] = useState<string | null>(null)
  const [formAberto, setFormAberto] = useState(false)
  const [carregando, setCarregando] = useState(true)
  const [salvando, setSalvando] = useState(false)
  const [erro, setErro] = useState('')
  const [aviso, setAviso] = useState('')
  const base = `/profissionais/${encodeURIComponent(crm)}/${encodeURIComponent(uf)}/bloqueios`

  const tratarFalha = useCallback((falha: unknown) => {
    const mensagem = falha instanceof Error ? falha.message : 'Não foi possível concluir a operação.'
    if (mensagem === 'SESSAO_EXPIRADA') onSessaoExpirada()
    else setErro(mensagem)
  }, [onSessaoExpirada])

  const carregar = useCallback(async () => {
    setCarregando(true)
    try { setBloqueios(await requisicao(base) as Bloqueio[]) }
    catch (falha) { tratarFalha(falha) }
    finally { setCarregando(false) }
  }, [base, tratarFalha])
  useEffect(() => { void carregar() }, [carregar])

  function abrirFormulario(bloqueio?: Bloqueio) {
    setErro(''); setAviso('')
    setInicioOriginal(bloqueio?.inicio_bloqueio ?? null)
    setFormulario(bloqueio ? { inicio_bloqueio: bloqueio.inicio_bloqueio, fim_bloqueio: bloqueio.fim_bloqueio, motivo: bloqueio.motivo } : vazio)
    setFormAberto(true)
  }
  async function salvar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault(); setErro(''); setAviso('')
    const normalizar = (valor: string) => valor.length === 16 ? `${valor}:00` : valor
    if (normalizar(formulario.inicio_bloqueio) >= normalizar(formulario.fim_bloqueio)) { setErro('O início deve ser anterior ao fim do bloqueio.'); return }
    const motivo = formulario.motivo.trim()
    if (!motivo) { setErro('Informe o motivo do bloqueio.'); return }
    setSalvando(true)
    try {
      await requisicao(inicioOriginal === null ? base : `${base}/${encodeURIComponent(inicioOriginal)}`, {
        method: inicioOriginal === null ? 'POST' : 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...formulario, motivo }),
      })
      setFormAberto(false)
      setAviso(inicioOriginal === null ? 'Bloqueio cadastrado.' : 'Bloqueio atualizado.')
      await carregar()
    } catch (falha) { tratarFalha(falha) } finally { setSalvando(false) }
  }
  async function excluir(bloqueio: Bloqueio) {
    if (!window.confirm(`Excluir o bloqueio de ${formatarData(bloqueio.inicio_bloqueio)}?`)) return
    setErro(''); setAviso(''); setSalvando(true)
    try {
      await requisicao(`${base}/${encodeURIComponent(bloqueio.inicio_bloqueio)}`, { method: 'DELETE' })
      if (inicioOriginal === bloqueio.inicio_bloqueio) setFormAberto(false)
      setAviso('Bloqueio excluído.')
      await carregar()
    } catch (falha) { tratarFalha(falha) } finally { setSalvando(false) }
  }

  return <section className="patient-form-card" aria-labelledby="bloqueios-title">
    <div className="patient-form-heading"><div><h2 id="bloqueios-title">Férias e ausências de {nome}</h2><p>Cadastre períodos em que o profissional estará indisponível. Horários locais da clínica.</p></div><button className="icon-close" type="button" onClick={onFechar} aria-label="Fechar bloqueios">×</button></div>
    {erro && <div className="notice notice-error bloqueio-notice" role="alert">{erro}</div>}
    {aviso && <div className="notice notice-success bloqueio-notice" role="status">{aviso}</div>}
    {!formAberto && <button type="button" className="primary-action bloqueio-novo" onClick={() => abrirFormulario()}>+ Novo bloqueio</button>}
    {formAberto && <form className="patient-form" onSubmit={(evento) => void salvar(evento)}>
      <label><span>Início <b>*</b></span><input type="datetime-local" step="1" required value={formulario.inicio_bloqueio} onChange={(evento) => setFormulario((atual) => ({ ...atual, inicio_bloqueio: evento.target.value }))} /></label>
      <label><span>Fim <b>*</b></span><input type="datetime-local" step="1" required value={formulario.fim_bloqueio} onChange={(evento) => setFormulario((atual) => ({ ...atual, fim_bloqueio: evento.target.value }))} /></label>
      <label className="full-width"><span>Motivo <b>*</b></span><input required maxLength={60} value={formulario.motivo} placeholder="Ex.: férias ou ausência" onChange={(evento) => setFormulario((atual) => ({ ...atual, motivo: evento.target.value }))} /></label>
      <div className="form-actions full-width"><button type="button" className="secondary-action" disabled={salvando} onClick={() => setFormAberto(false)}>Cancelar</button><button type="submit" className="primary-action" disabled={salvando}>{salvando ? 'Salvando...' : inicioOriginal === null ? 'Cadastrar bloqueio' : 'Salvar alterações'}</button></div>
    </form>}
    <div className="table-scroll bloqueios-tabela"><table className="patient-table"><thead><tr><th>Início</th><th>Fim</th><th>Motivo</th><th>Ações</th></tr></thead><tbody>
      {carregando ? <tr><td colSpan={4} className="patient-empty">Carregando bloqueios...</td></tr> : bloqueios.length === 0 ? <tr><td colSpan={4} className="patient-empty">{erro ? 'Não foi possível carregar os bloqueios.' : 'Nenhum bloqueio cadastrado.'}</td></tr> : bloqueios.map((bloqueio) => <tr key={bloqueio.inicio_bloqueio}><td>{formatarData(bloqueio.inicio_bloqueio)}</td><td>{formatarData(bloqueio.fim_bloqueio)}</td><td>{bloqueio.motivo}</td><td><div className="row-actions"><button type="button" disabled={salvando} onClick={() => abrirFormulario(bloqueio)}>Editar</button><button type="button" className="delete-action" disabled={salvando} onClick={() => void excluir(bloqueio)}>Excluir</button></div></td></tr>)}
    </tbody></table></div>
  </section>
}
