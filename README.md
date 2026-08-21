# KP Smart Tourism Command & Monitoring System POC

This is a runnable proof of concept for the STCMS project described in the tender/proposal documents. It demonstrates the core software workflows without external government integrations, native mobile apps, payment gateways, CCTV feeds, or production AI services.

## What This POC Includes

- STCMS command dashboard
- SOS incident creation and police dispatch tracking
- Realtime websocket event feed for police operators
- Tourist smart tracking simulation
- AI assistant demo for emergency, booking, itinerary, and advisory intents
- Foreign tourist e-registration with demo barcode generation
- Cultural heritage / point-of-interest catalogue
- Tourism marketplace listings
- Safety alerts and advisories
- KP Vista-Watch style analytics counters

## Tech Stack Used For POC

- Backend: FastAPI, SQLAlchemy, SQLite
- Frontend: React, Vite, CSS
- Realtime: FastAPI WebSockets

The tender mentions production technologies such as Swift, Kotlin, Nuxt.js, Nest.js, MySQL, and KP Data Centre hosting. For a local POC, this repository uses a faster single-machine stack so the workflows can be demonstrated immediately.

## Step 1: Run The Backend

From the project root:

```bash
.\myenv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\myenv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

If port `8000` is already in use, run:

```bash
.\myenv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8001 --reload
```

Backend docs:

```text
http://127.0.0.1:8000/docs
```

## Step 2: Run The Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

If the backend is running on `8001`, start the frontend like this:

```bash
$env:VITE_API_BASE_URL="http://127.0.0.1:8001"
npm run dev
```

Frontend URL:

```text
http://127.0.0.1:5173/
```

## Step 3: Demo Flow

1. Open the frontend.
2. Go to `tourist` and click `Trigger SOS`.
3. Go to `command` and verify the incident appears.
4. Click `Acknowledge` or `Resolve` to show police case tracking.
5. Go to `tourist` and click `Send Tracking Update` to show realtime location events.
6. Ask the AI assistant about hotels, routes, weather, or help.
7. Go to `registry` and issue a foreign tourist barcode.
8. Go to `catalog` to show POIs and marketplace records.
9. Go to `analytics` and publish a demo alert.

## Verification Commands

```bash
.\myenv\Scripts\python.exe -m compileall backend
cd frontend
npm run lint
npm run build
```
