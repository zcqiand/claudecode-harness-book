// React 用条件渲染 + state 控制对话框，不手动 createElement
// 第 13 章扩展时的形态：
{dialogOpen && (
  <div className="overlay">
    <div className="dialog">
      <h3>审批报销单 #{selected?.id}</h3>
      <button onClick={() => handleApprove()}>通过</button>
      <button onClick={() => setDialogOpen(false)}>取消</button>
    </div>
  </div>
)}