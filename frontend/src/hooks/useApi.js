import { useCallback, useEffect, useState } from 'react'

/**
 * Busca dados na API e atualiza automaticamente ("tempo real" por polling).
 * A função `fetcher` precisa ser estável (api.algo ou useCallback).
 */
export function useApi(fetcher, interval = 15000) {
  const [state, setState] = useState({ data: null, error: null })
  const [version, setVersion] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    let timer

    async function load() {
      try {
        const data = await fetcher(controller.signal)
        if (!controller.signal.aborted) setState({ data, error: null })
      } catch (error) {
        if (!controller.signal.aborted) {
          // Mantém os últimos dados na tela e mostra o aviso de erro
          setState((previous) => ({ ...previous, error: error.message }))
        }
      }
      if (!controller.signal.aborted) timer = setTimeout(load, interval)
    }

    load()
    return () => {
      controller.abort()
      clearTimeout(timer)
    }
  }, [fetcher, interval, version])

  const reload = useCallback(() => setVersion((current) => current + 1), [])
  return { ...state, reload }
}
