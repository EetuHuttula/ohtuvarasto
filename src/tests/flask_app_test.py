import unittest
import sys
import os

# Add the src directory to the path so we can import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app, warehouses, next_id


class TestFlaskApp(unittest.TestCase):
    def setUp(self):
        """Set up test client and reset warehouses."""
        self.app = app
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()
        
        # Clear warehouses before each test
        warehouses.clear()
        # Reset next_id
        import app as app_module
        app_module.next_id = 1
    
    def test_index_page_loads(self):
        """Test that index page loads successfully."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Warehouse Management', response.data)
    
    def test_new_warehouse_page_loads(self):
        """Test that new warehouse form page loads."""
        response = self.client.get('/warehouse/new')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Create New Warehouse', response.data)
    
    def test_create_warehouse(self):
        """Test creating a new warehouse."""
        response = self.client.post('/warehouse/new', data={
            'name': 'Test Warehouse',
            'tilavuus': 100,
            'alku_saldo': 50
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Test Warehouse', response.data)
        self.assertEqual(len(warehouses), 1)
        self.assertEqual(warehouses[1]['name'], 'Test Warehouse')
        self.assertAlmostEqual(warehouses[1]['varasto'].tilavuus, 100)
        self.assertAlmostEqual(warehouses[1]['varasto'].saldo, 50)
    
    def test_create_warehouse_with_invalid_data(self):
        """Test creating warehouse with invalid data."""
        response = self.client.post('/warehouse/new', data={
            'name': '',
            'tilavuus': -10,
            'alku_saldo': 0
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Invalid warehouse data', response.data)
        self.assertEqual(len(warehouses), 0)
    
    def test_warehouse_detail_page(self):
        """Test warehouse detail page."""
        # First create a warehouse
        self.client.post('/warehouse/new', data={
            'name': 'Detail Test',
            'tilavuus': 100,
            'alku_saldo': 30
        })
        
        response = self.client.get('/warehouse/1')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Detail Test', response.data)
        self.assertIn(b'30.00', response.data)
        self.assertIn(b'100.00', response.data)
    
    def test_edit_warehouse(self):
        """Test editing warehouse name."""
        # Create a warehouse
        self.client.post('/warehouse/new', data={
            'name': 'Original Name',
            'tilavuus': 100,
            'alku_saldo': 0
        })
        
        # Edit the warehouse
        response = self.client.post('/warehouse/1/edit', data={
            'name': 'Updated Name'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Updated Name', response.data)
        self.assertEqual(warehouses[1]['name'], 'Updated Name')
    
    def test_delete_warehouse(self):
        """Test deleting a warehouse."""
        # Create a warehouse
        self.client.post('/warehouse/new', data={
            'name': 'To Delete',
            'tilavuus': 100,
            'alku_saldo': 0
        })
        
        self.assertEqual(len(warehouses), 1)
        
        # Delete the warehouse
        response = self.client.post('/warehouse/1/delete', follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(warehouses), 0)
        self.assertIn(b'deleted successfully', response.data)
    
    def test_add_items_to_warehouse(self):
        """Test adding items to warehouse."""
        # Create a warehouse
        self.client.post('/warehouse/new', data={
            'name': 'Add Test',
            'tilavuus': 100,
            'alku_saldo': 20
        })
        
        # Add items
        response = self.client.post('/warehouse/1/add', data={
            'maara': 30
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Added 30', response.data)
        self.assertAlmostEqual(warehouses[1]['varasto'].saldo, 50)
    
    def test_remove_items_from_warehouse(self):
        """Test removing items from warehouse."""
        # Create a warehouse
        self.client.post('/warehouse/new', data={
            'name': 'Remove Test',
            'tilavuus': 100,
            'alku_saldo': 50
        })
        
        # Remove items
        response = self.client.post('/warehouse/1/remove', data={
            'maara': 20
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Removed 20', response.data)
        self.assertAlmostEqual(warehouses[1]['varasto'].saldo, 30)
    
    def test_remove_more_than_available(self):
        """Test removing more items than available."""
        # Create a warehouse
        self.client.post('/warehouse/new', data={
            'name': 'Remove Test',
            'tilavuus': 100,
            'alku_saldo': 30
        })
        
        # Try to remove more than available
        response = self.client.post('/warehouse/1/remove', data={
            'maara': 50
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Removed 30', response.data)  # Should only remove what's available
        self.assertAlmostEqual(warehouses[1]['varasto'].saldo, 0)
    
    def test_warehouse_not_found(self):
        """Test accessing non-existent warehouse."""
        response = self.client.get('/warehouse/999', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Warehouse not found', response.data)


if __name__ == '__main__':
    unittest.main()
