/**
 * Dashboard page functionality
 */

document.addEventListener('DOMContentLoaded', () => {
    loadExpenses();
    setupExpenseForm();
});

// Load and display expenses
async function loadExpenses() {
    const expensesList = document.getElementById('expenses-list');

    try {
        const expenses = await apiCall('/api/expenses');

        if (expenses.length === 0) {
            expensesList.innerHTML = '<p class="loading">No expenses yet. Add your first expense above!</p>';
            return;
        }

        // Group expenses by date
        const groupedExpenses = {};
        expenses.forEach(expense => {
            const date = expense.date;
            if (!groupedExpenses[date]) {
                groupedExpenses[date] = [];
            }
            groupedExpenses[date].push(expense);
        });

        // Build HTML
        let html = '';
        Object.keys(groupedExpenses).sort((a, b) => new Date(b) - new Date(a)).forEach(date => {
            html += `<div class="expense-date-group">
                <h4 style="color: #666; margin: 1rem 0 0.5rem 0;">${formatDate(date)}</h4>
            `;

            groupedExpenses[date].forEach(expense => {
                html += `
                    <div class="expense-item" data-id="${expense.id}">
                        <div class="expense-info">
                            <strong>${expense.description}</strong>
                            <small>${expense.category}</small>
                        </div>
                        <div class="expense-amount">${formatCurrency(expense.amount)}</div>
                        <div class="expense-actions">
                            <button onclick="deleteExpense(${expense.id})">Delete</button>
                        </div>
                    </div>
                `;
            });

            html += '</div>';
        });

        expensesList.innerHTML = html;

    } catch (error) {
        expensesList.innerHTML = `<p class="message error">Failed to load expenses: ${error.message}</p>`;
    }
}

// Setup expense form
function setupExpenseForm() {
    const form = document.getElementById('expense-form');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const formData = {
            category_id: document.getElementById('category').value,
            description: document.getElementById('description').value,
            amount: document.getElementById('amount').value,
            date: document.getElementById('date').value
        };

        // Validate
        if (!formData.category_id || !formData.description || !formData.amount) {
            showMessage('expense-message', 'Please fill in all fields', 'error');
            return;
        }

        try {
            const result = await apiCall('/api/expenses', 'POST', formData);

            if (result.confirm_needed) {
                // Show warning and ask for confirmation
                const confirmed = confirm(`Warning: ${result.warning}\n\nDo you want to add this expense anyway?`);
                if (!confirmed) {
                    return;
                }
                // If confirmed, make the call again (in a real app, you'd pass a confirmation flag)
            }

            if (result.success) {
                showMessage('expense-message', `Expense added successfully! Remaining in category: ${formatCurrency(result.category_remaining)}`, 'success');

                // Reset form
                form.reset();
                document.getElementById('date').value = getCurrentDate();

                // Reload expenses and page to update balances
                loadExpenses();

                // Reload page after 2 seconds to show updated balances
                setTimeout(() => {
                    window.location.reload();
                }, 2000);
            }

        } catch (error) {
            showMessage('expense-message', `Failed to add expense: ${error.message}`, 'error');
        }
    });
}

// Delete expense
async function deleteExpense(expenseId) {
    if (!confirm('Are you sure you want to delete this expense?')) {
        return;
    }

    try {
        await apiCall(`/api/expenses/${expenseId}`, 'DELETE');

        // Reload expenses and page
        loadExpenses();

        // Reload page to update balances
        setTimeout(() => {
            window.location.reload();
        }, 1000);

    } catch (error) {
        alert(`Failed to delete expense: ${error.message}`);
    }
}
