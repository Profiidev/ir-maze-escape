import { addSyncMethod } from '@slidev/client'
import { defineAppSetup } from '@slidev/types'

// Lets several devices follow each other in the built deck, through serve.mjs.
// The dev server has its own sync.
export default defineAppSetup(({ router }) => {
  if (__SLIDEV_HAS_SERVER__)
    return

  const url = `${import.meta.env.BASE_URL}sync`
  const me = Math.random().toString(36).slice(2)
  let joined = false
  const listeners = new Map<string, (data: any) => void>()

  addSyncMethod({
    init(key, onUpdate) {
      listeners.set(key, onUpdate)

      // one request at a time, always with the latest state, so updates cannot overtake each other
      let next: string | undefined
      let busy = false
      const flush = async () => {
        if (busy)
          return
        busy = true
        while (next) {
          const body = next
          next = undefined
          await fetch(`${url}?id=${me}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body }).catch(() => {})
        }
        busy = false
      }
      return (state, updating) => {
        // before joining, only a real position may go out, never the default "slide 1" state
        if (updating || (!joined && !('lastUpdate' in state)))
          return
        next = JSON.stringify({ key, state })
        flush()
      }
    },
  })

  // Slidev ignores updates until the first slide is settled, so join late: the server then
  // replays the current position. The delay lets an explicit slide URL publish itself first.
  router.isReady().then(() => setTimeout(() => {
    joined = true
    new EventSource(`${url}?id=${me}`).onmessage = (e) => {
      const { key, state } = JSON.parse(e.data)
      listeners.get(key)?.(state)
    }
  }, 300))
})
