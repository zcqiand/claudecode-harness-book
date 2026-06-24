// React 用 useState 管理表单状态，不需要手动操作 DOM
// 第 13 章扩展 SubmitForm.tsx 时的形态：
import { useState } from 'react'

export function SubmitForm() {
  const [amount, setAmount] = useState('')
  const [reason, setReason] = useState('')
  // 受控组件：input 的 value 绑定 state，onChange 回写
  return (
    <input value={amount} onChange={(e) => setAmount(e.target.value)} />
  )
}