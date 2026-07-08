# Sleep Oracle 🌙

Predict sleep disorder risk (Insomnia / Sleep Apnea / No Disorder) from lifestyle and
health inputs, using a scikit-learn Random Forest model served through a Python
serverless function, with a React + Vite + Tailwind frontend.

This project is configured to deploy on **Vercel** as a single project: static
frontend + `/api/*` Python serverless function, no separate backend host needed.

## Project structure

```
.
├── api/
│   ├── index.py        # Flask app (WSGI) — Vercel Python serverless function
│   ├── model.pkl        # Trained RandomForestClassifier
│   └── encoders.pkl     # LabelEncoders (occupation, target classes)
├── frontend/            # React + Vite + Tailwind app
├── dataset/             # Source CSV used to train the model
├── retrain_model.py      # Script to regenerate model.pkl / encoders.pkl
├── requirements.txt      # Python deps for the api/ function
└── vercel.json           # Build + routing configuration
```

## Local development

**Frontend**

```bash
cd frontend
npm install
npm run dev
```

**API (optional, for testing the Python function directly)**

```bash
pip install -r requirements.txt
python -c "from api.index import app; app.run(port=5000, debug=True)"
```

Or, with the [Vercel CLI](https://vercel.com/docs/cli) installed, run the whole
project (frontend + API) the same way it behaves in production:

```bash
vercel dev
```

## Deploying to Vercel

See [DEPLOYMENT.md](./DEPLOYMENT.md) for step-by-step instructions.

## API

- `POST /api/predict` — body: `{ gender, age, occupation, sleep_duration, quality_of_sleep, physical_activity, stress_level, bmi_category, blood_pressure, heart_rate, daily_steps }` → `{ prediction, probabilities, status }`
- `GET /api/health` — `{ status: "healthy", model: "loaded" }`

## Retraining the model

```bash
pip install -r requirements.txt
python retrain_model.py
```

This regenerates `api/model.pkl` and `api/encoders.pkl` in place.

## Disclaimer

This tool is for educational/demo purposes only and is **not** a medical diagnosis.
