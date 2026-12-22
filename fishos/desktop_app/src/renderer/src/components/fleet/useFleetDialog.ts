import { useEffect, useRef, type KeyboardEvent } from 'react'

/** Keep keyboard navigation in the editor, then return to the opening control. */
export function useFleetDialog(onClose: () => void, saving: boolean) {
  const ref = useRef<HTMLElement>(null)
  useEffect(() => {
    const opener = document.activeElement as HTMLElement | null
    const field =
      ref.current?.querySelector<HTMLElement>('input:not(:disabled), select') ??
      ref.current?.querySelector<HTMLElement>('button')
    field?.focus()
    return () => {
      if (opener?.isConnected) opener.focus()
    }
  }, [])
  const onKeyDown = (event: KeyboardEvent<HTMLElement>) => {
    if (event.key === 'Escape' && !saving) {
      event.preventDefault()
      event.stopPropagation()
      onClose()
    }
    if (event.key !== 'Tab') return
    const fields = Array.from(
      event.currentTarget.querySelectorAll<HTMLElement>(
        'button:not(:disabled), input:not(:disabled), select:not(:disabled), [tabindex="0"]',
      ),
    ).filter((element) => element.getClientRects().length > 0)
    const first = fields[0],
      last = fields[fields.length - 1]
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault()
      last?.focus()
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault()
      first?.focus()
    }
  }
  return { ref, onKeyDown }
}
