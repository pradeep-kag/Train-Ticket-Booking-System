# 🚄 Rapid Rails — Train Ticket Booking System

A modern, full-stack Web Application for booking train tickets and managing station/train schedules. Featuring an interactive, beautifully styled dashboard for passengers and an administrative panel for schedule control.

---

## 🌟 Key Features

### 👤 Passenger (User) Dashboard
* **Dynamic Search & Discovery:** Instantly search for available trains between any two stations with seat availability indicators.
* **Seamless Ticket Booking:** Select passenger counts, fill in multi-passenger details (Name, Age, Gender), and reserve tickets with real-time seat reservation.
* **PNR Generation:** Automatic generation of unique, secure 10-digit Passenger Name Record (PNR) numbers for tracking.
* **Interactive E-Ticket:** Beautiful printable e-ticket with PNR, travel details, passenger rosters, and integrated browser print styling.
* **Booking History:** Keep track of current and historical bookings under "My Bookings."

### 🔑 Administrative Panel
* **Station Management:** Easily add new railway stations (with names and station codes) and remove deprecated ones.
* **Train Scheduler:** Add, edit, or delete trains, setting departure/arrival times, total capacities, and routing.
* **Passenger Ledger:** Global view of all passenger bookings across the entire system.

---

## 🛠️ Tech Stack
* **Frontend:** HTML5, CSS3, Tailwind CSS (via CDN), Google Fonts (Poppins), Responsive UI architecture.
* **Backend:** Python 3.13, Flask, Flask-CORS (Cross-Origin Resource Sharing).
* **Database:** MySQL (using `mysql.connector`).
* **Security:** Cryptographic SHA-256 password hashing.

---

## 🚀 Setup & Installation Instructions

### 1. Database Setup
Ensure that you have MySQL installed and running on your local machine.

1. Log into your MySQL console:
   ```bash
   mysql -u root -p
   ```
2. Create the project database:
   ```sql
   CREATE DATABASE train_db;
   USE train_db;
   ```
3. Create the required tables structure:
   ```sql
   -- Users Table
   CREATE TABLE users (
       id INT AUTO_INCREMENT PRIMARY KEY,
       username VARCHAR(50) UNIQUE NOT NULL,
       password VARCHAR(64) NOT NULL,
       email VARCHAR(100) UNIQUE NOT NULL,
       role ENUM('user', 'admin') DEFAULT 'user'
   );

   -- Stations Table
   CREATE TABLE stations (
       id INT AUTO_INCREMENT PRIMARY KEY,
       station_name VARCHAR(100) UNIQUE NOT NULL,
       station_code VARCHAR(10) UNIQUE NOT NULL
   );

   -- Trains Table
   CREATE TABLE trains (
       id INT AUTO_INCREMENT PRIMARY KEY,
       train_name VARCHAR(100) NOT NULL,
       train_number INT UNIQUE NOT NULL,
       source_station_id INT,
       destination_station_id INT,
       departure_time DATETIME NOT NULL,
       arrival_time DATETIME NOT NULL,
       total_seats INT NOT NULL,
       available_seats INT NOT NULL,
       FOREIGN KEY (source_station_id) REFERENCES stations(id) ON DELETE SET NULL,
       FOREIGN KEY (destination_station_id) REFERENCES stations(id) ON DELETE SET NULL
   );

   -- Bookings Table
   CREATE TABLE bookings (
       id INT AUTO_INCREMENT PRIMARY KEY,
       user_id INT,
       train_id INT,
       number_of_seats INT NOT NULL,
       pnr_number VARCHAR(10) UNIQUE NOT NULL,
       status VARCHAR(20) DEFAULT 'Confirmed',
       booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       FOREIGN KEY (user_id) REFERENCES users(id),
       FOREIGN KEY (train_id) REFERENCES trains(id) ON DELETE CASCADE
   );

   -- Passengers Table
   CREATE TABLE passengers (
       id INT AUTO_INCREMENT PRIMARY KEY,
       booking_id INT,
       passenger_name VARCHAR(100) NOT NULL,
       passenger_age INT NOT NULL,
       passenger_gender VARCHAR(20) NOT NULL,
       FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE
   );
   ```

### 2. Backend Setup
1. Open a terminal inside the project directory:
   ```bash
   cd train
   ```
2. Install the Python dependencies:
   ```bash
   pip install flask flask-cors mysql-connector-python
   ```
3. *(Optional)* Modify database credentials in `app.py` under `db_config`:
   ```python
   db_config = {
       'host': 'localhost',
       'user': 'root',      
       'password': 'YOUR_PASSWORD_HERE',  
       'database': 'train_db'
   }
   ```
4. Start the backend server:
   ```bash
   python app.py
   ```
   The server will run locally at `http://127.0.0.1:5000/`.

### 3. Frontend Setup
* Simply open `index.html` in any web browser or use a live server extension.
* The frontend automatically connects to the backend Flask API at `http://127.0.0.1:5000/api`.

---

## 🔌 API Documentation

| Endpoint | Method | Access | Description |
| :--- | :--- | :--- | :--- |
| `/api/register` | `POST` | Public | Registers a new passenger user |
| `/api/register-admin` | `POST` | Admin Key | Registers a new admin (requires secret key) |
| `/api/login` | `POST` | Public | Authenticates credentials and returns user role |
| `/api/stations` | `GET` | Public | Retrieves all available stations |
| `/api/stations` | `POST` | Admin | Adds a new station to the ledger |
| `/api/stations/<id>` | `DELETE` | Admin | Deletes an existing station |
| `/api/trains` | `GET` | Public | Retrieves scheduling for all trains |
| `/api/trains` | `POST` | Admin | Schedules a new train |
| `/api/trains/<id>` | `PUT` | Admin | Updates details of an existing train |
| `/api/trains/<id>` | `DELETE` | Admin | Cancels and removes a train scheduling |
| `/api/trains/search` | `GET` | Public | Searches active trains between source and destination |
| `/api/book` | `POST` | User | books a ticket and updates available seat counts |
| `/api/bookings/user/<id>` | `GET` | User | Retrieves user-specific bookings with passenger lists |
| `/api/bookings` | `GET` | Admin | Retrieves all active bookings globally |
