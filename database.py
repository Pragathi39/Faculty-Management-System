import os

import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": os.environ.get("MYSQLHOST", "localhost"),
    "user": os.environ.get("MYSQLUSER", "root"),
    "password": os.environ.get("MYSQLPASSWORD", ""),
    "database": os.environ.get("MYSQLDATABASE", "faculty_workload_db"),
    "port": int(os.environ.get("MYSQLPORT", "3306")),
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

def init_db():
    if "MYSQLDATABASE" not in os.environ:
        server_config = DB_CONFIG.copy()
        server_config.pop("database")
        conn = mysql.connector.connect(**server_config)
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS faculty_workload_db")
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
        designation VARCHAR(100) NOT NULL
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(80) UNIQUE NOT NULL,
        email VARCHAR(254) NULL UNIQUE,
        password_hash VARCHAR(255) NOT NULL,
        role ENUM('HOD','Faculty') NOT NULL,
        faculty_id INT NULL,
        FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE SET NULL
    )
    """)
    cursor.execute("SHOW COLUMNS FROM faculty LIKE 'phone'")
    if cursor.fetchone() is None:
        cursor.execute("ALTER TABLE faculty ADD COLUMN phone VARCHAR(20) NULL")
    cursor.execute("SHOW COLUMNS FROM faculty LIKE 'email'")
    if cursor.fetchone() is not None:
        cursor.execute("ALTER TABLE faculty DROP COLUMN email")

    cursor.execute("SHOW COLUMNS FROM faculty LIKE 'owner_hod_id'")
    if cursor.fetchone() is None:
        cursor.execute("ALTER TABLE faculty ADD COLUMN owner_hod_id INT NULL")

    cursor.execute("""
        SELECT id FROM users
        WHERE role='HOD'
        ORDER BY id
        LIMIT 1
    """)
    first_hod = cursor.fetchone()
    if first_hod is not None:
        cursor.execute(
            "UPDATE faculty SET owner_hod_id=%s WHERE owner_hod_id IS NULL",
            (first_hod[0],),
        )

    cursor.execute("""
        SELECT 1 FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA=DATABASE()
          AND TABLE_NAME='faculty'
          AND COLUMN_NAME='owner_hod_id'
          AND REFERENCED_TABLE_NAME='users'
        LIMIT 1
    """)
    if cursor.fetchone() is None:
        cursor.execute("""
            ALTER TABLE faculty
            ADD CONSTRAINT fk_faculty_owner_hod
            FOREIGN KEY (owner_hod_id) REFERENCES users(id)
            ON DELETE SET NULL
        """)

    cursor.execute("SHOW COLUMNS FROM users LIKE 'email'")

    if cursor.fetchone() is None:
        cursor.execute("ALTER TABLE users ADD COLUMN email VARCHAR(254) NULL UNIQUE")

    cursor.execute("SHOW COLUMNS FROM users LIKE 'status'")

    if cursor.fetchone() is None:
        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN status ENUM(
                'pending',
                'approved',
                'rejected'
            ) NOT NULL DEFAULT 'approved'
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
    conn.commit()
    cursor.close()
    conn.close()
