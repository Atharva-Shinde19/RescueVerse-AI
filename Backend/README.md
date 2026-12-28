# RescueVerse AI Backend

## 1. Requirements
- Python 3.10+
- VS Code (recommended)

## 2. Open terminal in `rescueverse-backend`

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Verify
Open:
- http://127.0.0.1:8000
- http://127.0.0.1:8000/docs
- http://127.0.0.1:8000/api/health

The SQLite database `rescueverse.db` is created automatically and seeded with four sample missions.

## 4. API endpoints
- `GET /api/health`
- `GET /api/dashboard/overview`
- `GET /api/missions`
- `POST /api/missions`
- `GET /api/missions/{mission_code}`
- `PATCH /api/missions/{mission_code}/status?status=Completed`
- `POST /api/incidents/upload` (multipart form: mission_code, image, optional latitude, longitude, description)
- `GET /api/incidents`

## 5. Connect frontend
In the React project create `src/services/api.js`:

```js
import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000",
});

export default api;
```

Install axios in frontend:
```bash
npm install axios
```

Create `.env` in frontend root:
```env
VITE_API_URL=http://127.0.0.1:8000
```

Restart Vite after changing `.env`.

## Important
This is the initial backend scaffold. Sample missions are seeded for UI integration. Image upload stores the original image and metadata; it does NOT run YOLO yet. Do not use sample data as live operational information. Add authentication, authorization, audit logging, secure file storage, validation and production deployment controls before real NDRF use.
