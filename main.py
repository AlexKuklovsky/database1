import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)

# Database setup
def get_db():
    conn = sqlite3.connect('animals.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS animals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            species TEXT NOT NULL,
            age INTEGER
        )''')

init_db()

# CRUD Operations

# Create
@app.route('/animals', methods=['POST'])
def create_animal():
    data = request.get_json()
    name = data.get('name')
    species = data.get('species')
    age = data.get('age')
    if not name or not species:
        return jsonify({'error': 'Name and species are required'}), 400
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('INSERT INTO animals (name, species, age) VALUES (?, ?, ?)', (name, species, age))
        animal_id = cursor.lastrowid
    return jsonify({'id': animal_id, 'message': 'Animal created'}), 201

# Read
@app.route('/animals', methods=['GET'])
def read_animals():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM animals')
        animals = cursor.fetchall()
    return jsonify([dict(animal) for animal in animals])

@app.route('/animals/<int:animal_id>', methods=['GET'])
def read_animal(animal_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM animals WHERE id = ?', (animal_id,))
        animal = cursor.fetchone()
    if animal:
        return jsonify(dict(animal))
    return jsonify({'error': 'Animal not found'}), 404

# Update
@app.route('/animals/<int:animal_id>', methods=['PUT'])
def update_animal(animal_id):
    data = request.get_json()
    name = data.get('name')
    species = data.get('species')
    age = data.get('age')
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('UPDATE animals SET name = ?, species = ?, age = ? WHERE id = ?',
                       (name, species, age, animal_id))
        if cursor.rowcount == 0:
            return jsonify({'error': 'Animal not found'}), 404
    return jsonify({'message': 'Animal updated'})

# Delete
@app.route('/animals/<int:animal_id>', methods=['DELETE'])
def delete_animal(animal_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM animals WHERE id = ?', (animal_id,))
        if cursor.rowcount == 0:
            return jsonify({'error': 'Animal not found'}), 404
    return jsonify({'message': 'Animal deleted'})

@app.route('/')
def index():
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Animal Database</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background: #f9f9f9; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1 { color: #333; text-align: center; }
        h2 { color: #555; border-bottom: 2px solid #007bff; padding-bottom: 10px; }
        form { background: #f4f4f4; padding: 15px; border-radius: 5px; margin-bottom: 20px; }
        input, button { margin: 5px; padding: 10px; border: 1px solid #ddd; border-radius: 4px; }
        button { background: #007bff; color: white; cursor: pointer; border: none; }
        button:hover { background: #0056b3; }
        button.delete { background: #dc3545; }
        button.delete:hover { background: #c82333; }
        button.edit { background: #28a745; }
        button.edit:hover { background: #218838; }
        ul { list-style-type: none; padding: 0; }
        li { background: #f4f4f4; margin: 8px 0; padding: 12px; border-left: 4px solid #007bff; border-radius: 4px; display: flex; justify-content: space-between; align-items: center; }
        li .info { flex: 1; }
        li .actions { display: flex; gap: 5px; }
        .empty { text-align: center; color: #999; padding: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🐾 Animal Database</h1>
        
        <h2>Add New Animal</h2>
        <form id="addForm">
            <input type="text" id="name" placeholder="Animal Name" required>
            <input type="text" id="species" placeholder="Species" required>
            <input type="number" id="age" placeholder="Age (optional)" min="0">
            <button type="submit">Add Animal</button>
        </form>
        
        <h2>Animals List</h2>
        <ul id="animalsList" class="empty">Loading animals...</ul>
    </div>
    
    <script>
        const apiUrl = '/animals';
        
        async function loadAnimals() {
            try {
                const response = await fetch(apiUrl);
                const animals = await response.json();
                const list = document.getElementById('animalsList');
                
                if (animals.length === 0) {
                    list.innerHTML = '<div class="empty">No animals yet. Add one to get started!</div>';
                    return;
                }
                
                list.innerHTML = '';
                animals.forEach(animal => {
                    const li = document.createElement('li');
                    li.innerHTML = `
                        <div class="info">
                            <strong>${animal.name}</strong> - ${animal.species}${animal.age ? ` (${animal.age} years old)` : ''}
                        </div>
                        <div class="actions">
                            <button class="edit" onclick="editAnimal(${animal.id}, '${animal.name}', '${animal.species}', ${animal.age || ''})">Edit</button>
                            <button class="delete" onclick="deleteAnimal(${animal.id})">Delete</button>
                        </div>
                    `;
                    list.appendChild(li);
                });
            } catch (error) {
                console.error('Error loading animals:', error);
            }
        }
        
        document.getElementById('addForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const name = document.getElementById('name').value;
            const species = document.getElementById('species').value;
            const age = document.getElementById('age').value;
            
            try {
                const response = await fetch(apiUrl, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name, species, age: age ? parseInt(age) : null })
                });
                
                if (response.ok) {
                    loadAnimals();
                    e.target.reset();
                } else {
                    alert('Error adding animal');
                }
            } catch (error) {
                console.error('Error:', error);
            }
        });
        
        async function editAnimal(id, currentName, currentSpecies, currentAge) {
            const newName = prompt('Edit name:', currentName);
            if (newName === null) return;
            
            const newSpecies = prompt('Edit species:', currentSpecies);
            if (newSpecies === null) return;
            
            const newAge = prompt('Edit age:', currentAge || '');
            
            try {
                const response = await fetch(`${apiUrl}/${id}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name: newName, species: newSpecies, age: newAge ? parseInt(newAge) : null })
                });
                
                if (response.ok) {
                    loadAnimals();
                } else {
                    alert('Error updating animal');
                }
            } catch (error) {
                console.error('Error:', error);
            }
        }
        
        async function deleteAnimal(id) {
            if (confirm('Are you sure you want to delete this animal?')) {
                try {
                    const response = await fetch(`${apiUrl}/${id}`, { method: 'DELETE' });
                    if (response.ok) {
                        loadAnimals();
                    } else {
                        alert('Error deleting animal');
                    }
                } catch (error) {
                    console.error('Error:', error);
                }
            }
        }
        
        // Load animals on page load
        loadAnimals();
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(debug=True)
