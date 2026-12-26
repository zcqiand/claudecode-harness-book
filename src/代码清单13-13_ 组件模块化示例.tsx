// React 天然组件化——每个 .tsx 文件导出一个组件
// 项目结构（code/expense-reimbursement/frontend/src/）：
//   pages/Dashboard.tsx    工作台首页
//   features/submit/SubmitForm.tsx   报销单提交（第 13 章扩展）
//   features/approval/Approval.tsx   审批界面（第 13 章扩展）
//   api/expense.ts         API 封装层
//   types.ts               与后端对齐的 TS 类型
//   App.tsx                路由根（第 13 章接入 react-router）

// App.tsx 把多个页面组合：
import { Dashboard } from './pages/Dashboard'
export default function App() {
  return <Dashboard />
}