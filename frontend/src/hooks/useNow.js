import { useEffect, useState } from 'react'

/** Relógio que se atualiza sozinho, para os contadores de SLA. */
export function useNow(interval = 15000) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), interval)
    return () => clearInterval(timer)
  }, [interval])
  return now
}
