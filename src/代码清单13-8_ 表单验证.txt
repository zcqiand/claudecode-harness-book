// React 表单校验用 state + 条件渲染，不需要手动 add/remove class
const [errors, setErrors] = useState<Record<string, string>>({})

function validate(): boolean {
  const next: Record<string, string> = {}
  if (!amount || Number(amount) <= 0) next.amount = '金额必须为正'
  if (!reason) next.reason = '理由不能为空'
  setErrors(next)
  return Object.keys(next).length === 0
}

// JSX 里条件渲染错误信息：
{errors.amount && <span style={{ color: 'crimson' }}>{errors.amount}</span>}