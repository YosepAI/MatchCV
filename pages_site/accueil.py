"""Home page: shows the presentation site (site_vitrine/index.html) full screen."""
from pathlib import Path

import streamlit as st

SITE = Path(__file__).parent.parent / "site_vitrine" / "index.html"

# Hide Streamlit's own header, sidebar and margins: the site takes the whole window.
st.html("""
<style>
[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
.block-container { padding: 0; max-width: 100%; }
iframe { position: fixed; inset: 0; width: 100vw !important; height: 100vh !important; border: 0; z-index: 1000; }
</style>
""")

page = SITE.read_text(encoding="utf-8")
if hasattr(st, "iframe"):            # recent Streamlit versions
    st.iframe(page, height=800)
else:                                # older Streamlit versions
    import streamlit.components.v1 as components
    components.html(page, height=800, scrolling=True)
