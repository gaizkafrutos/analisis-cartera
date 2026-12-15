"""Public demo: the same app on the synthetic data in data/demo/ (no third-party data).

This is the entry point for the public deployment (Streamlit Community Cloud, main file
`app/demo.py`, dependencies from requirements.txt). Locally:

    .venv\\Scripts\\streamlit run app\\demo.py
"""

import os
import runpy
from pathlib import Path

os.environ["RADIOGRAFIA_DATA"] = "demo"
runpy.run_path(str(Path(__file__).with_name("streamlit_app.py")), run_name="__main__")
