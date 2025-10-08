from src.main import app

# This is the WSGI entry point for Vercel
# Export the Flask application as 'app'
# Vercel will automatically detect this variable

if __name__ == "__main__":
    app.run()