@app.route('/expense-reports/<report_id>/submit', methods=['POST'])
def submit_expense_report(report_id):
    """
    提交报销单
    
    将报销单状态从 draft 改为 submitted
    报销单必须至少有一个明细项
    """
    report = ExpenseReport.query.get(report_id)
    
    if not report:
        return jsonify({
            "error": {
                "code": "EXPENSE_NOT_FOUND",
                "message": "报销单不存在"
            }
        }), 404
    
    if report.status != 'draft':
        return jsonify({
            "error": {
                "code": "INVALID_STATUS",
                "message": f"报销单状态为 {report.status}，无法提交。只有草稿状态的报销单可以提交"
            }
        }), 400
    
    # 检查是否至少有一个明细项
    if not report.items or len(report.items) == 0:
        return jsonify({
            "error": {
                "code": "NO_ITEMS",
                "message": "报销单必须至少包含一个明细项"
            }
        }), 400
    
    # 更新状态
    report.status = 'submitted'
    report.submitted_at = datetime.utcnow()
    
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({
            "error": {
                "code": "DATABASE_ERROR",
                "message": "数据库错误",
                "detail": str(e)
            }
        }), 500
    
    return jsonify({
        "id": report.id,
        "status": report.status,
        "submitted_at": report.submitted_at.isoformat() + 'Z',
        "message": "报销单已提交，等待审批"
    }), 200