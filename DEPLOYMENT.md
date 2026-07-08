# Deploying Sleep Oracle to Vercel

This project deploys as **one** Vercel project containing both the static
frontend and the Python API — there's no separate backend service to stand up.

## Option A — Vercel Dashboard (recommended)

1. Push this repository to GitHub (or GitLab/Bitbucket).
2. Go to https://vercel.com/new and import the repository.
3. Vercel will read `vercel.json` automatically. You shouldn't need to change
   any project settings — the build command, output directory, and API
   function are all defined there. Just click **Deploy**.
4. Once deployed, your app is live at `https://<your-project>.vercel.app`.
   - Frontend: `/`
   - API: `/api/predict`, `/api/health`

## Option B — Vercel CLI

```bash
npm i -g vercel
cd sleep-oracle          # project root (this folder)
vercel                   # first deploy, follow the prompts
vercel --prod            # promote to production
```

## How it's wired up

- `vercel.json`:
  - `buildCommand` builds the React app (`cd frontend && npm install && npm run build`).
  - `outputDirectory` points Vercel at `frontend/dist` for the static site.
  - `functions."api/index.py"` bundles `model.pkl` / `encoders.pkl` alongside
    the Python function via `includeFiles`.
  - `rewrites` sends any `/api/*` request to the `api/index.py` serverless
    function, which is a Flask app exposing `/api/predict` and `/api/health`.
- `requirements.txt` at the project root is picked up automatically by
  Vercel's Python runtime and installed for `api/index.py`.
- The frontend calls `/api/predict` using a same-origin relative path (see
  `frontend/src/App.jsx`), so there's no CORS configuration to manage and no
  `VITE_API_URL` environment variable required in production.

## Verifying after deploy

```bash
curl https://<your-project>.vercel.app/api/health
curl -X POST https://<your-project>.vercel.app/api/predict \
  -H "Content-Type: application/json" \
  -d '{"gender":1,"age":30,"occupation":9,"sleep_duration":6.5,"quality_of_sleep":6,"physical_activity":45,"stress_level":7,"bmi_category":1,"blood_pressure":130,"heart_rate":80,"daily_steps":6000}'
```

You should get back `{"status":"healthy","model":"loaded"}` and a JSON
prediction respectively.

## Notes / limits

- The Python function bundle (scikit-learn + pandas + numpy + the two `.pkl`
  files, under 1&nbsp;MB combined) comfortably fits within Vercel's serverless
  function size limits on the Hobby and Pro plans.
- Cold starts take a bit longer the first time the function runs after being
  idle, since it has to import scikit-learn/pandas — this is normal for any
  ML-serving serverless function and does not indicate a problem.
