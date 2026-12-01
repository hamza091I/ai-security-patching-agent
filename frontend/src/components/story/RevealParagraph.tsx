import { useScrollProgress } from '../../hooks/useScrollProgress'

/** A statement that lights up word by word as it scrolls through the screen. */
export function RevealParagraph({ text }: { text: string }) {
  const { ref, progress } = useScrollProgress<HTMLParagraphElement>()
  const words = text.split(' ')
  // Fully lit by the time the paragraph is a little above the middle of the screen.
  const lit = Math.round(Math.min(1, progress / 0.55) * words.length)
  return (
    <p ref={ref} className="reveal-text" aria-label={text}>
      {words.map((word, i) => <span key={i} aria-hidden className={i < lit ? '' : 'dim'}>{word} </span>)}
    </p>
  )
}
