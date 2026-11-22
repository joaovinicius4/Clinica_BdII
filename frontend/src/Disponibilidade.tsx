import { useCallback, useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { requisicao } from './api'

type Faixa = { dia_semana: number; hora_inicio: string; hora_fim: string }
type Props = { crm: string; uf: string; nome: string; onFechar: () => void; onSessaoExpirada: () => void }
const dias = ['Segunda-feira', 'Terça-feira', 'Quarta-feira', 'Quinta-feira', 'Sexta-feira', 'Sábado', 'Domingo']
const vazio: Faixa = { dia_semana: 1, hora_inicio: '', hora_fim: '' }
const formato = /^(?:[01][0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9])?$/
const formatoFim = /^(?:(?:[01][0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9])?|24:00(?::00)?)$/
const normalizar = (valor: string) => valor.length === 5 ? `${valor}:00` : valor

export function Disponibilidade({ crm, uf, nome, onFechar, onSessaoExpirada }: Props) {
  const [faixas, setFaixas] = useState<Faixa[]>([])
  const [formulario, setFormulario] = useState<Faixa>(vazio)
  const [original, setOriginal] = useState<Faixa | null>(null)
  const [formAberto, setFormAberto] = useState(false)
  const [carregando, setCarregando] = useState(true)
  const [salvando, setSalvando] = useState(false)
  const [erro, setErro] = useState('')
  const [aviso, setAviso] = useState('')
  const base = `/disponibilidade/${encodeURIComponent(crm)}/${encodeURIComponent(uf)}`
  const endereco = (faixa: Faixa) => `${base}/${faixa.dia_semana}/${encodeURIComponent(faixa.hora_inicio)}`
  const tratarFalha = useCallback((falha: unknown) => {
    const mensagem = falha instanceof Error ? falha.message : 'Não foi possível concluir a operação.'
    if (mensagem === 'SESSAO_EXPIRADA') onSessaoExpirada()
    else setErro(mensagem)
  }, [onSessaoExpirada])
  const carregar = useCallback(async () => {
    setCarregando(true)
    try { setFaixas(await requisicao(base) as Faixa[]) }
    catch (falha) { tratarFalha(falha) }
    finally { setCarregando(false) }
  }, [base, tratarFalha])
  useEffect(() => { void carregar() }, [carregar])

  function abrirFormulario(faixa?: Faixa) {
    setErro(''); setAviso(''); setOriginal(faixa ?? null)
    setFormulario(faixa ? { dia_semana: faixa.dia_semana, hora_inicio: faixa.hora_inicio, hora_fim: faixa.hora_fim } : vazio)
    setFormAberto(true)
  }
  async function salvar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault(); setErro(''); setAviso('')
    const inicio = formulario.hora_inicio.trim()
    const fim = formulario.hora_fim.trim()
    if (!formato.test(inicio) || !formatoFim.test(fim)) { setErro('Informe horários no formato HH:MM ou HH:MM:SS. O fim pode ser 24:00.'); return }
    if (normalizar(inicio) >= normalizar(fim)) { setErro('O início deve ser anterior ao fim da faixa.'); return }
    setSalvando(true)
    try {
      await requisicao(original ? endereco(original) : base, { method: original ? 'PUT' : 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ dia_semana: formulario.dia_semana, hora_inicio: inicio, hora_fim: fim }) })
      setFormAberto(false); setAviso(original ? 'Disponibilidade atualizada.' : 'Disponibilidade cadastrada.'); await carregar()
    } catch (falha) { tratarFalha(falha) } finally { setSalvando(false) }
  }
  async function excluir(faixa: Faixa) {
    if (!window.confirm(`Excluir a disponibilidade de ${dias[faixa.dia_semana - 1]} às ${faixa.hora_inicio}?`)) return
    setErro(''); setAviso(''); setSalvando(true)
    try {
      await requisicao(endereco(faixa), { method: 'DELETE' })
      if (original?.dia_semana === faixa.dia_semana && original.hora_inicio === faixa.hora_inicio) setFormAberto(false)
      setAviso('Disponibilidade excluída.'); await carregar()
    } catch (falha) { tratarFalha(falha) } finally { setSalvando(false) }
  }
  return <section className="patient-form-card" aria-labelledby="disponibilidade-title">
    <div className="patient-form-heading"><div><h2 id="disponibilidade-title">Disponibilidade de {nome}</h2><p>Defina as faixas semanais de atendimento no horário local da clínica.</p></div><button className="icon-close" type="button" onClick={onFechar} aria-label="Fechar disponibilidade">×</button></div>
    {erro && <div className="notice notice-error bloqueio-notice" role="alert">{erro}</div>}
    {aviso && <div className="notice notice-success bloqueio-notice" role="status">{aviso}</div>}
    {!formAberto && <button type="button" className="primary-action bloqueio-novo" onClick={() => abrirFormulario()}>+ Nova faixa</button>}
    {formAberto && <form className="patient-form" onSubmit={(evento) => void salvar(evento)}>
      <label className="full-width"><span>Dia da semana <b>*</b></span><select value={formulario.dia_semana} onChange={(evento) => setFormulario((atual) => ({ ...atual, dia_semana: Number(evento.target.value) }))}>{dias.map((dia, indice) => <option key={dia} value={indice + 1}>{dia}</option>)}</select></label>
      <label><span>Início <b>*</b></span><input required placeholder="08:00" maxLength={8} value={formulario.hora_inicio} onChange={(evento) => setFormulario((atual) => ({ ...atual, hora_inicio: evento.target.value }))} /></label>
      <label><span>Fim <b>*</b></span><input required placeholder="17:00" maxLength={8} value={formulario.hora_fim} onChange={(evento) => setFormulario((atual) => ({ ...atual, hora_fim: evento.target.value }))} /><small>Use HH:MM; para o fim do dia, informe 24:00.</small></label>
      <div className="form-actions full-width"><button type="button" className="secondary-action" disabled={salvando} onClick={() => setFormAberto(false)}>Cancelar</button><button type="submit" className="primary-action" disabled={salvando}>{salvando ? 'Salvando...' : original ? 'Salvar alterações' : 'Cadastrar faixa'}</button></div>
    </form>}
    <div className="table-scroll bloqueios-tabela"><table className="patient-table"><thead><tr><th>Dia</th><th>Início</th><th>Fim</th><th>Ações</th></tr></thead><tbody>
      {carregando ? <tr><td colSpan={4} className="patient-empty">Carregando disponibilidade...</td></tr> : faixas.length === 0 ? <tr><td colSpan={4} className="patient-empty">{erro ? 'Não foi possível carregar a disponibilidade.' : 'Nenhuma faixa cadastrada.'}</td></tr> : faixas.map((faixa) => <tr key={`${faixa.dia_semana}-${faixa.hora_inicio}`}><td>{dias[faixa.dia_semana - 1]}</td><td>{faixa.hora_inicio}</td><td>{faixa.hora_fim}</td><td><div className="row-actions"><button type="button" disabled={salvando} onClick={() => abrirFormulario(faixa)}>Editar</button><button type="button" className="delete-action" disabled={salvando} onClick={() => void excluir(faixa)}>Excluir</button></div></td></tr>)}
    </tbody></table></div>
  </section>
}
