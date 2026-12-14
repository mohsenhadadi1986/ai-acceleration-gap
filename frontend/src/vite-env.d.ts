/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string
  readonly VITE_BASE_PATH: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}

declare module 'react-katex' {
  import type { ComponentType } from 'react'
  export const InlineMath: ComponentType<{ math: string }>
  export const BlockMath: ComponentType<{ math: string }>
}
