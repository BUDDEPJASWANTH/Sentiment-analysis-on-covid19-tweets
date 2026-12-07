# Sentiment-analysis-on-covid19-tweets

## Vercel deployment

The root `vercel.json` configures the Vite frontend and FastAPI backend as
services. Browser API requests use `/api/*`; all other paths route to the
frontend. The Kafka consumer runs as a daemon and starts with zero instances.

Configure `DATABASE_URL` for the backend and daemon, and `KAFKA_BROKER` for the
daemon, in Vercel's environment settings. Vercel injects `BACKEND_URL` into the
daemon through its service binding; do not set it manually. Enable the daemon
only after configuring the external database and Kafka broker.

Model retraining is unavailable on Vercel because its filesystem is not
persistent. Inference still requires the model assets and sufficient runtime
memory.
