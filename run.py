import os
from app import create_app

app = create_app()

if __name__ == "__main__":
    port = os.getenv('FLASK_RUN_PORT')
    debug = os.getenv('FLASK_DEBUG')
    app.run(host='0.0.0.0', port=port, debug=debug, load_dotenv=False)
