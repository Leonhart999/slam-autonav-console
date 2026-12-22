import { useId, useState } from 'react'
import { LockKeyhole } from 'lucide-react'

export default function LockReasonTooltip({ reason }: { reason: string }) {
  const id = useId()
  const [hovered, setHovered] = useState(false)
  const [focused, setFocused] = useState(false)
  const [dismissed, setDismissed] = useState(false)
  const open = (hovered || focused) && !dismissed

  return (
    <div
      className="lock-reason"
      onMouseEnter={() => {
        setHovered(true)
        setDismissed(false)
      }}
      onMouseLeave={() => setHovered(false)}
    >
      <button
        type="button"
        className="lock-reason-trigger"
        aria-label="查看遥控受限原因"
        aria-describedby={open ? id : undefined}
        onFocus={() => {
          setFocused(true)
          setDismissed(false)
        }}
        onBlur={() => setFocused(false)}
        onClick={() => setDismissed(false)}
        onKeyDown={(event) => {
          if (event.key === 'Escape') setDismissed(true)
        }}
      >
        <LockKeyhole size={14} aria-hidden="true" />
        遥控受限
      </button>
      <span className="sr-only" role="status">
        {reason}
      </span>
      {open && (
        <div id={id} role="tooltip" className="lock-reason-tooltip">
          {reason}
        </div>
      )}
    </div>
  )
}
