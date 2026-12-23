# RoadGuard AI

RoadGuard AI runs a YOLO road-damage detector behind a FastAPI service, with a
Streamlit dashboard for new inspections and inspection history. The detector
currently reports D00, D10, D20, and D40 classes.

## Run with Docker Compose

Requirements: Docker Engine with the Compose plugin, and the model weights at
`models/best.pt`.

From the repository root:

```shell
docker compose up --build -d
```

Open the frontend at `http://localhost:8501`. The API is available at
`http://localhost:8000`; its interactive API documentation is at
`http://localhost:8000/docs`.

The API uses CPU inference in this Compose setup. SQLite data and uploaded
images are stored in the `roadguard-database` and `roadguard-uploads` Docker
volumes. Stop the services with `docker compose down`; the volumes remain.
To remove stored inspections and images as well, run
`docker compose down --volumes`.

The API and frontend ports bind to localhost by default. To change them, set
`API_PORT` or `FRONTEND_PORT` in the environment before starting Compose.
For remote access, place the services behind a TLS-enabled reverse proxy and
add appropriate access control; this application does not implement user
authentication. SQLite is intended for a single API instance, not a
multi-replica deployment.

## Run locally

Create and activate a Python environment, then install `requirements.txt`.
Start the backend from the repository root:

```shell
python -m uvicorn backend.app.main:app --reload
```

In another terminal, start the frontend:

```shell
streamlit run frontend/app.py
```

By default, the frontend calls `http://127.0.0.1:8000`. Set
`ROADGUARD_API_URL` to use another backend address. The backend exposes
`/health`, `/predict`, `/inspections/`, and `/analytics/`.

## Model evaluation

Detection confidence and class frequency are not per-class accuracy. A
meaningful accuracy report requires a held-out, labeled dataset with ground
truth boxes for every class. The repository currently includes model weights
and a sample image, but no validation labels; therefore, no per-class accuracy
or improvement claim is made here. Inspection now defaults to a 1% confidence
threshold to surface additional candidate classes; this can increase false
positives and is not an accuracy improvement. Tune the threshold against
held-out labels before operational use.
