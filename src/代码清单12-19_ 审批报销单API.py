@app.route('/expense-reports/<report_id>/approve', methods=['POST'])
@app.route('/expense-reports/<report_id>/reject', methods=['POST'])
def approve_expense_report(report_id):
    """
    审批报销单
    
    POST /expense-reports/{id}/approve - 审批通过
    POST /expense-reports/{id}/reject - 审批拒绝
    
    请求体:
    {
        "approver_id": "审批人ID",
        "comment": "审批意见（可选）"
    }
    """
    report = ExpenseReport.query.get(report_id)
    
    if not report:
        return jsonify({
            "error": {
                "code": "EXPENSE_NOT_FOUND",
                "message": "报销单不存在"
            }
        }), 404
    
    if report.status != 'submitted':
        return jsonify({
            "error": {
                "code": "INVALID_STATUS",
                "message": f"报销单状态为 {report.status}，无法审批。只有已提交的报销单可以审批"
            }
        }), 400
    
    # 获取请求数据
    approver_id = request.json.get('approver_id')
    comment = request.json.get('comment', '')
    
    if not approver_id:
        return jsonify({
            "error": {
                "code": "MISSING_APPROVER",
                "message": "缺少审批人ID"
            }
        }), 400
    
    approver = User.query.get(approver_id)
    if not approver:
        return jsonify({
            "error": {
                "code": "USER_NOT_FOUND",
                "message": "审批人不存在"
            }
        }), 404
    
    # 判断是审批通过还是拒绝
    is_approve = request.path.endswith('/approve')
    action = 'approve' if is_approve else 'reject'
    
    # 确定新状态
    new_status = 'approved' if is_approve else 'rejected'
    
    # 创建审批记录
    approval_record = ApprovalRecord(
        id=str(uuid.uuid4()),
        report_id=report.id,
        approver_id=approver_id,
        action=action,
        comment=comment,
        node_order=len(report.approval_records) + 1
    )
    db.session.add(approval_record)
    
    # 更新报销单状态
    report.status = new_status
    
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
        "approval_record": approval_record.to_dict(),
        "message": "审批已完成"
    }), 200