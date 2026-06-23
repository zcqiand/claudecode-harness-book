@app.route('/expense-reports', methods=['POST'])
def create_expense_report():
    """
    创建报销单
    
    请求体:
    {
        "title": "北京出差报销",
        "items": [
            {"category": "差旅", "description": "...", "amount": 553.00, "expense_date": "2024-03-15"}
        ]
    }
    """
    # 获取当前用户（简化版，实际应从认证token获取）
    submitter_id = request.json.get('submitter_id')
    if not submitter_id:
        return jsonify({
            "error": {
                "code": "MISSING_SUBMITTER",
                "message": "缺少提交人ID"
            }
        }), 400
    
    submitter = User.query.get(submitter_id)
    if not submitter:
        return jsonify({
            "error": {
                "code": "USER_NOT_FOUND",
                "message": "提交人不存在"
            }
        }), 404
    
    # 生成报销单编号
    today = datetime.utcnow().strftime('%Y%m%d')
    last_report = ExpenseReport.query.filter(
        ExpenseReport.report_number.like(f'EXP-{today}%')
    ).order_by(ExpenseReport.created_at.desc()).first()
    
    if last_report:
        last_seq = int(last_report.report_number.split('-')[-1])
        seq = last_seq + 1
    else:
        seq = 1
    report_number = f"EXP-{today}-{seq:03d}"
    
    # 创建报销单
    report = ExpenseReport(
        id=str(uuid.uuid4()),
        report_number=report_number,
        submitter_id=submitter_id,
        title=request.json['title'],
        status='draft'
    )
    db.session.add(report)
    
    # 创建报销明细
    total_amount = 0
    items_data = request.json.get('items', [])
    for item_data in items_data:
        item = ExpenseItem(
            id=str(uuid.uuid4()),
            report_id=report.id,
            category=item_data['category'],
            description=item_data.get('description', ''),
            amount=item_data['amount'],
            expense_date=datetime.strptime(item_data['expense_date'], '%Y-%m-%d').date(),
            receipt_url=item_data.get('receipt_url', '')
        )
        db.session.add(item)
        total_amount += item_data['amount']
    
    # 更新总金额
    report.total_amount = total_amount
    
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
    
    # 返回创建的报销单
    return jsonify(report.to_dict(with_items=True)), 201