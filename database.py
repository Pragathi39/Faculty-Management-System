import os
import mysql.connector
from mysql.connector import Error


def get_db_config():
    return {
        "host": os.environ.get("MYSQLHOST", "localhost").strip(),
        "user": os.environ.get("MYSQLUSER", "root").strip(),
        "password": os.environ.get("MYSQLPASSWORD", "").strip(),
        "database": os.environ.get("MYSQLDATABASE", "faculty_workload_db").strip(),
        "port": int(os.environ.get("MYSQLPORT", "3306").strip()),
        "connection_timeout": 10,
        "use_pure": True,
    }


def get_db():
    return mysql.connector.connect(**get_db_config())


def init_db():
    config = get_db_config()
    if "MYSQLDATABASE" not in os.environ:
        server_config = config.copy()
        server_config.pop("database")
        conn = mysql.connector.connect(**server_config)
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{config['database']}`")
        cursor.close()
        conn.close()

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS faculty (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(120) NOT NULL,
        department VARCHAR(100) NOT NULL,
        phone VARCHAR(20) NULL,
        designation VARCHAR(100) NOT NULL,
        owner_hod_id INT NULL
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(80) UNIQUE NOT NULL,
        email VARCHAR(254) NULL UNIQUE,
        password_hash VARCHAR(255) NOT NULL,
        role ENUM('HOD','Faculty') NOT NULL,
        status ENUM('pending','approved','rejected') NOT NULL DEFAULT 'approved',
        faculty_id INT NULL,
        FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE SET NULL
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS workload (
        id INT AUTO_INCREMENT PRIMARY KEY,
        faculty_id INT NOT NULL,
        subject VARCHAR(150) NOT NULL,
        class_name VARCHAR(80) NOT NULL,
        semester VARCHAR(40) NOT NULL,
        hours INT NOT NULL,
        FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE CASCADE
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS timetable (
        id INT AUTO_INCREMENT PRIMARY KEY,
        faculty_id INT NOT NULL,
        subject VARCHAR(150) NOT NULL,
        class_name VARCHAR(80) NOT NULL,
        semester VARCHAR(40) NOT NULL,
        day VARCHAR(20) NOT NULL,
        period VARCHAR(30) NOT NULL,
        start_time VARCHAR(20) NOT NULL,
        end_time VARCHAR(20) NOT NULL,
        room VARCHAR(80) DEFAULT '',
        FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE CASCADE
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS duties (
        id INT AUTO_INCREMENT PRIMARY KEY,
        faculty_id INT NOT NULL,
        duty VARCHAR(150) NOT NULL,
        details TEXT,
        FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE CASCADE
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS password_reset_codes (
        user_id INT PRIMARY KEY,
        code_hash VARCHAR(255) NULL,
        expires_at DATETIME NOT NULL,
        created_at DATETIME NOT NULL,
        attempts INT NOT NULL DEFAULT 0,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    conn.commit()
    cursor.close()
    conn.close()