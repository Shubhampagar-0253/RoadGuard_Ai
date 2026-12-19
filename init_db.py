
# ==========================================
# ROADGUARD AI - DATABASE INITIALIZATION
# ==========================================

from backend.app.database import engine, Base
from backend.app import models

print("Creating database tables...")

# Create all tables defined using Base
Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")

# Display available tables
print("Tables:", Base.metadata.tables.keys())
