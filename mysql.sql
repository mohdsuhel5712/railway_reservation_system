CREATE DATABASE IF NOT EXISTS railway_db;
USE railway_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(100)
);


CREATE TABLE IF NOT EXISTS trains (
    train_no INT PRIMARY KEY,
    train_name VARCHAR(100),
    source VARCHAR(50),
    destination VARCHAR(50),
    departure TIME,
    arrival TIME,
    seats INT,
    fare INT
);


CREATE TABLE IF NOT EXISTS bookings (
    pnr BIGINT PRIMARY KEY,
    user_id INT,
    train_no INT,
    journey_date DATE,
    seats_booked INT,
    status VARCHAR(20),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (train_no) REFERENCES trains(train_no)
);


INSERT INTO trains VALUES
(101, 'Express A', 'Delhi', 'Mumbai', '06:00', '18:00', 100, 250),
(102, 'Express B', 'Chennai', 'Bangalore', '07:00', '11:00', 80, 200),
(103, 'Express C', 'Hyderabad', 'Pune', '05:30', '14:00', 60, 300);
