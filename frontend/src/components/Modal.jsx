import { useEffect, useRef } from 'react'

export default function Modal({ className, label, onClose, children }) {
  const ref = useRef()
  useEffect(() => { const d = ref.current; if (!d.open) d.showModal(); return () => d.close() }, [])
  return (
    <dialog ref={ref} className={className} aria-label={label} onCancel={(e) => { e.preventDefault(); onClose() }} onMouseDown={(e) => { if (e.target === ref.current) onClose() }}>
      <div className="modalbody"><button className="close" aria-label="Close" onClick={onClose}>×</button>{children}</div>
    </dialog>
  )
}
