"""CIPHER visual theme and small generated brand mark."""

from io import BytesIO

from PIL import Image, ImageDraw
import streamlit as st


def brand_mark() -> BytesIO:
    """Generate a simple local mark in memory using Pillow."""
    image = Image.new("RGB", (72, 72), "#09131f")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((7, 7, 65, 65), radius=13, outline="#1fbdc4", width=3)
    draw.line((21, 37, 31, 47, 51, 24), fill="#42e0bb", width=5)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def apply_styles() -> None:
    st.markdown(
        """
        <style>
        :root { color-scheme: dark; }
        .stApp { background: #080f18; color: #e7edf5; }
        [data-testid="stSidebar"] { background: #0c1521; border-right: 1px solid #1b2b3b; }
        [data-testid="stHeader"] { background: rgba(8,15,24,.92); }
        h1, h2, h3 { color: #edf4fb; letter-spacing: -.025em; }
        p, label, [data-testid="stMarkdownContainer"] { color: #c2cedb; }
        [data-testid="stMetric"] {
            background: linear-gradient(145deg,#101d2b,#0d1722);
            border: 1px solid #203448; border-radius: 10px; padding: 14px 16px;
        }
        [data-testid="stMetricLabel"] { color: #8fa4b8; font-size: .79rem; }
        [data-testid="stMetricValue"] { color: #eff8ff; font-weight: 650; }
        .cipher-card {
            background: #0e1925; border: 1px solid #203448; border-radius: 10px;
            padding: 16px 18px; margin: 8px 0;
        }
        .muted { color: #90a4b8; font-size: .88rem; }
        .eyebrow { color: #42d4c0; font-size: .72rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; }
        .status-pill { border-radius: 999px; padding: 3px 9px; font-size: .76rem; font-weight: 700; }
        .stButton > button, .stDownloadButton > button {
            border: 1px solid #257d88; border-radius: 7px; background: #102b35; color: #dffbfa;
        }
        .stButton > button:hover, .stDownloadButton > button:hover { border-color: #42d4c0; color: white; }
        div[data-baseweb="tab-list"] { gap: 12px; }
        .block-container { max-width: 1440px; padding-top: 1.6rem; padding-bottom: 3rem; }
        [data-testid="stDataFrame"] { border: 1px solid #203448; border-radius: 8px; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def configure_plotly(figure):
    figure.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#c2cedb", "family": "Inter, Segoe UI, sans-serif"},
        margin={"l": 8, "r": 8, "t": 28, "b": 8},
        legend={"bgcolor": "rgba(0,0,0,0)"},
        xaxis={"gridcolor": "#1e3040", "zerolinecolor": "#1e3040"},
        yaxis={"gridcolor": "#1e3040", "zerolinecolor": "#1e3040"},
    )
    return figure


def style_severity_column(frame, column: str = "severity"):
    """Render consistent, tinted severity badges in Streamlit data tables."""
    styles = {
        "critical": "background-color: #4b202a; color: #ff9aa6; font-weight: 700;",
        "high": "background-color: #4c2b19; color: #ffc18f; font-weight: 700;",
        "medium": "background-color: #423a18; color: #f4db7c; font-weight: 700;",
        "low": "background-color: #153a34; color: #82e2cd; font-weight: 700;",
    }
    return frame.style.map(
        lambda value: styles.get(str(value).lower(), ""),
        subset=[column],
    )
