from sqlalchemy import Column, String, DECIMAL, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(50), nullable=False, unique=True)
    email = Column(String(100), nullable=False, unique=True)
    department = Column(String(100))
    role = Column(String(20), nullable=False, default='employee')
    manager_id = Column(String(36), ForeignKey('users.id'))
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    submitted_reports = relationship('ExpenseReport', back_populates='submitter')
    approvals = relationship('ApprovalRecord', back_populates='approver')

class ExpenseReport(Base):
    __tablename__ = 'expense_reports'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    report_number = Column(String(50), nullable=False, unique=True)
    submitter_id = Column(String(36), ForeignKey('users.id'), nullable=False)
    title = Column(String(200), nullable=False)
    total_amount = Column(DECIMAL(12, 2), nullable=False, default=0)
    status = Column(String(20), nullable=False, default='draft')
    submitted_at = Column(TIMESTAMP)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    submitter = relationship('User', back_populates='submitted_reports')
    items = relationship('ExpenseItem', back_populates='report', cascade='all, delete-orphan')
    approval_records = relationship('ApprovalRecord', back_populates='report', cascade='all, delete-orphan')

class ExpenseItem(Base):
    __tablename__ = 'expense_items'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    report_id = Column(String(36), ForeignKey('expense_reports.id', ondelete='CASCADE'), nullable=False)
    category = Column(String(50), nullable=False)
    description = Column(String(500))
    amount = Column(DECIMAL(12, 2), nullable=False)
    expense_date = Column(Date, nullable=False)
    receipt_url = Column(String(500))
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    
    # 关联关系
    report = relationship('ExpenseReport', back_populates='items')

class ApprovalRecord(Base):
    __tablename__ = 'approval_records'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    report_id = Column(String(36), ForeignKey('expense_reports.id', ondelete='CASCADE'), nullable=False)
    approver_id = Column(String(36), ForeignKey('users.id'), nullable=False)
    action = Column(String(20), nullable=False)  # approve/reject
    comment = Column(String(500))
    node_order = Column(Integer, nullable=False, default=1)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    
    # 关联关系
    report = relationship('ExpenseReport', back_populates='approval_records')
    approver = relationship('User', back_populates='approvals')