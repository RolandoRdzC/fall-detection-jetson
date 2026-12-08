CREATE DATABASE IF NOT EXISTS elderly_care;
USE elderly_care;

CREATE TABLE incident_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    camera_id VARCHAR(50) NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    confidence FLOAT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    staff_status VARCHAR(20) DEFAULT 'UNACKNOWLEDGED'
);

CREATE TABLE ai_metrics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    incident_id INT,
    was_true_positive BOOLEAN,
    false_positive_reason VARCHAR(255),
    logged_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (incident_id) REFERENCES incident_logs(id)
);
