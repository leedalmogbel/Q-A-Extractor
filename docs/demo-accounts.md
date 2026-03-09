# Demo Accounts

Pre-configured demo accounts for local development and testing.

## Credentials

| Role    | Email              | Password   |
|---------|--------------------|------------|
| Teacher | teacher@demo.com   | demo1234   |
| Student | student@demo.com   | demo1234   |

## Setup

1. Navigate to the backend directory:

   ```bash
   cd backend
   ```

2. Activate the virtual environment:

   ```bash
   source venv/bin/activate
   ```

3. Run the seed script:

   ```bash
   python seed.py
   ```

The script is safe to re-run — it skips accounts that already exist.

## Usage

1. Start the backend server:

   ```bash
   uvicorn app.main:app --reload
   ```

2. Start the frontend:

   ```bash
   cd frontend
   npm run dev
   ```

3. Open http://localhost:5173 and log in with either demo account.

   - **Teacher** account: access to classroom management, quiz creation, and viewing results.
   - **Student** account: access to uploading PDFs, reviewing content, and taking quizzes.
