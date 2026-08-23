# Free deployment: StegoSuite + Render + MongoDB Atlas

## What is deployed
- `stegosuite-api`: FastAPI backend on Render Free.
- `stegosuite-frontend`: React/Vite static site on Render Free.
- MongoDB Atlas Free cluster: shared database + GridFS for original/stego media.

Render supports FastAPI with `pip install -r requirements.txt` and
`uvicorn main:app --host 0.0.0.0 --port $PORT`. Static Vite sites use
`npm ci && npm run build` and publish `dist`.

## 1. Create MongoDB Atlas
1. Create an Atlas project and choose an M0 Free cluster.
2. Create a database user.
3. In Network Access, allow the Render backend to connect. For a small
   demo, `0.0.0.0/0` is the simplest option; use a stronger network setup
   for production.
4. Copy the `mongodb+srv://...` connection string.

## 2. Put this project in GitHub
The repository root should contain `backend/`, `frontend/`, and `render.yaml`.
Do NOT commit `backend/.env` or a MongoDB password.

## 3. Deploy with Render Blueprint
1. Render Dashboard -> New -> Blueprint.
2. Connect the GitHub repository.
3. Render will read `render.yaml` and create the API and frontend.
4. When prompted for `MONGO_URI`, paste the Atlas connection string.
5. Set `CORS_ORIGINS` to the frontend URL Render gives you, e.g.
   `https://stegosuite-frontend.onrender.com`.
6. After the API is created, set the frontend's `VITE_API_BASE_URL` to the
   API URL, e.g. `https://stegosuite-api.onrender.com`, then redeploy the
   frontend. Vite embeds this variable during the build.

## 4. Test
Open:
- API health: `https://<api>.onrender.com/health`
- API docs: `https://<api>.onrender.com/docs`
- Frontend: `https://<frontend>.onrender.com`

Register/login, embed an image, download the stego image, then use another
browser/computer to decode that exact stego file against the same frontend.
The backend finds the matching SHA-256 record and retrieves the original
cover from MongoDB GridFS, so the second computer does not need the original.

## Important free-tier behavior
Render Free web services can spin down after inactivity, so the first request
after idle time can be slow. MongoDB Atlas Free clusters are suitable for
small development/demo workloads and have a storage limit; monitor usage.
