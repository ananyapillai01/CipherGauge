# CipherGauge 🔐
### Password Intelligence & Security Analyzer

CipherGauge is a password security analysis tool designed to help users understand password strength, identify common weaknesses, generate secure passwords, check for known data-breach exposure, and optionally detect password reuse.

It combines password guessability analysis, cryptographically secure password generation, breach checking through the Have I Been Pwned API, and locally stored password history protected using Argon2id.

---

## Features

### 1. Password Strength Analysis
- Evaluates password strength using `zxcvbn`.
- Assigns a strength score from 0 to 4.
- Examines password length and character composition.
- Detects predictable patterns and repeated characters.
- Estimates theoretical entropy based on character composition.
- Provides actionable recommendations for improvement.

### 2. Secure Password Generator
- Generates passwords using Python's `secrets` module.
- Supports configurable password lengths from 12 to 64 characters.
- Includes lowercase letters, uppercase letters, digits, and symbols.
- Uses a cryptographically secure random source.

### 3. Data Breach Exposure Check
- Integrates with the Have I Been Pwned (HIBP) Pwned Passwords API.
- Uses the k-anonymity model to protect password privacy.
- Calculates the SHA-1 hash locally.
- Sends only the first five characters of the hash to the API.
- Compares returned hash suffixes locally.
- Never sends the plaintext password or complete hash to HIBP.

### 4. Password Reuse Detection
- Optional password history functionality.
- Stores password hashes in a local SQLite database.
- Uses Argon2id for password hashing and verification.
- Detects previously used passwords within a local profile.
- Supports clearing saved password history.
- Retains a maximum of 50 password history entries per profile.

---

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Password analysis | zxcvbn |
| Password generation | Python secrets |
| Breach detection | Have I Been Pwned API |
| Password history | SQLite, Argon2id |
| Testing | pytest, pytest-cov |
| Version control | Git |

---

## Project Architecture

```text
CipherGauge/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   └── services/
│   │       ├── password_analyzer.py
│   │       ├── password_generator.py
│   │       ├── breach_checker.py
│   │       └── password_history.py
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── pytest.ini
│
├── frontend/
│   └── src/
│       ├── assets/
│       ├── components/
│       ├── hooks/
│       ├── pages/
│       ├── services/
│       ├── types/
│       ├── App.tsx
│       ├── App.css
│       └── index.css
│
├── docs/
│   └── screenshots/
│
└── README.md
```

---

## Getting Started

### Prerequisites

Install the following before running the project:

- Python 3.12 or later
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/ananyapillai01/CipherGauge.git
cd CipherGauge
```

### 2. Set up the backend

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend server:

```bash
uvicorn app.main:app --reload
```

The backend will run at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 3. Set up the frontend

Open a separate terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The frontend will be available at:

`http://localhost:5173`

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API health check |
| POST | `/api/analyze` | Analyze password strength |
| POST | `/api/generate` | Generate a secure password |
| POST | `/api/breach-check` | Check known breach exposure |
| POST | `/api/history/check` | Check and save password history |
| DELETE | `/api/history/clear` | Clear saved password history |

### Example Requests

**Analyze a password**

```json
{
  "password": "ExampleTest!927"
}
```

**Generate a password**

```json
{
  "length": 20
}
```

**Check password history**

```json
{
  "profile_id": "example-profile",
  "password": "ExampleTest!927"
}
```

**Clear password history**

```json
{
  "profile_id": "example-profile"
}
```

---

## Security Considerations

CipherGauge incorporates several security-conscious design decisions:

- **Password generation:** Uses Python's cryptographically secure `secrets` module rather than a standard pseudo-random generator.
- **Breach checking:** Uses HIBP k-anonymity so the plaintext password and complete SHA-1 hash are not transmitted to the breach-checking service.
- **Password history:** Uses Argon2id rather than storing plaintext passwords or reversible password representations.
- **Database queries:** Uses parameterized SQL queries.
- **Response caching:** API responses are marked `Cache-Control: no-store`.
- **Input validation:** Password length and other request fields are validated through Pydantic schemas.
- **History retention:** Limits saved password history to 50 entries per profile.

### Important Limitations

- Entropy is a theoretical character-pool estimate, not a definitive measure of real-world password guessability.
- SHA-1 is used only because it is part of the HIBP lookup protocol. It is not used for password storage.
- Password history is stored locally in SQLite and is optional.
- Profile IDs are pseudonymous identifiers, not authentication credentials. The current implementation does not provide account authentication or authorization.
- The application is a learning and demonstration project, not a replacement for a production password manager or a complete security auditing solution.

---

## Running Tests

Backend tests are written using pytest.

From the backend directory, activate the virtual environment and run:

```bash
pytest -v
```

To generate a coverage report:

```bash
pytest --cov=app --cov-report=term-missing
```

### Current Test Results

**40 tests passed**, covering:

- Password strength analysis
- Character composition and pattern detection
- Password generation and length validation
- HIBP breach-checking behaviour
- Password history and Argon2id storage
- API endpoint behaviour and input validation

---

## Future Improvements

Potential areas for further development:

- User authentication and secure profile management.
- Improved password-history access controls.
- Additional password pattern detection.
- More comprehensive security and integration testing.
- Deployment with production-grade configuration and HTTPS.

---

## Disclaimer

CipherGauge is developed for educational purposes to demonstrate password security concepts, basic cryptography, API integration, and secure application development.

**Never enter sensitive production credentials into an experimental or locally hosted application unless you have independently reviewed and trust its implementation.**

---

*CipherGauge | Password Intelligence & Security Analyzer*