"""SEC mode: the app on real, public data that may be redistributed (data/public/).

Each UCITS ETF's composition is that of the US ETF tracking the same index, from SEC Form N-PORT
(public data, see docs/FUENTES_Y_LICENCIAS.md). The public URL serves the synthetic demo
(`app/demo.py`); this mode runs locally:

    .venv\\Scripts\\streamlit run app\\public.py
"""

import os
import runpy
from pathlib import Path

os.environ["RADIOGRAFIA_DATA"] = "public"
runpy.run_path(str(Path(__file__).with_name("streamlit_app.py")), run_name="__main__")
