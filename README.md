# StegoSuite

StegoSuite is a React + FastAPI multimedia steganography workbench for hiding and extracting messages from images and audio. It also includes manual evaluation tools and operation history.

## Features

- Image and audio hide/extract workflows
- Password-protected payloads
- Evaluation endpoints for image, audio, message, and image-comparison metrics
- Evaluation UI with metric cards/charts
- Automatic evaluation of decoded media when supported by the backend
- Per-user operation history and dashboard activity
- bcrypt password hashing, including lazy migration of legacy plaintext accounts
- Environment-based MongoDB, CORS, and frontend API configuration

## Project structure

- `backend/` — FastAPI application, MongoDB services, steganography logic, evaluation routes
- `frontend/` — Vite/React application

## Backend setup

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` and set:

- `MONGO_URI` — your MongoDB connection string
- `MONGO_DB_NAME` — database name (defaults to `steganography`)
- `CORS_ORIGINS` — comma-separated frontend origins, for example `http://localhost:5173`

Start the API:

```bash
uvicorn main:app --reload --port 8000
```

Never commit the real `.env` file or database credentials.

## Frontend setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Set `VITE_API_BASE_URL` in `frontend/.env` when the backend is not running at the local default. Do not ship `node_modules`; regenerate it with `npm install` on the target machine.

For a production build:

```bash
npm run build
```

## Navigation

The authenticated sidebar provides Dashboard, Image/Audio Hide, Image/Audio Extract, History, and Evaluate. History reads from `/history/{user_id}` and Evaluate is available at `/evaluate`.

## Security notes

Passwords are stored as bcrypt hashes. Existing accounts created by older versions with plaintext passwords are migrated to bcrypt after a successful login. MongoDB credentials are loaded from environment variables rather than source code.


## FREE DEPLOYMENT
See `DEPLOY_FREE.md` for Render + MongoDB Atlas deployment. The backend now stores cover/stego media in MongoDB GridFS so the shared decode/evaluation feature works across different computers.
