"""All settings come from environment variables, so no secrets live in the code."""
import os

# Which websites may call this API from a browser. Comma-separated list.
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()]
