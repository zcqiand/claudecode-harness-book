@app.route('/expense-reports/<report_id>', methods=['GET'])
def get_expense_report(report_id):
    """
    查询单个报销单详情
    
    包含报销单信息、明细、审批记录
    """
    report = ExpenseReport.query.get(report_id)
    
    if not report:
        return jsonify({
            "error": {
                "code": "EXPENSE_NOT_FOUND",
                "message": "报销单不存在"
            }
        }), 404
    
    return jsonify(report.to_dict(with_items=True, with_approvals=True)), 200