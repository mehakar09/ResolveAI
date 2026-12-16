from backend.app.database.connection import engine

try:
    with engine.connect() as connection:
        print("Database connected successfully!")

except Exception as e:
    print("Connection failed:", e)