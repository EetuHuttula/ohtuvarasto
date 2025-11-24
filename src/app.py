import os
from flask import Flask, render_template, request, redirect, url_for, flash
from varasto import Varasto

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# In-memory storage for warehouses
warehouses = {}
next_id = 1


def reset_warehouses():
    """Reset warehouse storage for testing purposes."""
    global next_id
    warehouses.clear()
    next_id = 1


@app.route('/')
def index():
    """Display list of all warehouses."""
    return render_template('index.html', warehouses=warehouses)


@app.route('/warehouse/new', methods=['GET', 'POST'])
def new_warehouse():
    """Create a new warehouse."""
    if request.method == 'POST':
        global next_id
        name = request.form.get('name')
        tilavuus = float(request.form.get('tilavuus', 0))
        alku_saldo = float(request.form.get('alku_saldo', 0))
        
        if name and tilavuus > 0:
            warehouse_id = next_id
            warehouses[warehouse_id] = {
                'id': warehouse_id,
                'name': name,
                'varasto': Varasto(tilavuus, alku_saldo)
            }
            next_id += 1
            flash(f'Warehouse "{name}" created successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid warehouse data. Name is required and capacity must be positive.', 'error')
    
    return render_template('warehouse_form.html', warehouse=None)


@app.route('/warehouse/<int:warehouse_id>')
def warehouse_detail(warehouse_id):
    """Display warehouse details."""
    if warehouse_id not in warehouses:
        flash('Warehouse not found.', 'error')
        return redirect(url_for('index'))
    
    return render_template('warehouse_detail.html', 
                         warehouse=warehouses[warehouse_id])


@app.route('/warehouse/<int:warehouse_id>/edit', methods=['GET', 'POST'])
def edit_warehouse(warehouse_id):
    """Edit warehouse details."""
    if warehouse_id not in warehouses:
        flash('Warehouse not found.', 'error')
        return redirect(url_for('index'))
    
    warehouse = warehouses[warehouse_id]
    
    if request.method == 'POST':
        name = request.form.get('name')
        
        if name:
            warehouse['name'] = name
            flash(f'Warehouse "{name}" updated successfully!', 'success')
            return redirect(url_for('warehouse_detail', warehouse_id=warehouse_id))
        else:
            flash('Name is required.', 'error')
    
    return render_template('warehouse_form.html', warehouse=warehouse)


@app.route('/warehouse/<int:warehouse_id>/delete', methods=['POST'])
def delete_warehouse(warehouse_id):
    """Delete a warehouse."""
    if warehouse_id in warehouses:
        name = warehouses[warehouse_id]['name']
        del warehouses[warehouse_id]
        flash(f'Warehouse "{name}" deleted successfully!', 'success')
    else:
        flash('Warehouse not found.', 'error')
    
    return redirect(url_for('index'))


@app.route('/warehouse/<int:warehouse_id>/add', methods=['POST'])
def add_items(warehouse_id):
    """Add items to warehouse."""
    if warehouse_id not in warehouses:
        flash('Warehouse not found.', 'error')
        return redirect(url_for('index'))
    
    try:
        maara = float(request.form.get('maara', 0))
        warehouse = warehouses[warehouse_id]
        warehouse['varasto'].lisaa_varastoon(maara)
        flash(f'Added {maara} units to warehouse.', 'success')
    except ValueError:
        flash('Invalid amount.', 'error')
    
    return redirect(url_for('warehouse_detail', warehouse_id=warehouse_id))


@app.route('/warehouse/<int:warehouse_id>/remove', methods=['POST'])
def remove_items(warehouse_id):
    """Remove items from warehouse."""
    if warehouse_id not in warehouses:
        flash('Warehouse not found.', 'error')
        return redirect(url_for('index'))
    
    try:
        maara = float(request.form.get('maara', 0))
        warehouse = warehouses[warehouse_id]
        saatu = warehouse['varasto'].ota_varastosta(maara)
        flash(f'Removed {saatu} units from warehouse.', 'success')
    except ValueError:
        flash('Invalid amount.', 'error')
    
    return redirect(url_for('warehouse_detail', warehouse_id=warehouse_id))


if __name__ == '__main__':
    # Only enable debug mode if explicitly set in environment
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode)
