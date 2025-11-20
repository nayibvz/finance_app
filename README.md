# Expense Tracking Web Application

A comprehensive web application for tracking personal expenses, managing budgets, and visualizing spending patterns. Built with Python Flask and modern web technologies.

## Features

### Core Functionality

- **Budget Configuration**
  - Set total monthly budget amount
  - Define number of users (default: 2)
  - Create custom budget categories with allocated amounts
  - Automatic calculation of "No Judgment" and "Savings" categories

- **Automatic Special Categories**
  - Formula: `(Total Budget - Sum of Expenses) / (Number of People + 1)`
  - Two special categories: "No Judgment" and "Savings"
  - Equal distribution of budget remainder

- **Expense Management**
  - Add expenses to any category
  - Include description, amount, and date
  - Real-time balance updates
  - Delete expenses
  - View expense history

- **Reports and Visualization**
  - Budget vs. expenses summary
  - Category breakdown (allocated, spent, remaining)
  - Visual progress bars
  - Interactive charts (pie and bar charts)
  - Warning indicators when category is >80% spent

## Technology Stack

- **Backend**: Python 3.x with Flask 3.0.0
- **Database**: SQLite with Flask-SQLAlchemy
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Charts**: Chart.js
- **Date Handling**: python-dateutil

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd finance_app
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the application**
   - Open your web browser
   - Navigate to: `http://localhost:5000`

## Usage Guide

### First Time Setup

1. **Navigate to Setup Page**
   - On first launch, you'll be redirected to the setup page
   - Or click "Setup" in the navigation menu

2. **Configure Your Budget**
   - Enter your total monthly budget
   - Set the number of people (default: 2)
   - Add custom categories with amounts
     - Example: Groceries ($500), Transportation ($200), Entertainment ($150)
   - Review the calculation preview
   - Click "Create Budget"

3. **Special Categories Calculation**
   - The app automatically creates "No Judgment" and "Savings" categories
   - Example: $5000 total, $4000 in regular categories, 2 people
   - Calculation: ($5000 - $4000) / (2 + 1) = $333.33 each

### Adding Expenses

1. **From Dashboard**
   - Select a category from the dropdown
   - Enter expense description
   - Enter amount
   - Select date (defaults to today)
   - Click "Add Expense"

2. **Warnings**
   - If expense exceeds remaining category budget, you'll get a warning
   - You can choose to proceed or cancel

### Viewing Reports

1. **Dashboard View**
   - Shows all categories with progress bars
   - Displays remaining balance for each category
   - Lists recent expenses grouped by date
   - Highlights categories near budget limit (>80%)

2. **Reports Page**
   - Comprehensive budget analysis
   - Visual charts (pie chart for distribution, bar chart for spending)
   - Detailed table with all categories
   - Status indicators (On Track, Near Limit, Over Budget)
   - Special categories highlighted separately

### Managing Budget

- **Reset Monthly Budget**: Visit Setup page to create a new budget
  - Warning: This will replace existing budget and all data
- **Delete Expenses**: Click "Delete" button on any expense
- **View History**: All expenses are listed on the dashboard

## Project Structure

```
finance_app/
│
├── app.py                 # Main Flask application
├── models.py              # Database models
├── requirements.txt       # Python dependencies
├── README.md             # This file
│
├── templates/            # HTML templates
│   ├── base.html        # Base template
│   ├── index.html       # Dashboard page
│   ├── setup.html       # Budget setup page
│   └── reports.html     # Reports page
│
├── static/              # Static files
│   ├── css/
│   │   └── style.css    # Styles
│   └── js/
│       ├── main.js      # Common utilities
│       ├── dashboard.js # Dashboard functionality
│       └── setup.js     # Setup page functionality
│
└── expenses.db          # SQLite database (created on first run)
```

## API Endpoints

### Budget Setup
- `POST /setup` - Create new budget configuration

### Expenses
- `GET /api/expenses` - Get all expenses
- `POST /api/expenses` - Add new expense
- `DELETE /api/expenses/<id>` - Delete expense

### Categories
- `GET /api/categories` - Get all categories with stats

## Database Schema

### Budget Table
- `id`: Primary key
- `total_amount`: Total monthly budget
- `num_people`: Number of people
- `month`: Budget month (YYYY-MM)
- `created_at`: Creation timestamp

### Category Table
- `id`: Primary key
- `name`: Category name
- `allocated_amount`: Allocated budget
- `is_special`: Boolean for special categories
- `budget_id`: Foreign key to Budget
- `created_at`: Creation timestamp

### Expense Table
- `id`: Primary key
- `description`: Expense description
- `amount`: Expense amount
- `date`: Expense date
- `category_id`: Foreign key to Category
- `created_at`: Creation timestamp

## Features in Detail

### Input Validation
- Positive numbers for budget and amounts
- Non-empty descriptions
- Valid date formats
- Category existence verification
- Budget overflow warnings

### Error Handling
- Database transaction rollback on errors
- User-friendly error messages
- API error responses
- Form validation feedback

### Responsive Design
- Mobile-friendly interface
- Adaptive grid layouts
- Touch-friendly buttons
- Optimized for all screen sizes

### Visual Indicators
- Color-coded progress bars
- Warning badges for categories >80% spent
- Special highlighting for "No Judgment" and "Savings"
- Real-time calculation previews

## Customization

### Changing Colors
Edit `/static/css/style.css` and modify CSS variables:
```css
:root {
    --primary-color: #2196F3;
    --secondary-color: #4CAF50;
    --danger-color: #f44336;
    --warning-color: #FF9800;
    --special-color: #9C27B0;
}
```

### Adding New Features
1. Update models in `models.py`
2. Add routes in `app.py`
3. Create/update templates in `templates/`
4. Add JavaScript functionality in `static/js/`

## Troubleshooting

### Database Issues
- Delete `expenses.db` file to reset database
- Application will recreate tables on next run

### Port Already in Use
```bash
# Change port in app.py
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Dependencies Not Installing
```bash
# Upgrade pip first
pip install --upgrade pip
pip install -r requirements.txt
```

## Security Notes

- Change `SECRET_KEY` in `app.py` for production
- Use environment variables for sensitive data
- Enable HTTPS in production
- Add user authentication for multi-user scenarios
- Implement CSRF protection for production use

## Future Enhancements

- [ ] User authentication and multi-user support
- [ ] Export data to CSV/PDF
- [ ] Recurring expenses
- [ ] Budget comparison across months
- [ ] Mobile app version
- [ ] Email notifications for budget alerts
- [ ] Budget sharing between users
- [ ] More chart types and analytics

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review the code comments

## Credits

Developed with Flask, SQLAlchemy, and Chart.js.

---

**Happy Budgeting! 💰**
