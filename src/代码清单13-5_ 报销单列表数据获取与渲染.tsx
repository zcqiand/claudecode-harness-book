// API 调用集中在 src/api/expense.ts，组件不直接 fetch
{reports.length === 0 ? (
  <p>暂无报销单</p>
) : (
  <table>
    <thead><tr><th>ID</th><th>申请人</th><th>金额</th><th>状态</th></tr></thead>
    <tbody>
      {reports.map((r) => (
        <tr key={r.id}>
          <td>{r.id}</td>
          <td>{r.applicantId}</td>
          <td>{r.amount.toFixed(2)}</td>
          <td>{r.status}</td>
        </tr>
      ))}
    </tbody>
  </table>
)}