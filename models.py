"""
Data models for the expense tracking application.
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Budget(db.Model):
    """Model for storing budget configuration."""
    __tablename__ = 'budget'

    id = db.Column(db.Integer, primary_key=True)
    total_amount = db.Column(db.Float, nullable=False)
    num_people = db.Column(db.Integer, nullable=False, default=2)
    month = db.Column(db.String(7), nullable=False)  # Format: YYYY-MM
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    categories = db.relationship('Category', backref='budget', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Budget {self.month}: ${self.total_amount}>'


class Category(db.Model):
    """Model for budget categories."""
    __tablename__ = 'category'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    allocated_amount = db.Column(db.Float, nullable=False)
    is_special = db.Column(db.Boolean, default=False)  # For "No Judgment" and "Savings"
    budget_id = db.Column(db.Integer, db.ForeignKey('budget.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    expenses = db.relationship('Expense', backref='category', lazy=True, cascade='all, delete-orphan')

    def get_spent_amount(self):
        """Calculate total spent in this category."""
        return sum(expense.amount for expense in self.expenses)

    def get_remaining_amount(self):
        """Calculate remaining amount in this category."""
        return self.allocated_amount - self.get_spent_amount()

    def get_percentage_spent(self):
        """Calculate percentage of budget spent."""
        if self.allocated_amount == 0:
            return 0
        return (self.get_spent_amount() / self.allocated_amount) * 100

    def __repr__(self):
        return f'<Category {self.name}: ${self.allocated_amount}>'


class Expense(db.Model):
    """Model for individual expenses."""
    __tablename__ = 'expense'

    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Expense {self.description}: ${self.amount}>'
