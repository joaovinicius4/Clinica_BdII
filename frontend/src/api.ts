export async function requisicao(caminho: string, opcoes?: RequestInit) {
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
    if (resposta.status === 422) throw new Error('Confira os dados informados e tente novamente.')
    throw new Error('Não foi possível concluir a operação. Tente novamente.')
  }
  return resposta.status === 204 ? null : resposta.json()
}
