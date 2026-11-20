import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { createRoot } from 'react-dom/client'
import './styles.css'
import { Dashboard } from './Dashboard'

export function BrandIcon({ className = '' }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 88 88" fill="none" aria-hidden="true">
      <path d="M30 11C30 5 33 2 39 2h11c6 0 9 3 9 9v15h15c6 0 9 3 9 9v11c0 6-3 9-9 9H59v15c0 6-3 9-9 9H39c-6 0-9-3-9-9V55H15c-6 0-9-3-9-9V35c0-6 3-9 9-9h15V11Z" fill="#F7FFFC" />
      <path d="M50 45c-2-12 6-19 15-16 6 2 9 8 8 15-1 10-8 19-22 29-11-8-17-17-16-26 1-9 9-13 15-2Z" fill="#92D6AC" />
      <path d="M49 67c1-15 7-23 18-26-3 12-8 21-18 26Z" fill="#00694D" />
      <path d="M48 67C38 59 37 51 40 46c2-4 6-4 9-1 3-6 9-9 15-7-10 4-15 13-16 29Z" fill="#004B39" />
    </svg>
  )
}

function App() {
  const [login, setLogin] = useState('')
  const [senha, setSenha] = useState('')
  const [erro, setErro] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [usuario, setUsuario] = useState<string | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    fetch('/api/autenticacao/me', { credentials: 'same-origin', signal: controller.signal })
      .then((resposta) => resposta.ok ? resposta.json() : null)
      .then((dados: { nome_usuario: string } | null) => { if (dados) setUsuario(dados.nome_usuario) })
      .catch(() => {})
    return () => controller.abort()
  }, [])

  async function entrar(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setErro('')
    setEnviando(true)
    try {
      const resposta = await fetch('/api/autenticacao/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'same-origin',
        body: JSON.stringify({ login, senha }),
      })
      if (resposta.status === 401) {
        setErro('Login ou senha inválidos. Confira seus dados e tente novamente.')
        return
      }
      if (!resposta.ok) throw new Error('Falha ao entrar')
      const dados = await resposta.json() as { nome_usuario: string }
      setSenha('')
      setUsuario(dados.nome_usuario)
    } catch {
      setErro('Não foi possível conectar à clínica. Confira se o backend está em execução.')
    } finally {
      setEnviando(false)
    }
  }

  async function sair() {
    setErro('')
    try {
      const resposta = await fetch('/api/autenticacao/logout', { method: 'POST', credentials: 'same-origin' })
      if (!resposta.ok && resposta.status !== 401) throw new Error('Falha ao sair')
      setUsuario(null)
      setLogin('')
    } catch {
      setErro('Não foi possível encerrar a sessão. Tente novamente.')
    }
  }

  if (usuario) return <Dashboard nome={usuario} onSair={sair} erro={erro} onSessaoExpirada={() => { setUsuario(null); setErro('Sua sessão terminou. Entre novamente.') }} />

  return (
    <main className="login-page">
      <section className="welcome" aria-label="Clínica Vida">
        <div className="brand"><BrandIcon className="brand-icon" /><span>Clínica<span className="brand-light">Vida</span></span></div>
        <div className="welcome-copy">
          <h1>Cuidar começa<br />com uma boa<br />recepção.</h1>
          <p>Uma agenda organizada. Uma equipe conectada.<br />Mais tempo para acolher cada paciente.</p>
        </div>
        <div className="welcome-footer"><span className="tag">RECEPÇÃO&nbsp; / &nbsp;GESTÃO CLÍNICA</span><p>Organização que faz bem.</p></div>
      </section>
      <section className="login-panel" aria-labelledby="login-title">
        <div className="panel-inner">
          <BrandIcon className="hero-icon" />
          <div className="intro"><h2 id="login-title">Bem-vindo de volta</h2><p>{usuario ? `Olá, ${usuario}. Seu acesso foi confirmado.` : 'Entre para acessar a recepção da Clínica Vida.'}</p></div>
          {usuario ? (
            <div className="success" role="status"><p>Você entrou na Clínica Vida.</p><button type="button" onClick={sair}>Sair</button>{erro && <p className="error" role="alert">{erro}</p>}</div>
          ) : (
            <form className="login-form" onSubmit={entrar}>
              <label htmlFor="login">Usuário</label>
              <input id="login" name="login" autoComplete="username" placeholder="Informe seu usuário" value={login} onChange={(event) => setLogin(event.target.value)} required />
              <label htmlFor="senha">Senha</label>
              <input id="senha" name="senha" type="password" autoComplete="current-password" placeholder="Digite sua senha" value={senha} onChange={(event) => setSenha(event.target.value)} required />
              {erro && <p className="error" role="alert">{erro}</p>}
              <button type="submit" disabled={enviando}>{enviando ? 'Entrando...' : 'Entrar'}</button>
            </form>
          )}
          <div className="panel-note"><p>Acesso à recepção</p><span>Entre com seu usuário e senha cadastrados.</span></div>
        </div>
      </section>
    </main>
  )
}

createRoot(document.getElementById('root')!).render(<App />)
