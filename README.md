#  NETURAL SCAN OCR – Intelligent Data Extraction System

An advanced full-stack OCR (Optical Character Recognition) web application that extracts text from images and PDFs, with user authentication and history tracking.

---

##  Features

###  OCR Capabilities

* Extract text from **Images (PNG, JPG, JPEG)**
* Extract text from **PDF (multi-page support)**
* Page-wise structured output
* Word & character count

###  Authentication System

* User Signup & Login
* Secure session-based authentication
* Logout functionality

###  Data & History

* Save extracted text to database
* View **user-specific extraction history**
* Privacy-safe (data isolated per user)

###  Modern UI

* Drag & Drop file upload
* Animated futuristic interface
* Tab-based page viewing
* Download extracted text
* Multi-page scrollable layout

---

##  Tech Stack

### Backend

* Python (Flask)
* Werkzeug

### OCR

* Tesseract OCR / Custom OCR Engine

### Database

* MySQL

### Frontend

* HTML5, CSS3, JavaScript

### Tools

* Poppler (PDF processing)

---

##  Project Structure

```
project/
│
├── app.py
├── main.py
├── ocr_engine.py
├── db_config.py
│
├── templates/
│   └── index.html
|   └── login.html
│
|
│
├── uploads/
│
├── requirements.txt
└── README.md
```

---

##  Installation & Setup

###  Clone the Repository

```
git clone https://github.com/your-username/nexus-ocr.git
cd nexus-ocr
```

---

###  Create Virtual Environment

```
python -m venv venv
venv\Scripts\activate   (Windows)
```

---

###  Install Dependencies

```
pip install -r requirements.txt
```

---

###  Install OCR Dependencies

#### 🔹 Tesseract

Download and install from:
https://github.com/tesseract-ocr/tesseract

Add to PATH:

```
C:\Program Files\Tesseract-OCR
```

#### 🔹 Poppler (for PDFs)

Extract and add to PATH:

```
C:\poppler\poppler-25.12.0\Library\bin
```

---

##  Database Setup (MySQL)

### Create Database

```sql
CREATE DATABASE ocr_db;
```

---

### Users Table

```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100),
    email VARCHAR(100),
    password VARCHAR(255)
);
```

---

### OCR Results Table

```sql
CREATE TABLE ocr_results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    file_name VARCHAR(255),
    extracted_text LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

### Configure DB Connection (`db_config.py`)

```python
import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="your_password",
        database="ocr_db"
    )
```

---

## Running the Application

```
python app.py
```

Open browser:

```
http://127.0.0.1:5000
```

---

## API Endpoints

| Endpoint                   | Method | Description       |
| -------------------------- | ------ | ----------------- |
| `/api/signup`              | POST   | Register new user |
| `/api/login`               | POST   | Login user        |
| `/api/logout`              | GET    | Logout user       |
| `/api/process`             | POST   | Process OCR       |
| `/api/history`             | GET    | Get user history  |
| `/api/download/<filename>` | GET    | Download text     |

---

## Workflow

1. User uploads file
2. Flask backend processes request
3. OCR extracts text
4. Data is:

   * Displayed on UI
   * Stored in MySQL (if logged in)
5. User can:

   * View results
   * Download file
   * Check history

---

## Privacy & Security

* User data is isolated using `user_id`
* Only logged-in users can access their history
* Sessions used for authentication

---

## Challenges Faced

* PDF OCR setup using Poppler
* Handling large file uploads
* Database integration with Flask
* Session management
* UI responsiveness

---

## Future Enhancements

* Google OAuth Login
* Multi-language OCR
* AI-based text summarization
* Cloud deployment (AWS / Render)
* File storage optimization

---

## Screenshots

(Add screenshots here for better presentation)

---

## Conclusion

NEUTRAL SCAN OCR is a complete full-stack solution for document text extraction, combining OCR technology with a modern UI and secure backend. It demonstrates real-world application development with scalability and usability.

---

## References

* Flask Documentation
* Tesseract OCR Docs
* MySQL Docs
* MDN Web Docs

---

## Author

Navya Jain

---
