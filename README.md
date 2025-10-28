# ViewMap Camera Manager (Python + MySQL + CustomTkinter)

Desktop application for managing clients' CCTV cameras. It lets you list and sort cameras, add/edit/delete them from an Admin Panel (GUI), and persists data in a MySQL database (modeled in MySQL Workbench).

## Features
- Camera list with sorting (e.g., by name, status, location)
- Add / Edit / Delete cameras from an Admin Panel
- Quick filter / search (e.g., by client or camera name)
- MySQL-backed persistence (CRUD on app tables)
- Modern GUI built with **CustomTkinter**

## Tech Stack
- **Python 3.10+**
- **CustomTkinter** for the GUI
- **MySQL** server (schema designed in MySQL Workbench)
- **mysql-connector-python** (or **PyMySQL**) for DB access
- **python-dotenv** for environment variables

## Minimal Schema for the database (example)
```sql
CREATE TABLE client (
  id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(100) NOT NULL
);

CREATE TABLE camera (
  id INT PRIMARY KEY AUTO_INCREMENT,
  client_id INT NOT NULL,
  name VARCHAR(100) NOT NULL,
  ip_address VARCHAR(64),
  location VARCHAR(100),
  status ENUM('active','inactive') DEFAULT 'active',
  FOREIGN KEY (client_id) REFERENCES client(id)
);

