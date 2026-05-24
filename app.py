import mysql.connector
from mysql.connector import Error
from flask import Flask, request, jsonify
from flask_cors import CORS
import hashlib
import os
import random

# --- Flask App Initialization ---
app = Flask(__name__)
app.secret_key = os.urandom(24)
CORS(app)  # Enable Cross-Origin Resource Sharing

# --- Configuration ---
db_config = {
    'host': 'localhost',
    'user': 'root',      
    'password': 'TempPass123!',  
    'database': 'train_db'
}
# Secret key for creating new admin accounts
ADMIN_SECRET_KEY = "CHANGE_THIS_SECRET" # !!! CHANGE THIS in a production environment !!!

# --- Database Connection Helper ---
def create_db_connection():
    """Creates and returns a connection to the database."""
    connection = None
    try:
        connection = mysql.connector.connect(**db_config)
    except Error as e:
        print(f"The error '{e}' occurred")
    return connection

# --- Password Hashing Helper ---
def hash_password(password):
    """Hashes a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

# --- API Endpoints ---

@app.route('/')
def home():
    return "Train Ticket Reservation System Backend is running!"

# 1. User Authentication Endpoints
# ---------------------------------
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')

    if not username or not password or not email:
        return jsonify({'message': 'Missing fields'}), 400

    hashed_password = hash_password(password)
    
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor()
        
        role = 'user'
        query = "INSERT INTO users (username, password, email, role) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (username, hashed_password, email, role))
        conn.commit()
        return jsonify({'message': 'User registered successfully!'}), 201
    except mysql.connector.IntegrityError:
        return jsonify({'message': 'Username or email already exists'}), 409
    except Error as e:
        return jsonify({'message': f"Database error: {e}"}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

@app.route('/api/register-admin', methods=['POST'])
def register_admin():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    secret_key = data.get('secret_key')

    if secret_key != ADMIN_SECRET_KEY:
        return jsonify({'message': 'Invalid secret key for admin registration'}), 403

    if not username or not password or not email:
        return jsonify({'message': 'Missing fields'}), 400

    hashed_password = hash_password(password)
    
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor()
        query = "INSERT INTO users (username, password, email, role) VALUES (%s, %s, %s, 'admin')"
        cursor.execute(query, (username, hashed_password, email))
        conn.commit()
        return jsonify({'message': 'Admin registered successfully!'}), 201
    except mysql.connector.IntegrityError:
        return jsonify({'message': 'Username or email already exists'}), 409
    except Error as e:
        return jsonify({'message': f"Database error: {e}"}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'message': 'Missing username or password'}), 400

    hashed_password = hash_password(password)
    
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor(dictionary=True)
        query = "SELECT id, username, role FROM users WHERE username = %s AND password = %s"
        cursor.execute(query, (username, hashed_password))
        user = cursor.fetchone()
        
        if user:
            return jsonify({'message': 'Login successful', 'user': user}), 200
        else:
            return jsonify({'message': 'Invalid credentials'}), 401
    except Error as e:
        return jsonify({'message': f"Database error: {e}"}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
            
# 2. Station Management Endpoints (Admin Only)
# ---------------------------------------------
@app.route('/api/stations', methods=['GET'])
def get_stations():
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM stations ORDER BY station_name")
        stations = cursor.fetchall()
        return jsonify(stations)
    except Error as e:
        return jsonify({'message': f"Database error: {e}"}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

@app.route('/api/stations', methods=['POST'])
def add_station():
    data = request.get_json()
    station_name = data.get('station_name')
    station_code = data.get('station_code')

    if not station_name or not station_code:
        return jsonify({'message': 'Station name and code are required'}), 400
    
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor()
        query = "INSERT INTO stations (station_name, station_code) VALUES (%s, %s)"
        cursor.execute(query, (station_name, station_code))
        conn.commit()
        return jsonify({'message': 'Station added successfully'}), 201
    except mysql.connector.IntegrityError:
        return jsonify({'message': 'Station name or code already exists'}), 409
    except Error as e:
        return jsonify({'message': f"Database error: {e}"}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

@app.route('/api/stations/<int:station_id>', methods=['DELETE'])
def delete_station(station_id):
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM stations WHERE id = %s", (station_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return jsonify({'message': 'Station not found'}), 404
        return jsonify({'message': 'Station deleted successfully'}), 200
    except Error as e:
        return jsonify({'message': f"Database error: {e}"}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

# 3. Train Management Endpoints (Admin Only)
# ------------------------------------------
@app.route('/api/trains', methods=['POST'])
def add_train():
    data = request.get_json()
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor()
        query = """INSERT INTO trains (train_name, train_number, source_station_id, destination_station_id, departure_time, arrival_time, total_seats, available_seats)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
        cursor.execute(query, (
            data['train_name'], data['train_number'], data['source_station_id'], data['destination_station_id'],
            data['departure_time'], data['arrival_time'], data['total_seats'], data['total_seats']
        ))
        conn.commit()
        return jsonify({'message': 'Train added successfully'}), 201
    except Exception as e:
        return jsonify({'message': f'Failed to add train: {e}'}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

@app.route('/api/trains/<int:train_id>', methods=['PUT'])
def update_train(train_id):
    data = request.get_json()
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor()
        query = """UPDATE trains SET train_name=%s, source_station_id=%s, destination_station_id=%s, departure_time=%s, 
                   arrival_time=%s, total_seats=%s WHERE id=%s"""
        cursor.execute(query, (
            data['train_name'], data['source_station_id'], data['destination_station_id'],
            data['departure_time'], data['arrival_time'], data['total_seats'], train_id
        ))
        conn.commit()
        return jsonify({'message': 'Train updated successfully'}), 200
    except Exception as e:
        return jsonify({'message': f'Failed to update train: {e}'}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

@app.route('/api/trains/<int:train_id>', methods=['DELETE'])
def delete_train(train_id):
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM trains WHERE id = %s", (train_id,))
        conn.commit()
        return jsonify({'message': 'Train deleted successfully'}), 200
    except Exception as e:
        return jsonify({'message': f'Failed to delete train: {e}'}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()


# 4. Train Viewing and Booking Endpoints
# --------------------------------------------------------
@app.route('/api/trains/search', methods=['GET'])
def search_trains():
    source_id = request.args.get('source_id')
    destination_id = request.args.get('destination_id')
    
    if not source_id or not destination_id:
        return jsonify({'message': 'Source and destination IDs are required'}), 400

    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT t.*, 
                   s_source.station_name as source_station_name,
                   s_dest.station_name as destination_station_name
            FROM trains t
            JOIN stations s_source ON t.source_station_id = s_source.id
            JOIN stations s_dest ON t.destination_station_id = s_dest.id
            WHERE t.source_station_id = %s AND t.destination_station_id = %s AND t.available_seats > 0
        """
        cursor.execute(query, (source_id, destination_id))
        trains = cursor.fetchall()
        return jsonify(trains), 200
    except Error as e:
        return jsonify({'message': f"Database error: {e}"}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

@app.route('/api/trains', methods=['GET'])
def get_all_trains():
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT t.*, 
                   s_source.station_name as source_station_name,
                   s_dest.station_name as destination_station_name
            FROM trains t
            JOIN stations s_source ON t.source_station_id = s_source.id
            JOIN stations s_dest ON t.destination_station_id = s_dest.id
            ORDER BY t.departure_time
        """
        cursor.execute(query)
        trains = cursor.fetchall()
        return jsonify(trains)
    except Error as e:
        return jsonify({'message': f"Database error: {e}"}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()


@app.route('/api/book', methods=['POST'])
def book_ticket():
    data = request.get_json()
    user_id = data.get('user_id')
    train_id = data.get('train_id')
    passengers = data.get('passengers', [])
    number_of_seats = len(passengers)

    if not all([user_id, train_id]) or not passengers:
        return jsonify({'message': 'Missing booking or passenger information'}), 400
    
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor()
        conn.start_transaction()

        # Check for available seats
        cursor.execute("SELECT available_seats FROM trains WHERE id = %s FOR UPDATE", (train_id,))
        result = cursor.fetchone()
        if not result or result[0] < number_of_seats:
            conn.rollback()
            return jsonify({'message': 'Not enough seats available'}), 400

        # Generate a unique 10-digit PNR
        while True:
            pnr_number = str(random.randint(1000000000, 9999999999))
            cursor.execute("SELECT id FROM bookings WHERE pnr_number = %s", (pnr_number,))
            if cursor.fetchone() is None:
                break # PNR is unique

        # Update train seats
        new_seat_count = result[0] - number_of_seats
        cursor.execute("UPDATE trains SET available_seats = %s WHERE id = %s", (new_seat_count, train_id))
        
        # Create booking record
        cursor.execute(
            "INSERT INTO bookings (user_id, train_id, number_of_seats, pnr_number) VALUES (%s, %s, %s, %s)",
            (user_id, train_id, number_of_seats, pnr_number)
        )
        booking_id = cursor.lastrowid

        # Create passenger records
        passenger_query = "INSERT INTO passengers (booking_id, passenger_name, passenger_age, passenger_gender) VALUES (%s, %s, %s, %s)"
        passenger_data = [
            (booking_id, p['name'], p['age'], p['gender']) for p in passengers
        ]
        cursor.executemany(passenger_query, passenger_data)
        
        conn.commit()
        return jsonify({'message': 'Booking successful!', 'pnr': pnr_number}), 201
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({'message': f'Booking failed: {e}'}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

# 5. Booking Viewing Endpoints
# -----------------------------
@app.route('/api/bookings/user/<int:user_id>', methods=['GET'])
def get_user_bookings(user_id):
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT b.id as booking_id, b.pnr_number, t.train_name, t.train_number, 
                   s_source.station_name as source, s_dest.station_name as destination,
                   t.departure_time, t.arrival_time, b.number_of_seats, b.status, b.booking_date
            FROM bookings b 
            JOIN trains t ON b.train_id = t.id
            JOIN stations s_source ON t.source_station_id = s_source.id
            JOIN stations s_dest ON t.destination_station_id = s_dest.id
            WHERE b.user_id = %s ORDER BY b.booking_date DESC
        """
        cursor.execute(query, (user_id,))
        bookings = cursor.fetchall()

        for booking in bookings:
            cursor.execute("SELECT passenger_name, passenger_age, passenger_gender FROM passengers WHERE booking_id = %s", (booking['booking_id'],))
            booking['passengers'] = cursor.fetchall()
            
        return jsonify(bookings)
    except Error as e:
        return jsonify({'message': f"Database error: {e}"}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

@app.route('/api/bookings', methods=['GET'])
def get_all_bookings():
    conn = None
    cursor = None
    try:
        conn = create_db_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT b.id as booking_id, b.pnr_number, u.username, t.train_name, t.train_number,
                   s_source.station_name as source, s_dest.station_name as destination,
                   b.number_of_seats, b.status, b.booking_date
            FROM bookings b
            JOIN users u ON b.user_id = u.id
            JOIN trains t ON b.train_id = t.id
            JOIN stations s_source ON t.source_station_id = s_source.id
            JOIN stations s_dest ON t.destination_station_id = s_dest.id
            ORDER BY b.booking_date DESC
        """
        cursor.execute(query)
        bookings = cursor.fetchall()

        for booking in bookings:
            cursor.execute("SELECT passenger_name, passenger_age, passenger_gender FROM passengers WHERE booking_id = %s", (booking['booking_id'],))
            booking['passengers'] = cursor.fetchall()
        
        return jsonify(bookings)
    except Error as e:
        return jsonify({'message': f"Database error: {e}"}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()


# --- Main Execution ---
if __name__ == '__main__':
    app.run(debug=True)

