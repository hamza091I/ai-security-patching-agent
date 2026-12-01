// Reads a Server-Sent Events stream and hands each text piece to `onPiece`.
export async function streamText(path: string, onPiece: (text: string) => void, signal?: AbortSignal) {
  const response = await fetch(`/api/v1${path}`, { credentials: 'same-origin', signal, headers: { Accept: 'text/event-stream' } })
  if (!response.ok || !response.body) throw new Error('The explanation could not be loaded.')
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
  let buffer = ''
  for (;;) {
    const { value, done } = await reader.read()
    if (done) return
    buffer += value
    const events = buffer.split('\n\n')
    buffer = events.pop() ?? ''
    for (const event of events) {
      if (event.startsWith('event: done')) return
      const text = event.split('\n').filter((l) => l.startsWith('data: ')).map((l) => l.slice(6)).join('\n')
      if (text) onPiece(text)
    }
  }
}
