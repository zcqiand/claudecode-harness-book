@app.route('/expense-reports', methods=['GET'])
def list_expense_reports():
    """
    查询报销单列表
    
    Query参数:
    - status: 状态过滤
    - submitter_id: 提交人ID过滤
    - page: 页码（默认1）
    - page_size: 每页数量（默认20）
    """
    # 获取查询参数
    status = request.args.get('status')
    submitter_id = request.args.get('submitter_id')
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    
    # 构建查询
    query = ExpenseReport.query
    
    if status:
        query = query.filter(ExpenseReport.status == status)
    if submitter_id:
        query = query.filter(ExpenseReport.submitter_id == submitter_id)
    
    # 执行分页查询
    pagination = query.order_by(ExpenseReport.created_at.desc()).paginate(
        page=page, per_page=page_size, error_out=False
    )
    
    return jsonify({
        "items": [report.to_dict() for report in pagination.items],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": pagination.total,
            "total_pages": pagination.pages
        }
    }), 200