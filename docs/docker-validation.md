# Docker verification — 2026-12-01

## Source and environment

- Branch: `codex/docker-setup`, based on `origin/Mock_Main` commit
  `df240e58b1f1cd84563553d1c4671b46aefa5ab8`.
- Changes remain uncommitted and unpublished. This report covers the local Docker
  implementation, not the unchanged remote branch.
- A separate fresh remote clone of that commit received the implementation files
  before building with `docker compose -p nosh-docker-check build --pull --no-cache`.
- No host Python environment, frontend dependencies, build output, or recipe
  index was copied into the build. Only the documented private environment and
  trained weights were supplied at runtime. Mac Ollama was intentionally reused.
- Docker Desktop on Apple Silicon; Linux ARM64 images. Engine 29.9.1,
  Compose 5.6.0, Node 22 build stage, Python 3.13 backend.
- CPU PyTorch `2.15.0+cpu` (`torch.version.cuda` is `None`); video tracking
  dependency `lap` installed at image build time.

## Results

| Check | Result |
| --- | --- |
| Frontend and backend clean builds | PASS |
| Python dependency consistency (`pip check`) | PASS |
| Image excludes `.env`, trained weights, and prebuilt Chroma index | PASS |
| Fresh index initialization | PASS: 51,090 CSV rows, 50,961 unique recipes |
| OCR and embedding model initialization | PASS |
| Readiness: configuration, MongoDB reads, Ollama models, YOLO inference, recipe retrieval, OCR | PASS |
| Frontend and backend container health | PASS |
| `/presentation` direct request and `/api/health` proxy | PASS |
| Missing configuration/services/weights/index/OCR readiness failures | PASS: nonzero exit and named remedies |
| Presentation browser suite against final containers | PASS |
| Temporary-account live API smoke | PASS |

The browser suite uses isolated API fixtures and covers the app walkthrough,
scan failure/retry, inventory gating, sample isolation/reset, serving and voice
controls, iframe validation, keyboard navigation, and desktop/mobile layouts.
It was run with `NOSH_TEST_ORIGIN=http://127.0.0.1:5174` and
`NOSH_TEST_API_PREFIX=/api`.

The separate live smoke test used the real MongoDB, trained model, recipe index,
and Mac Ollama. It passed registration/sign-in, image and video scans, retrieval,
save/open, recipe instructions with a serving selection, voice navigation and a
cooking question, and inventory consumption. It removed its unique account and
that account's inventory afterward. Shared recipe sources persisted by the normal
save endpoint were preserved.

Scans used synthetic image/video fixtures; this verifies the inference/upload
path, not accuracy on real refrigerator photos. Voice tests supplied text
transcripts; physical microphone capture and mobile transcription were not tested.
Other operating systems and CPU architectures were not tested.

MongoDB initially failed TLS handshakes from both the Mac and Docker. A later
connectivity check succeeded, and the final authenticated readiness and live tests
passed. No TLS verification was disabled and no database credentials were changed.

## Current local setup

The separate checkout is `../nosh-docker-setup` beside the original `nosh` folder.
Its ignored root `.env` selects project `nosh-docker-check`, image tag `clean-check`,
frontend port 5174, and backend port 8001, reusing the verified volumes.
Its ignored backend configuration and weights are symlinks to the original local
files. These machine-specific files are not committed.

- App: http://localhost:5174
- Presentation: http://localhost:5174/presentation
- API docs: http://localhost:8001/docs

From the Docker checkout:

```sh
docker compose ps
docker compose run --rm readiness
docker compose exec backend python scripts/smoke.py
docker compose down
docker compose up -d --wait
```

The smoke command deliberately creates a temporary account and performs writes
through normal app endpoints; use `readiness` for a read-only service check.
Ordinary shutdown preserves recipe and model volumes. See the root README for
fresh-clone setup, prerequisites, port overrides, and intentional data cleanup.
