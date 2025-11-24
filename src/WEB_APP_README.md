# Warehouse Web Application

A Flask-based web interface for managing warehouses and their inventory.

## Features

- **Create warehouses** with custom capacity and initial stock
- **List all warehouses** with key metrics (current stock, capacity, available space, utilization)
- **View warehouse details** with visual progress bar
- **Edit warehouse information** (name)
- **Delete warehouses** with confirmation
- **Add items** to warehouses
- **Remove items** from warehouses (automatically handles exceeding available stock)
- **Flash messages** for user feedback
- **Responsive design** with modern UI

## Installation

1. Install Flask:
```bash
pip install flask
```

Or install all dependencies from pyproject.toml if using a package manager that supports it.

## Running the Application

### Development Mode (without debug)
```bash
cd src
python app.py
```

The application will be available at `http://127.0.0.1:5000`

### Development Mode (with debug enabled)
```bash
cd src
FLASK_DEBUG=true python app.py
```

**Note:** Debug mode should only be used in development environments, never in production.

## Running Tests

```bash
python -m pytest src/tests/ -v
```

## Project Structure

```
src/
├── app.py                      # Main Flask application
├── varasto.py                  # Warehouse class (original)
├── index.py                    # Original CLI demo (preserved)
├── templates/                  # HTML templates
│   ├── base.html              # Base template with styling
│   ├── index.html             # Home page (list of warehouses)
│   ├── warehouse_form.html    # Create/edit warehouse form
│   └── warehouse_detail.html  # Warehouse detail page
└── tests/
    ├── flask_app_test.py      # Flask application tests
    └── varasto_test.py        # Warehouse class tests (original)
```

## Configuration

The application uses environment variables for configuration:

- `SECRET_KEY`: Flask secret key for session management (defaults to development key)
- `FLASK_DEBUG`: Enable debug mode (set to "true" to enable)

Example:
```bash
export SECRET_KEY="your-secret-key-here"
export FLASK_DEBUG="false"
python app.py
```

## Security

- Secret key is configurable via environment variable
- Debug mode is disabled by default
- CodeQL security scanning passed with 0 alerts
- Flask dependency verified with no known vulnerabilities

## API Routes

- `GET /` - Home page (list of warehouses)
- `GET /warehouse/new` - New warehouse form
- `POST /warehouse/new` - Create new warehouse
- `GET /warehouse/<id>` - Warehouse detail page
- `GET /warehouse/<id>/edit` - Edit warehouse form
- `POST /warehouse/<id>/edit` - Update warehouse
- `POST /warehouse/<id>/delete` - Delete warehouse
- `POST /warehouse/<id>/add` - Add items to warehouse
- `POST /warehouse/<id>/remove` - Remove items from warehouse

## Notes

- The application uses in-memory storage, so all data is lost when the application restarts
- This is a minimal implementation focused on demonstrating the Flask integration with the existing Varasto class
- For production use, consider adding:
  - Persistent storage (database)
  - User authentication
  - Input validation and sanitization
  - Rate limiting
  - Production WSGI server (e.g., Gunicorn)
