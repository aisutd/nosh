# NOSH

## One app, one launch path

Use the repository-root **Backend/** and **Frontend/**. Voice, memory,
personalization, inventory, substitutions, and serving controls run together there.
The old nested `nosh-backend/` app has been consolidated and removed. Stop old
backend and Vite processes before starting this checkout.

## Description

NOSH is an AI-powered student cooking assistant that turns ingredients from a
refrigerator photo or video into practical, budget-friendly meals. It combines
ingredient detection, recipe retrieval, and a voice interface for cooking
questions, substitutions, and step-by-step guidance.

Technologies include:

- Python and JavaScript
- React and Vite
- Three.js, React Three Fiber, and Drei
- FastAPI and MongoDB
- YOLO, OpenCV, and EasyOCR
- Hybrid RAG and vector search
- Speech-to-text and text-to-speech

## Project folders

- `Backend/` — FastAPI and MongoDB API
- `Frontend/` — React web app and interactive presentation
- `Mobile/` — Expo app showing the web app with native camera, microphone, and speech playback
- `docker/` and root `docker-compose.yml` — container builds and runtime configuration

## Setup

Run these commands from the repository root.

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r Backend/requirements.txt
Copy-Item Backend/.env.example Backend/.env
```

### macOS / Linux

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r Backend/requirements.txt
cp Backend/.env.example Backend/.env
```

Fill in `Backend/.env` with your own configuration. If it already exists,
skip the copy command to keep your existing configuration.

MongoDB and `SECRET_KEY` must be configured before running the app.

### Secret key

`SECRET_KEY` signs the login tokens. Generate your own with:

```sh
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output into `Backend/.env` as `SECRET_KEY=...`.

Get the `MONGO_URI` connection string privately from the team. It contains
database credentials.

## Set up RAG and run the backend

Before starting:

- Fill in `Backend/.env`.
- Put the trained model weights at the path configured by `MODEL_PATH`.
  The video detector currently references `Backend/models/best (1).pt`.
- Start Ollama with the models required by the backend configuration.

From the repository root, with your virtual environment activated:

```sh
cd Backend
python -m rag.build_embeddings
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Build the recipe index on first setup or when the recipe data changes.
For later launches, skip `python -m rag.build_embeddings`.

API docs: http://localhost:8000/docs

Health check: http://localhost:8000/health

The health check should list `recipes`, `inventory`, `voice`, and `memory`.

## Run the web app

In a second terminal, from the repository root:

```sh
cd Frontend
npm ci
npm run dev -- --host
```

Open http://localhost:5173 in **Google Chrome**.

Vite uses port 5173 strictly so a second accidental launch fails instead of
silently opening another app on 5174.

`VITE_API_URL` can override the backend address. Restart Vite after changing it.

## Presentation demo

NOSH includes an interactive presentation with a live app displayed inside an
animated 3D phone built with Three.js, React Three Fiber, and Drei.

After starting the web app, open:

http://localhost:5173/presentation

Keep the backend running to use scanning, recipe generation, inventory, and voice.

### Guided walkthrough

Open **Preparation → Open live phone** to sign in before presenting. Use
**Check / Retry readiness** to check backend reachability and sign-in. The health
endpoint alone does not verify MongoDB, model files, or Ollama. Prepare a scan
photo/video and test microphone permissions before the talk.

1. Begin the presentation and press **→** to introduce the problem.
2. Open **Scan fridge** in the phone. Press → to explain training and video tracking.
3. Scan ingredients, tap **Find Recipes**, and review substitutions. Press **→** to explain them.
4. **Save** a recipe, open **Saved**, and select it.
5. Adjust **Servings**, open **Steps**, and use a voice control or send a question.
6. Mark the recipe cooked, then open **My inventory**. Only opening the inventory
   screen reveals its presentation explanation.
7. Press → for the future of NOSH, then the thank-you screen.

**Hide bar** hides the top controls; use the small **Show bar** button to restore
them. **H** toggles the bar when focus is outside the phone and text fields.

**← / →** navigate explanations. At action checkpoints, →
shows what to do in the phone instead of skipping ahead. Click outside the phone
and controls before using arrow keys. Press **End** to jump to the wrap-up if you need to finish early.

**Use sample demo** starts a separate, clearly labeled tomato-pasta walkthrough.
Its scanning and voice replies are simulated; it makes no backend requests and
never changes your account or real inventory. **Reset sample** clears sample
state only. **Return to live app** restores the still-mounted live phone; any
live voice conversation is paused when switching to samples. **Reset presentation**
resets the talk without clearing the live app.

### Presentation checks

With Vite running, run `node Frontend/tests/presentation-smoke.cjs` from the repo
root with `NODE_PATH` pointing to a Playwright installation and Chrome installed.
For Docker, set `NOSH_TEST_ORIGIN=http://127.0.0.1:5173` and
`NOSH_TEST_API_PREFIX=/api` when running the same command (adjust the port if needed).
The test uses isolated API fixtures, not a real account, and covers the live UI
walkthrough, retry states, sample isolation/reset, inventory gating, keyboard
navigation, and desktop/mobile layouts.

### Dependencies

The presentation dependencies are included in `Frontend/package.json` and
installed by `npm ci`.

When changing dependencies, commit both `Frontend/package.json` and
`Frontend/package-lock.json`. Do not commit `node_modules/`.

## Run the phone app

In another terminal, from the repository root:

```sh
cd Mobile
npm ci
npx expo start
```

Scan the QR code with a compatible version of Expo Go. Phone and laptop must be
on the same Wi-Fi, and the backend and frontend must both be running.

Update the addresses in `Mobile/App.js` to match your laptop's local IP address.
On Windows, use `ipconfig` to find it. Make sure the frontend origin is allowed
by the CORS configuration in `Backend/main.py`.

### Voice on web and mobile

- The website uses browser speech recognition to turn speech into text.
- The Expo app records audio and sends it to `POST /voice/transcribe`.
- Both send the resulting text and cooking context to `POST /voice/turn`.
- Web replies use browser text-to-speech; mobile replies use native speech playback.

Browser microphone access requires HTTPS or localhost. Opening the website over
a plain HTTP LAN address on a phone may disable browser microphone access.

Mobile transcription requires `DEEPGRAM_API_KEY` in `Backend/.env`.

Voice uses the same signed-in user and current pantry as the rest of the app.
Do not run the desktop voice script for the web or Expo app.

Desktop users may still run `voice-agent/voice_agent.py`.

## Recipe endpoints

The image and JSON recipe endpoints live in `Backend/routes/pipeline.py`:

- `POST /recipes/from-image`: multipart `image` and optional `user_query`.
- `POST /recipes/from-detections`: JSON `detections.ingredients` entries with
  `name` and `confidence`, plus optional `user_query`.
- Both return `detections`, normalized `ingredients`, and the pipeline `result`.
- `no_recipes_found` is a valid result when no source satisfies ingredient constraints.

The root `nosh_pipeline.py` is a compatibility entry point delegating to
`Backend/nosh_pipeline.py`.

Root `requirements.txt` is for evaluation tooling;
`Backend/requirements.txt` is for the web application.

## Scanning endpoints

Scanning requires a login token.

- `POST /scan`: upload an image using the multipart field `image`.
- `POST /scan-video`: upload a video using the multipart field `video`.

The scan results include detected ingredient names. Video scanning also produces
tracking-based quantity estimates.

## Docker setup (macOS / Docker Desktop)

See [recorded build and runtime verification](docs/docker-validation.md) for the
tested source, environment, results, and limitations.

Docker runs the web frontend and backend. MongoDB remains the team's external
service and Ollama runs on your Mac. You do not need a host Python environment
or `node_modules` for this setup. Install Docker Desktop with Compose v2 or newer
and Ollama, start both, and allow several GB of disk space for images, models,
and the recipe index. Initial downloads and indexing can take several minutes.
The images use Node 22, Python 3.13, and CPU inference inside Linux containers.

### 1. Clone and configure

```sh
git clone --branch Mock_Main --single-branch https://github.com/aisutd/nosh.git nosh-docker
cd nosh-docker
git rev-parse HEAD
docker version
docker compose version
cp Backend/.env.example Backend/.env
mkdir -p Backend/models
cp /absolute/path/to/best.pt 'Backend/models/best (1).pt'
```

These commands require the Docker changes to be merged into `Mock_Main`; while
reviewing the change, use the Docker implementation branch instead. Skip the
`.env` copy if you already have configuration. Set `MONGO_URI` to the team's
connection string and `SECRET_KEY` to a private random signing key. Obtain the
credentials and trained `best.pt` from the team; neither is included in Git.
Both image and video detection require the exact destination filename
**`Backend/models/best (1).pt`**. Compose mounts it read-only at
`/app/models/best (1).pt`; missing weights cause startup to fail rather than
silently creating a directory. MongoDB Atlas must allow your network and account.

Generate a signing key without installing Python locally:

```sh
docker run --rm python:3.13-slim-bookworm python -c 'import secrets; print(secrets.token_hex(32))'
```

Store that value in `Backend/.env`. Optional `DEEPGRAM_API_KEY` is required only
for native mobile audio transcription, not browser speech recognition.
Never commit `.env`, model weights, or tokens. Avoid sharing `docker compose config`
output: it resolves and can display environment secrets.

### 2. Prepare Mac Ollama

Start the Ollama application (or run `ollama serve` in a separate terminal if it
is not already running), then:

```sh
ollama pull llama3.2
ollama pull gemma2
ollama list
```

Containers connect through `http://host.docker.internal:11434`. The readiness
command below checks access from Docker, not just from the Mac. See
[Docker host networking documentation](https://docs.docker.com/desktop/features/networking/networking-how-tos/)
and [Ollama configuration](https://docs.ollama.com/faq) if connectivity fails.
Do not start a second Ollama process on an occupied port. If a bind-address
change is needed, understand that binding to `0.0.0.0` can also expose Ollama to
your local network; use your firewall to restrict access.

### 3. Build, initialize, and start

Run all Compose commands from the repository root. In VS Code, **Terminal →
Run Task → NOSH Docker: …** exposes the same build, initialization, readiness,
start, and stop commands. Run initialization before starting on first setup:

```sh
docker compose build --pull --no-cache
docker compose run --rm init
docker compose run --rm readiness
docker compose up -d --wait
docker compose ps
```

`init` builds the recipe index from the tracked CSV and downloads embedding and
OCR models into named volumes. Run it before first startup and after recipe data
changes; stop the backend before rebuilding an existing index. Initialization is
explicit so normal restarts never repeat it. Model downloads need internet access.

Open [the app](http://localhost:5173), [the presentation](http://localhost:5173/presentation),
or [API docs](http://localhost:8000/docs). The frontend proxies `/api` to the backend,
so browser API calls continue to work when you change the frontend port.

Container health checks only confirm HTTP startup. `readiness` separately checks
configuration, authenticated MongoDB reads, required Ollama models, YOLO inference,
recipe retrieval, and installed OCR models. It exits nonzero with a named remedy
if any dependency fails, without printing connection strings. It does not prove
LLM response quality or microphone access; test those in the app.

### 4. Verify from a fresh clone

Use another clone, supply only the documented private configuration and weights,
and use an isolated project name and image tag. Do not copy `.venv`, `node_modules`,
`dist`, or a previously generated Chroma index. In that terminal:

```sh
export COMPOSE_PROJECT_NAME=nosh-clean-check
export NOSH_IMAGE_TAG=clean-check
export NOSH_FRONTEND_PORT=5174
export NOSH_BACKEND_PORT=8001
git rev-parse HEAD
docker compose build --pull --no-cache
docker compose run --rm init
docker compose run --rm readiness
docker compose up -d --wait
curl --fail http://localhost:5174/api/health
curl --fail --output /dev/null http://localhost:5174/presentation
docker compose ps
```

Use a dedicated test account to verify sign-in, image and video scanning, recipe
retrieval, saving/opening recipes, serving adjustments, voice questions, marking
cooked, and inventory deductions. Grant browser microphone access on localhost.
Confirm refreshing `/presentation` still loads the app. Changes should affect
only the test account's pantry and inventory; do not delete shared recipe records.
For a repeatable API smoke check, run `docker compose exec backend python scripts/smoke.py`.
It creates a unique test account, exercises image/video uploads with synthetic fixtures,
retrieval, saving, serving selection, text voice turns, and inventory consumption,
then deletes only that account and its inventory. Shared recipe sources persisted by
the normal save API remain. This does not measure photo detection accuracy or test
an actual microphone.

Record the commit, platform, build result, readiness results, and any failed flows.
A successful image build alone does not prove the services are usable.

### Configuration and troubleshooting

Compose supports these shell variables (or entries in a private root `.env`):

| Variable | Default | Purpose |
| --- | --- | --- |
| `NOSH_ENV_FILE` | `./Backend/.env` | Backend secrets file |
| `NOSH_MODEL_PATH` | `./Backend/models/best (1).pt` | Trained weights on host |
| `NOSH_OLLAMA_HOST` | `http://host.docker.internal:11434` | Ollama address from containers |
| `NOSH_FRONTEND_PORT` | `5173` | Local web port |
| `NOSH_BACKEND_PORT` | `8000` | Local API port |
| `NOSH_IMAGE_TAG` | `local` | Separate images for verification |
| `COMPOSE_PROJECT_NAME` | Derived from folder | Separate containers and volumes |

Ports bind to localhost. This setup does not expose the app to a physical phone
on Wi-Fi; use the documented development setup for that. Configuration changes
require `docker compose up -d --force-recreate`; source changes require a rebuild.
Do not run `init` while the backend is using that same index volume.

```sh
docker compose logs --tail=100 frontend backend
docker compose run --rm readiness
docker compose down
```

`down` removes containers and the project network, preserving generated data.
`docker compose down --volumes` also deletes **this project's** recipe index and
model caches, requiring initialization again; it does not delete MongoDB data or
host weights. Only use it when you intentionally want to reset that project.
Never use a global Docker prune command to clean up this app.

For occupied ports, set the overrides above instead of stopping unrelated apps.
For MongoDB failures, check credentials, network allowlisting, and permissions.
For missing recipes/OCR models, run `init`. For Ollama failures, check that both
models are installed and the container can reach the Mac. Container scan inference
uses CPU and may be slower than host inference. This setup targets Docker Desktop
on Apple Silicon; other platforms require their own build and runtime validation.

## Adding an endpoint

1. Make a file in `Backend/routes/` with `router = APIRouter()` and a function
   such as `@router.post("/name")`.
2. Register it in `Backend/main.py`: `app.include_router(yourfile.router)`.
3. Test it at http://localhost:8000/docs.

## Rules

- Never commit `.env` files or API keys.
- Keep private model weights and generated scan outputs out of commits.
- Commit dependency manifests and lockfiles when dependencies change.
- Do not commit virtual environments or `node_modules/`.