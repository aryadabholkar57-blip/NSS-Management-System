CREATE DATABASE nss_management;
use nss_management;

CREATE TABLE volunteers (
    volunteer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    roll_no VARCHAR(30) NOT NULL,
    class VARCHAR(50),
    course VARCHAR(50),
    year VARCHAR(20),
    contact VARCHAR(15),
    email VARCHAR(100)
);
CREATE TABLE activities (
    activity_id INT AUTO_INCREMENT PRIMARY KEY,
    activity_name VARCHAR(150) NOT NULL,
    activity_date DATE NOT NULL,
    venue VARCHAR(150),
    activity_type VARCHAR(100),
    description TEXT,
    hours INT DEFAULT 0
);
CREATE TABLE attendance (
    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
    volunteer_id INT NOT NULL,
    activity_id INT NOT NULL,
    status ENUM('Present', 'Absent') NOT NULL,
    
    FOREIGN KEY (volunteer_id) REFERENCES volunteers(volunteer_id),
    FOREIGN KEY (activity_id) REFERENCES activities(activity_id)
);
CREATE TABLE nss_hours (
    hours_id INT AUTO_INCREMENT PRIMARY KEY,
    volunteer_id INT NOT NULL,
    activity_id INT NOT NULL,
    hours_completed INT NOT NULL,
    
    FOREIGN KEY (volunteer_id) REFERENCES volunteers(volunteer_id),
    FOREIGN KEY (activity_id) REFERENCES activities(activity_id)
);
CREATE TABLE notices (
    notice_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    notice_date DATE NOT NULL
);

DESCRIBE Volunteers;





