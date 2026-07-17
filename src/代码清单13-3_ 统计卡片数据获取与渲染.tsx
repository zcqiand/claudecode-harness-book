// React 用 useEffect + useState 替代 vanilla JS 的 fetch + innerHTML
useEffect(() => {
  expenseApi.list()
    .then(setReports)
    .catch((e: Error) => setError(e.message))
    .finally(() => setLoading(false))
}, [])

// 渲染：JSX 直接在组件里写 HTML 结构，数据绑定是声明式的
{reports.map((r) => (
  <tr key={r.id}>
    <td>{r.id}</td>
    <td>{r.applicantId}</td>
    <td>{r.amount.toFixed(2)}</td>
    <td>{r.status}</td>
  </tr>
))}