import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./raizes.db")
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "")
ACCESS_TOKEN_MINUTES = int(os.getenv("ACCESS_TOKEN_MINUTES", "30"))
SEED_PASSWORDS = {
    "ADMIN": os.getenv("SEED_ADMIN_PASSWORD", "").strip(),
    "CLIENTE": os.getenv("SEED_CLIENT_PASSWORD", "").strip(),
    "COZINHA": os.getenv("SEED_KITCHEN_PASSWORD", "").strip(),
    "ATENDENTE": os.getenv("SEED_ATTENDANT_PASSWORD", "").strip(),
}

if len(JWT_SECRET_KEY) < 32:
    raise RuntimeError("Defina JWT_SECRET_KEY no .env usando uma chave aleatória com pelo menos 32 caracteres")
