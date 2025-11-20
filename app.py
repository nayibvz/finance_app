"""
Flask application for expense tracking.
"""
from flask import Flask, render_template, request, jsonify, redirect, url_for
from models import db, Budget, Category, Expense
from datetime import datetime
from dateutil.relativedelta import relativedelta
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Initialize database
db.init_app(app)


def get_current_month():
    """Get current month in YYYY-MM format."""
    return datetime.now().strftime('%Y-%m')


def calculate_special_categories(budget, regular_categories_sum):
    """
    Calculate amounts for 'No Judgment' and 'Savings' categories.
    Formula: (Total Budget - Sum of Regular Categories) / (Number of People + 1)
    """
    remainder = budget.total_amount - regular_categories_sum
    special_amount = remainder / (budget.num_people + 1)
    return max(0, special_amount)  # Ensure non-negative


@app.route('/')
def index():
    """Main dashboard page."""
    current_month = get_current_month()
    budget = Budget.query.filter_by(month=current_month).first()

    if not budget:
        return redirect(url_for('setup'))

    # Get all categories and expenses
    categories = Category.query.filter_by(budget_id=budget.id).all()

    # Calculate totals
    total_allocated = sum(cat.allocated_amount for cat in categories)
    total_spent = sum(cat.get_spent_amount() for cat in categories)
    total_remaining = total_allocated - total_spent

    # Separate regular and special categories
    regular_categories = [cat for cat in categories if not cat.is_special]
    special_categories = [cat for cat in categories if cat.is_special]

    return render_template('index.html',
                         budget=budget,
                         regular_categories=regular_categories,
                         special_categories=special_categories,
                         total_allocated=total_allocated,
                         total_spent=total_spent,
                         total_remaining=total_remaining,
                         current_month=current_month)


@app.route('/setup', methods=['GET', 'POST'])
def setup():
    """Budget setup page."""
    if request.method == 'POST':
        try:
            data = request.json

            # Validate input
            total_budget = float(data.get('total_budget', 0))
            num_people = int(data.get('num_people', 2))
            categories_data = data.get('categories', [])

            if total_budget <= 0:
                return jsonify({'error': 'Budget must be positive'}), 400

            if num_people <= 0:
                return jsonify({'error': 'Number of people must be positive'}), 400

            current_month = get_current_month()

            # Delete existing budget for this month if exists
            existing_budget = Budget.query.filter_by(month=current_month).first()
            if existing_budget:
                db.session.delete(existing_budget)
                db.session.commit()

            # Create new budget
            budget = Budget(
                total_amount=total_budget,
                num_people=num_people,
                month=current_month
            )
            db.session.add(budget)
            db.session.flush()  # Get the budget ID

            # Calculate sum of regular categories
            regular_categories_sum = sum(float(cat['amount']) for cat in categories_data)

            if regular_categories_sum > total_budget:
                return jsonify({'error': 'Sum of categories exceeds total budget'}), 400

            # Create regular categories
            for cat_data in categories_data:
                if not cat_data['name'] or float(cat_data['amount']) <= 0:
                    return jsonify({'error': 'Invalid category name or amount'}), 400

                category = Category(
                    name=cat_data['name'],
                    allocated_amount=float(cat_data['amount']),
                    is_special=False,
                    budget_id=budget.id
                )
                db.session.add(category)

            # Calculate and create special categories
            special_amount = calculate_special_categories(budget, regular_categories_sum)

            for special_name in ['No Judgment', 'Savings']:
                special_category = Category(
                    name=special_name,
                    allocated_amount=special_amount,
                    is_special=True,
                    budget_id=budget.id
                )
                db.session.add(special_category)

            db.session.commit()

            return jsonify({'success': True, 'redirect': url_for('index')})

        except ValueError as e:
            return jsonify({'error': 'Invalid number format'}), 400
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    # GET request
    current_month = get_current_month()
    existing_budget = Budget.query.filter_by(month=current_month).first()

    return render_template('setup.html', existing_budget=existing_budget)


