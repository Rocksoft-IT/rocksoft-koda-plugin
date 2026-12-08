export type RsResultMode = 'hidden' | 'shown'

declare module 'claude-code' {
  interface PluginState {
    'rocksoft-koda': { isShown: boolean }
  }
}
