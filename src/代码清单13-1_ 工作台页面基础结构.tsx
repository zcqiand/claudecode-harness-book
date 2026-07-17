// React 18 不写 HTML 文件——组件即 UI，由 main.tsx 挂载到 #root
import { useEffect, useState } from 'react'
import { expenseApi } from '../api/expense'
import type { ExpenseReport } from '../types'

export function Dashboard() {
  const [reports, setReports] = useState<ExpenseReport[]>([])
  const [loading, setLoading] = useState(true)