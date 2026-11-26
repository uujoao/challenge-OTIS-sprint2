import { createContext, useContext } from 'react'

export const OptionsContext = createContext(null)
export const useOptions = () => useContext(OptionsContext)
