class User(Base):
    # ... (前面的字段定义不变)
    
    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "department": self.department,
            "role": self.role
        }

class ExpenseReport(Base):
    # ... (前面的字段定义不变)
    
    def to_dict(self, with_items=False):
        result = {
            "id": self.id,
            "report_number": self.report_number,
            "title": self.title,
            "total_amount": float(self.total_amount),
            "status": self.status,
            "submitter": self.submitter.to_dict() if self.submitter else None,
            "submitted_at": self.submitted_at.isoformat() + 'Z' if self.submitted_at else None,
            "created_at": self.created_at.isoformat() + 'Z' if self.created_at else None
        }
        
        if with_items:
            result["items"] = [item.to_dict() for item in self.items]
        
        return result

class ExpenseItem(Base):
    # ... (前面的字段定义不变)
    
    def to_dict(self):
        return {
            "id": self.id,
            "category": self.category,
            "description": self.description,
            "amount": float(self.amount),
            "expense_date": self.expense_date.isoformat(),
            "receipt_url": self.receipt_url
        }

class ApprovalRecord(Base):
    # ... (前面的字段定义不变)
    
    def to_dict(self):
        return {
            "id": self.id,
            "approver": self.approver.to_dict() if self.approver else None,
            "action": self.action,
            "comment": self.comment,
            "node_order": self.node_order,
            "created_at": self.created_at.isoformat() + 'Z' if self.created_at else None
        }