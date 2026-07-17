// 表单提交调 expenseApi.create，不需要手动构造 FormData
async function handleSubmit(e: React.FormEvent) {
  e.preventDefault()
  if (!validate()) return
  try {
    await expenseApi.create({
      applicantId: 1,
      amount: Number(amount),
      reason,
    })
    // 成功后刷新列表或跳转
  } catch (err) {
    setError((err as Error).message)
  }
}