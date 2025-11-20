/**
 * Setup page functionality
 */

document.addEventListener('DOMContentLoaded', () => {
    setupCategoryManagement();
    setupFormSubmission();
    updateCalculationPreview();
});

// Setup category management
function setupCategoryManagement() {
    const addButton = document.getElementById('add-category-btn');

    addButton.addEventListener('click', () => {
        const container = document.getElementById('categories-container');
        const categoryInput = document.createElement('div');
        categoryInput.className = 'category-input';
        categoryInput.innerHTML = `
            <input type="text" class="category-name" placeholder="Category name" required>
            <input type="number" class="category-amount" step="0.01" min="0.01" placeholder="Amount" required>
            <button type="button" class="btn-remove" onclick="removeCategory(this)">Remove</button>
        `;
        container.appendChild(categoryInput);

        // Add event listeners for calculation preview
        categoryInput.querySelector('.category-amount').addEventListener('input', updateCalculationPreview);
    });

    // Add listeners to existing inputs
    document.querySelectorAll('.category-amount').forEach(input => {
        input.addEventListener('input', updateCalculationPreview);
    });

    document.getElementById('total_budget').addEventListener('input', updateCalculationPreview);
    document.getElementById('num_people').addEventListener('input', updateCalculationPreview);
}

// Remove category
function removeCategory(button) {
    button.parentElement.remove();
    updateCalculationPreview();
}

// Update calculation preview
function updateCalculationPreview() {
    const totalBudget = parseFloat(document.getElementById('total_budget').value) || 0;
    const numPeople = parseInt(document.getElementById('num_people').value) || 2;

    // Calculate sum of categories
    let categoriesSum = 0;
    document.querySelectorAll('.category-amount').forEach(input => {
        const value = parseFloat(input.value) || 0;
        categoriesSum += value;
    });

    const remainder = totalBudget - categoriesSum;
    const specialAmount = remainder > 0 ? remainder / (numPeople + 1) : 0;

    // Update preview
    document.getElementById('preview-total').textContent = formatCurrency(totalBudget);
    document.getElementById('preview-categories').textContent = formatCurrency(categoriesSum);
    document.getElementById('preview-remainder').textContent = formatCurrency(remainder);
    document.getElementById('preview-special').textContent = formatCurrency(specialAmount);

    // Change color if categories exceed budget
    const remainderEl = document.getElementById('preview-remainder');
    if (remainder < 0) {
        remainderEl.style.color = 'red';
    } else {
        remainderEl.style.color = 'green';
    }
}

// Setup form submission
function setupFormSubmission() {
    const form = document.getElementById('setup-form');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const totalBudget = parseFloat(document.getElementById('total_budget').value);
        const numPeople = parseInt(document.getElementById('num_people').value);

        // Collect categories
        const categories = [];
        const categoryInputs = document.querySelectorAll('.category-input');

        categoryInputs.forEach(input => {
            const name = input.querySelector('.category-name').value.trim();
            const amount = parseFloat(input.querySelector('.category-amount').value);

            if (name && amount > 0) {
                categories.push({ name, amount });
            }
        });

        // Validate
        if (!totalBudget || totalBudget <= 0) {
            showMessage('setup-message', 'Please enter a valid total budget', 'error');
            return;
        }

        if (!numPeople || numPeople <= 0) {
            showMessage('setup-message', 'Please enter a valid number of people', 'error');
            return;
        }

        if (categories.length === 0) {
            showMessage('setup-message', 'Please add at least one category', 'error');
            return;
        }

        const categoriesSum = categories.reduce((sum, cat) => sum + cat.amount, 0);
        if (categoriesSum > totalBudget) {
            showMessage('setup-message', 'Sum of categories exceeds total budget', 'error');
            return;
        }

        // Submit
        const data = {
            total_budget: totalBudget,
            num_people: numPeople,
            categories: categories
        };

        try {
            const result = await apiCall('/setup', 'POST', data);

            if (result.success) {
                showMessage('setup-message', 'Budget created successfully! Redirecting...', 'success');
                setTimeout(() => {
                    window.location.href = result.redirect;
                }, 1500);
            }

        } catch (error) {
            showMessage('setup-message', `Failed to create budget: ${error.message}`, 'error');
        }
    });
}