@app.route('/api/expenses', methods=['GET', 'POST'])
def expenses():
    """API endpoint for managing expenses."""
    if request.method == 'POST':
        try:
            data = request.json

            # Validate input
            category_id = int(data.get('category_id'))
            description = data.get('description', '').strip()
            amount = float(data.get('amount', 0))
            expense_date = data.get('date')

            if not description:
                return jsonify({'error': 'Description is required'}), 400

            if amount <= 0:
                return jsonify({'error': 'Amount must be positive'}), 400

            # Parse date
            if expense_date:
                date_obj = datetime.strptime(expense_date, '%Y-%m-%d').date()
            else:
                date_obj = datetime.now().date()

            # Check if category exists
            category = Category.query.get(category_id)
            if not category:
                return jsonify({'error': 'Category not found'}), 404

            # Check if expense exceeds remaining budget
            remaining = category.get_remaining_amount()
            if amount > remaining:
                return jsonify({
                    'warning': f'This expense exceeds the remaining budget by ${amount - remaining:.2f}',
                    'confirm_needed': True
                }), 200

            # Create expense
            expense = Expense(
                description=description,
                amount=amount,
                date=date_obj,
                category_id=category_id
            )
            db.session.add(expense)
            db.session.commit()

            return jsonify({
                'success': True,
                'expense': {
                    'id': expense.id,
                    'description': expense.description,
                    'amount': expense.amount,
                    'date': expense.date.strftime('%Y-%m-%d'),
                    'category': category.name
                },
                'category_remaining': category.get_remaining_amount()
            })

        except ValueError as e:
            return jsonify({'error': 'Invalid number format'}), 400
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    # GET request - return all expenses
    try:
        current_month = get_current_month()
        budget = Budget.query.filter_by(month=current_month).first()

        if not budget:
            return jsonify([])

        categories = Category.query.filter_by(budget_id=budget.id).all()
        all_expenses = []

        for category in categories:
            for expense in category.expenses:
                all_expenses.append({
                    'id': expense.id,
                    'description': expense.description,
                    'amount': expense.amount,
                    'date': expense.date.strftime('%Y-%m-%d'),
                    'category': category.name,
                    'category_id': category.id
                })

        # Sort by date descending
        all_expenses.sort(key=lambda x: x['date'], reverse=True)

        return jsonify(all_expenses)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    """Delete an expense."""
    try:
        expense = Expense.query.get(expense_id)
        if not expense:
            return jsonify({'error': 'Expense not found'}), 404

        db.session.delete(expense)
        db.session.commit()

        return jsonify({'success': True})

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/categories')
def get_categories():
    """Get all categories for the current month."""
    try:
        current_month = get_current_month()
        budget = Budget.query.filter_by(month=current_month).first()

        if not budget:
            return jsonify([])

        categories = Category.query.filter_by(budget_id=budget.id).all()

        return jsonify([{
            'id': cat.id,
            'name': cat.name,
            'allocated': cat.allocated_amount,
            'spent': cat.get_spent_amount(),
            'remaining': cat.get_remaining_amount(),
            'percentage': cat.get_percentage_spent(),
            'is_special': cat.is_special
        } for cat in categories])

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/reports')
def reports():
    """Reports and analytics page."""
    current_month = get_current_month()
    budget = Budget.query.filter_by(month=current_month).first()

    if not budget:
        return redirect(url_for('setup'))

    categories = Category.query.filter_by(budget_id=budget.id).all()

    # Prepare data for charts
    category_data = []
    for cat in categories:
        category_data.append({
            'name': cat.name,
            'allocated': cat.allocated_amount,
            'spent': cat.get_spent_amount(),
            'remaining': cat.get_remaining_amount(),
            'percentage': cat.get_percentage_spent(),
            'is_special': cat.is_special
        })

    return render_template('reports.html',
                         budget=budget,
                         categories=category_data,
                         current_month=current_month)


# Initialize database tables
with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
