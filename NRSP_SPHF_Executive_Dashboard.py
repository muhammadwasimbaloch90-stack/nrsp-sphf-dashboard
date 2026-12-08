import streamlit as st
import pandas as pd
import plotly.express as px

from io import BytesIO

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    Image
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4, landscape, portrait

st.set_page_config(
    page_title="NRSP SPHF MIS Dashboard",
    layout="wide",
    page_icon="🏠"
)

# =========================
# LOGO FILE NAMES (kept consistent everywhere in this file)
# =========================

NRSP_LOGO = "NRSP_Logo.png"
SPHF_LOGO = "SPHF_Logo.png"
GOVT_LOGO = "Govt_Balochistan.png"

# Developer photo: put your picture next to this file with ANY of these names
PROFILE_PIC_CANDIDATES = [
    "Waseem_Baloch.jpg", "Waseem_Baloch.jpeg", "Waseem_Baloch.png",
    "Profile.jpg", "Profile.jpeg", "Profile.png", "My_Photo.jpg", "My_Photo.png",
]
DEV_NAME = "Waseem Baloch"
DEV_TITLE = "MIS – M&E Officer · NRSP SPHF Project"

import base64 as _b64
import os as _os


_PIC_STEMS = ["waseem_baloch", "waseem baloch", "waseem-baloch", "waseembaloch",
              "waseem", "profile", "my_photo", "photo", "me"]
_PIC_EXTS = (".png", ".jpg", ".jpeg", ".webp")


def _search_dirs():
    dirs = []
    try:
        dirs.append(_os.path.dirname(_os.path.abspath(__file__)))
    except Exception:
        pass
    dirs += [_os.getcwd(), _os.path.join(_os.getcwd(), "assets"),
             _os.path.join(_os.getcwd(), "images")]
    return [d for d in dict.fromkeys(dirs) if _os.path.isdir(d)]


def _find_profile_pic():
    """Case-insensitive search (Linux/Streamlit Cloud is case-sensitive)."""
    for d in _search_dirs():
        files = {f.lower(): f for f in _os.listdir(d)}
        for stem in _PIC_STEMS:
            for ext in _PIC_EXTS:
                if stem + ext in files:
                    return _os.path.join(d, files[stem + ext])
    return None


@st.cache_data(show_spinner=False)
def _profile_pic_uri_cached(path, mtime):
    """Square-crop (face-friendly, top biased), resize and embed as base64."""
    from PIL import Image as _PILImage
    im = _PILImage.open(path)
    try:
        from PIL import ImageOps as _ImageOps
        im = _ImageOps.exif_transpose(im)
    except Exception:
        pass
    has_alpha = im.mode in ("RGBA", "LA") or "transparency" in im.info
    im = im.convert("RGBA" if has_alpha else "RGB")
    w, h = im.size
    side = min(w, h)
    left = (w - side) // 2
    top = 0 if h > w else (h - side) // 2          # keep the face when portrait
    im = im.crop((left, top, left + side, top + side)).resize((420, 420))
    buf = BytesIO()
    if has_alpha:
        im.save(buf, "PNG", optimize=True); mime = "image/png"
    else:
        im.save(buf, "JPEG", quality=90); mime = "image/jpeg"
    return f"data:{mime};base64," + _b64.b64encode(buf.getvalue()).decode()


def _profile_pic_uri():
    p = _find_profile_pic()
    if not p:
        return None
    try:
        return _profile_pic_uri_cached(p, _os.path.getmtime(p))
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def _logo_uri(path):
    try:
        with open(path, "rb") as f:
            return "data:image/png;base64," + _b64.b64encode(f.read()).decode()
    except Exception:
        return ""


def profile_avatar_html(size=130, ring=True):
    """Styled round photo: spinning gradient ring, pulsing halo, verified badge."""
    uri = _profile_pic_uri()
    inner = (
        f'<img src="{uri}" alt="{DEV_NAME}">' if uri
        else '<span class="dev-initials">WB</span>'
    )
    return (
        f'<div class="dev-avatar" style="width:{size}px;height:{size}px;">'
        f'<div class="dev-photo">{inner}</div>'
        f'<span class="dev-check" style="width:{max(22, size//5)}px;height:{max(22, size//5)}px;'
        f'font-size:{max(12, size//10)}px;">✔</span></div>'
    )


DEV_CSS = """
<style>
.dev-avatar { position: relative; margin: 0 auto; border-radius: 50%; }
/* spinning gradient ring (only the ring rotates - cheap for the GPU) */
.dev-avatar::before {
    content: ""; position: absolute; inset: -7px; border-radius: 50%;
    background: conic-gradient(from 0deg, #00e5a0, #1e88e5, #b042ff, #ff7a00, #ffd54f, #00e5a0);
    animation: ringSpin 5s linear infinite; will-change: transform;
}
/* pulsing soft halo */
.dev-avatar::after {
    content: ""; position: absolute; inset: -14px; border-radius: 50%;
    background: radial-gradient(circle, rgba(255,213,79,.55) 0%, rgba(255,213,79,0) 70%);
    animation: haloPulse 2.8s ease-in-out infinite; z-index: -1; will-change: transform, opacity;
}
.dev-photo {
    position: relative; z-index: 1; width: 100%; height: 100%; border-radius: 50%;
    border: 4px solid #fff; background: #fff; overflow: hidden;
    box-shadow: 0 12px 30px rgba(0,0,0,.35);
    animation: floaty 4s ease-in-out infinite;
}
.dev-photo img { width: 100%; height: 100%; object-fit: cover; display: block; }
.dev-initials {
    width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
    font-family: 'Poppins', sans-serif; font-weight: 800; font-size: 40px; color: #fff;
    background: linear-gradient(135deg, #0e9a6a, #063d1e);
}
.dev-check {
    position: absolute; right: 2%; bottom: 4%; z-index: 3; border-radius: 50%;
    display: flex; align-items: center; justify-content: center; color: #fff; font-weight: 800;
    background: linear-gradient(135deg, #1e88e5, #0d47a1); border: 3px solid #fff;
    box-shadow: 0 4px 12px rgba(0,0,0,.35);
}
@keyframes ringSpin  { to { transform: rotate(360deg); } }
@keyframes haloPulse { 0%,100% {transform: scale(.92); opacity:.6;} 50% {transform: scale(1.12); opacity:1;} }
@keyframes floaty    { 0%,100% {transform: translateY(0);} 50% {transform: translateY(-4px);} }

.dev-card { text-align: center; margin: 14px 0 20px 0; animation: devIn .8s .1s both; }
.dev-name {
    font-family: 'Poppins', sans-serif; font-weight: 800; font-size: 30px; margin-top: 22px;
    background: linear-gradient(90deg, #0b6e4f, #1e88e5, #8e24aa, #ef6c00, #0b6e4f);
    background-size: 250% auto; -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent; animation: nameShine 5s linear infinite;
    letter-spacing: .5px;
}
.dev-role { color: #5a6b5d; font-size: 14px; font-weight: 500; margin-top: 2px; }
.dev-badge {
    display: inline-block; margin-top: 10px; padding: 5px 16px; border-radius: 30px;
    font-size: 11.5px; font-weight: 700; letter-spacing: .6px; color: #7a4b00;
    background: linear-gradient(120deg, #fff3c4, #ffe082); border: 1px solid #ffd54f;
}
@keyframes nameShine { to { background-position: 250% center; } }
@keyframes devIn { from {opacity:0; transform: translateY(24px);} to {opacity:1; transform:none;} }
</style>
"""

# =========================
# LOGIN SYSTEM  (Bulb style)
# =========================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "bulb_on" not in st.session_state:
    st.session_state.bulb_on = False

if not st.session_state.logged_in:

    # ---------- Common styling ----------
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

        #MainMenu, header, footer {visibility: hidden;}
        html, body, [class*="css"] {font-family: 'Poppins', sans-serif !important;}
        .block-container {padding-top: 1.5rem !important; max-width: 560px;}
        </style>
        """,
        unsafe_allow_html=True
    )

    # =====================================================
    # STAGE 1 : DARK ROOM  +  GLOWING BULB BUTTON
    # =====================================================
    if not st.session_state.bulb_on:

        _nrsp_u, _sphf_u = _logo_uri(NRSP_LOGO), _logo_uri(SPHF_LOGO)
        _logo_imgs = "".join(
            f'<div class="land-logo"><img src="{u}"></div>' for u in (_nrsp_u, _sphf_u) if u
        )
        _flies = "".join(
            f'<i class="fly" style="left:{x}%;top:{y}%;animation-delay:{d}s;animation-duration:{t}s"></i>'
            for x, y, d, t in [(8,20,0,7),(18,70,1.2,9),(30,35,2.1,8),(44,82,.6,10),(58,18,3,7.5),
                               (70,60,1.7,9.5),(82,28,.9,8.5),(92,75,2.6,10),(14,48,3.4,8)]
        )

        st.markdown(
            """
            <style>
            .stApp {
                background:
                    radial-gradient(ellipse at 50% 18%, rgba(255,196,46,.10) 0%, transparent 45%),
                    radial-gradient(circle at 50% 0%, #1d2f44 0%, #0b121b 58%, #04070b 100%);
                overflow: hidden;
            }
            .block-container {max-width: 640px !important;}

            /* fireflies */
            .fly {
                position: fixed; width: 5px; height: 5px; border-radius: 50%;
                background: #ffe38a; box-shadow: 0 0 12px 4px rgba(255,215,90,.7);
                opacity: .0; pointer-events: none; z-index: 0;
                animation: flyAround 8s ease-in-out infinite;
            }
            @keyframes flyAround {
                0%   {opacity: 0; transform: translate(0,0) scale(.6);}
                25%  {opacity: .9;}
                50%  {opacity: .4; transform: translate(40px,-60px) scale(1.2);}
                75%  {opacity: .95;}
                100% {opacity: 0; transform: translate(-30px,-120px) scale(.6);}
            }

            /* top logos */
            .land-logos {display:flex; justify-content:center; gap:22px; margin: 4px 0 6px 0;
                         animation: dropIn .9s ease both;}
            .land-logo {
                background: rgba(255,255,255,.95); border-radius: 18px; padding: 10px 18px;
                box-shadow: 0 10px 30px rgba(0,0,0,.45), 0 0 0 1px rgba(255,255,255,.2);
                transition: .3s ease;
            }
            .land-logo:hover {transform: translateY(-4px) scale(1.05);
                              box-shadow: 0 16px 36px rgba(255,200,60,.35);}
            .land-logo img {height: 62px; display:block;}
            @keyframes dropIn {from {opacity:0; transform: translateY(-30px);} to {opacity:1; transform:none;}}

            /* wire + cap */
            .bulb-wire {
                width: 3px; height: 54px; margin: 0 auto;
                background: linear-gradient(#444, #aaa); border-radius: 2px;
                animation: swing 4s ease-in-out infinite; transform-origin: top center;
            }
            .bulb-cap {
                width: 50px; height: 28px; margin: 0 auto -8px auto;
                background: repeating-linear-gradient(0deg,#6b6b6b 0 4px,#b9b9b9 4px 8px);
                border-radius: 8px 8px 4px 4px; position: relative; z-index: 2;
                box-shadow: 0 4px 10px rgba(0,0,0,.5);
            }
            @keyframes swing {0%,100% {transform: rotate(-1.2deg);} 50% {transform: rotate(1.2deg);}}

            /* ---- THE BULB BUTTON ---- */
            div[data-testid="stButton"] {display: flex; justify-content: center; position: relative;}
            div[data-testid="stButton"]::before,
            div[data-testid="stButton"]::after {
                content: ""; position: absolute; top: 50%; left: 50%;
                width: 150px; height: 150px; margin: -75px 0 0 -75px; border-radius: 50%;
                border: 2px solid rgba(255,208,70,.55); pointer-events: none;
                animation: ripple 3s ease-out infinite;
            }
            div[data-testid="stButton"]::after {animation-delay: 1.5s;}
            @keyframes ripple {0% {transform: scale(.9); opacity:.9;} 100% {transform: scale(2.6); opacity:0;}}

            div[data-testid="stButton"] button {
                width: 150px !important; height: 150px !important;
                border-radius: 50% 50% 46% 46% / 58% 58% 42% 42% !important;
                background: radial-gradient(circle at 38% 30%, #fffbe0 0%, #ffe27a 35%, #ffb300 80%, #e69500 100%) !important;
                border: none !important; z-index: 3;
                animation: bulbPulse 2.4s ease-in-out infinite;
                transition: transform .25s ease;
            }
            div[data-testid="stButton"] button p {font-size: 72px !important; line-height:1 !important; margin: 0;}
            div[data-testid="stButton"] button:hover {transform: scale(1.12) rotate(-4deg);}
            div[data-testid="stButton"] button:active {transform: scale(.92);}
            @keyframes bulbPulse {
                0%,100% {box-shadow: 0 0 30px 8px rgba(255,200,40,.45), 0 0 90px 30px rgba(255,170,0,.20);}
                50%     {box-shadow: 0 0 55px 18px rgba(255,210,70,.75), 0 0 150px 60px rgba(255,170,0,.34);}
            }

            .land-text {text-align:center; margin-top: 46px; animation: dropIn 1s .3s both;}
            .land-hint {
                display:inline-block; color:#ffe9a8; font-size:18px; font-weight:600; letter-spacing:.6px;
                padding: 9px 26px; border-radius: 40px;
                background: rgba(255,233,168,.08); border: 1px solid rgba(255,233,168,.30);
                animation: hintFade 2.4s ease-in-out infinite;
            }
            @keyframes hintFade {0%,100% {opacity:.6;} 50% {opacity:1;}}
            .land-title {
                font-size: 34px; font-weight: 800; margin-top: 26px; letter-spacing: .5px;
                background: linear-gradient(90deg,#ffe082,#ffffff,#80deea,#ffe082);
                background-size: 250% auto; -webkit-background-clip: text; background-clip: text;
                -webkit-text-fill-color: transparent; animation: shine 6s linear infinite;
            }
            @keyframes shine {to {background-position: 250% center;}}
            .land-sub {color:#8fa1b6; font-size:14px; margin-top: 4px; letter-spacing:.4px;}

            .land-dev {display:flex; align-items:center; justify-content:center; gap:22px; margin-top: 46px;
                       animation: dropIn 1s .6s both;}
            .land-dev .dev-avatar {margin: 0;}
            .land-dev-txt {text-align:left; color:#8fa1b6; font-size:12px; line-height:1.5;}
            .land-dev-txt b {color:#ffe9a8; font-size:16px; font-family:'Poppins',sans-serif;}
            </style>
            """,
            unsafe_allow_html=True
        )

        st.markdown(DEV_CSS, unsafe_allow_html=True)
        st.markdown(_flies, unsafe_allow_html=True)
        st.markdown(f'<div class="land-logos">{_logo_imgs}</div>', unsafe_allow_html=True)
        st.markdown('<div class="bulb-wire"></div><div class="bulb-cap"></div>', unsafe_allow_html=True)

        if st.button("💡", key="bulb_btn"):
            st.session_state.bulb_on = True
            st.rerun()

        st.markdown(
            f"""
            <div class="land-text">
                <span class="land-hint">✨ Tap the bulb to light up ✨</span>
                <div class="land-title">NRSP — SPHF MIS</div>
                <div class="land-sub">Flood Reconstruction Monitoring &amp; Information System</div>
            </div>
            <div class="land-dev">
                {profile_avatar_html(96)}
                <div class="land-dev-txt">Designed &amp; Developed by<br><b>{DEV_NAME}</b><br>MIS – M&amp;E Officer</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.stop()

    # =====================================================
    # STAGE 2 : LIGHTS ON  +  ANIMATED LOGIN CARD
    # =====================================================
    st.markdown(
        """
        <style>
        /* room lights up */
        .stApp {
            background: radial-gradient(circle at 50% -10%, #fff6cf 0%, #eafaf1 38%, #e3f2e8 70%, #d6ebde 100%);
        }

        /* soft light cone from top */
        .stApp::before {
            content: "";
            position: fixed; top: 0; left: 50%;
            width: 900px; height: 520px;
            transform: translateX(-50%);
            background: radial-gradient(ellipse at top, rgba(255,226,122,.55) 0%, rgba(255,226,122,0) 70%);
            pointer-events: none;
            animation: coneIn 1.4s ease-out;
        }
        @keyframes coneIn {from {opacity: 0;} to {opacity: 1;}}

        .lit-bulb {
            text-align: center;
            font-size: 54px;
            line-height: 1;
            margin-bottom: 4px;
            filter: drop-shadow(0 0 18px rgba(255,190,0,.9));
            }
        @keyframes bulbGlow {
            0%,100% {filter: drop-shadow(0 0 12px rgba(255,190,0,.7));}
            50%     {filter: drop-shadow(0 0 28px rgba(255,200,40,1));}
        }

        /* ---- Login card ---- */
        div[data-testid="stForm"] {
            background: rgba(255,255,255,.92);
            padding: 38px 42px 28px 42px;
            border-radius: 26px;
            border: 1px solid #e3ede4;
            box-shadow: 0 25px 60px rgba(0,80,0,.16), 0 0 0 6px rgba(255,226,122,.18);
            animation: cardIn .9s cubic-bezier(.2,.9,.3,1.2) both;
            position: relative;
        }
        div[data-testid="stForm"]::before {
            content: "";
            position: absolute; top: 0; left: 0; right: 0; height: 6px;
            border-radius: 26px 26px 0 0;
            background: linear-gradient(90deg, #0b6e4f, #1e88e5, #8e24aa, #ef6c00);
        }
        @keyframes cardIn {
            from {opacity: 0; transform: translateY(40px) scale(.92);}
            to   {opacity: 1; transform: translateY(0) scale(1);}
        }

        div[data-testid="stForm"] input {
            border-radius: 12px !important;
            border: 1.5px solid #d7e5da !important;
            padding: 11px 14px !important;
            font-size: 15px !important;
            background-color: #f9fbfa !important;
            transition: .2s ease;
        }
        div[data-testid="stForm"] input:focus {
            border: 1.5px solid #0b8a5f !important;
            box-shadow: 0 0 0 4px rgba(11,138,95,.14) !important;
        }
        div[data-testid="stForm"] label p {
            font-weight: 600 !important; color: #2f4a37 !important;
        }

        div[data-testid="stFormSubmitButton"] button {
            background: linear-gradient(135deg, #0e9a6a, #004d00);
            color: #fff !important;
            font-weight: 700;
            font-size: 16px;
            border-radius: 12px;
            height: 48px;
            width: 100%;
            border: none;
            margin-top: 8px;
            letter-spacing: .4px;
            transition: .25s ease;
        }
        div[data-testid="stFormSubmitButton"] button:hover {
            background: linear-gradient(135deg, #0b7f56, #003300);
            transform: translateY(-2px);
            box-shadow: 0 10px 24px rgba(0,80,0,.30);
        }

        .login-title {
            text-align:center; color:#004d00; font-weight:800;
            font-size:30px; margin: 6px 0 2px 0; letter-spacing:.5px;
            animation: cardIn .8s .15s both;
        }
        .login-subtitle {
            text-align:center; color:#5a6b5d; font-size:14.5px; margin-bottom:22px;
            animation: cardIn .8s .25s both;
        }
        .login-footer {
            text-align:center; color:#7d8e80; font-size:12.5px;
            margin-top:20px; line-height:1.6;
            animation: cardIn .8s .5s both;
        }
        .login-footer b {color:#3f5443;}

        /* small "switch off" button under the card */
        div[data-testid="stButton"] button {
            background: transparent !important;
            color: #5a6b5d !important;
            border: 1px dashed #b5c9ba !important;
            border-radius: 10px !important;
            font-size: 13px !important;
            box-shadow: none !important;
        }
        div[data-testid="stButton"] button:hover {
            color: #004d00 !important; border-color: #0b8a5f !important;
        }
        div[data-testid="stButton"] {display:flex; justify-content:center;}
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(DEV_CSS, unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="dev-card">
            {profile_avatar_html(200)}
            <div class="dev-name">{DEV_NAME}</div>
            <div class="dev-role">{DEV_TITLE}</div>
            <span class="dev-badge">✨ SYSTEM DEVELOPER</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    lc1, lc2, lc3 = st.columns([2, 1, 2])
    with lc2:
        try:
            st.image(NRSP_LOGO, width=70)
        except Exception:
            pass

    st.markdown('<div class="login-title">NRSP — SPHF MIS</div>', unsafe_allow_html=True)
    st.markdown('<div class="login-subtitle">Flood Reconstruction Monitoring &amp; Information System</div>', unsafe_allow_html=True)

    with st.form("login_form"):

        username = st.text_input("👤 Username", placeholder="Enter your username")
        password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")

        st.write("")

        submitted = st.form_submit_button("🔓  Login to Dashboard")

        if submitted:

            if username == "Waseem_baloch" and password == "Waseem.b#":
                st.session_state.logged_in = True
                st.rerun()

            else:
                st.error("❌ Invalid Username or Password")

    if st.button("🌙 Switch off the light", key="bulb_off"):
        st.session_state.bulb_on = False
        st.rerun()

    st.markdown(
        """
        <div class="login-footer">
            Designed &amp; Developed by <b>Waseem Baloch</b><br>
            MIS – M&amp;E Officer, NRSP SPHF Project
        </div>
        """,
        unsafe_allow_html=True
    )

    st.stop()


# =========================
# GLOBAL DASHBOARD STYLING
# =========================

import html as _html_lib

st.markdown(
    """<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

    #MainMenu, footer {visibility: hidden;}

    html, body, [class*="css"], .stMarkdown, .stText, p, span, div, li {
        font-family: 'Inter', 'Segoe UI', sans-serif !important;
    }

    h1, h2, h3, h4, h5, .nrsp-section, .nrsp-title, .kpi-value {
        font-family: 'Poppins', 'Segoe UI', sans-serif !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 8% 0%, #eafaf1 0%, transparent 45%),
            radial-gradient(circle at 95% 12%, #eaf3fb 0%, transparent 40%),
            linear-gradient(180deg, #f6faf8 0%, #eef3f0 100%);
    }

    /* ============ SIDEBAR ============ */
    section[data-testid="stSidebar"] {
        background: linear-gradient(200deg, #063d1e 0%, #0b6e4f 60%, #0e8a63 100%);
        border-right: none;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p {
        color: #eafaf1 !important;
        font-weight: 600 !important;
    }
    /* Force the select control itself to always have a light, readable surface
       (fixes previously invisible white-on-white text in the sidebar) */
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        border-radius: 10px !important;
        border: none !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="select"] * {
        color: #0b3d21 !important;
        font-weight: 600 !important;
    }
    .sidebar-brand {
        text-align: center;
        padding: 6px 0 18px 0;
        border-bottom: 1px solid rgba(255,255,255,0.18);
        margin-bottom: 18px;
    }
    .sidebar-brand h3 {
        color: #ffffff !important;
        font-weight: 800 !important;
        margin: 8px 0 0 0;
        letter-spacing: 0.5px;
    }
    .sidebar-brand p {
        color: #bfe8d3 !important;
        font-size: 12.5px !important;
        margin: 2px 0 0 0 !important;
    }

    /* ============ TOP BANNER ============ */
    .nrsp-banner {
        background: linear-gradient(120deg, #ffffff 0%, #eafaf4 100%);
        border-radius: 22px;
        padding: 24px 30px;
        box-shadow: 0px 12px 34px rgba(0,80,40,0.10);
        border: 1px solid #e2efe6;
        margin-bottom: 22px;
        position: relative;
        overflow: hidden;
    }
    .nrsp-banner::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 6px;
        background: linear-gradient(90deg, #0b6e4f, #1e88e5, #8e24aa, #ef6c00);
    }
    .nrsp-title {
        text-align: center;
        color: #08341e;
        font-weight: 800;
        font-size: 32px;
        margin-bottom: 4px;
        letter-spacing: 0.3px;
        line-height: 1.3;
    }
    .nrsp-subtitle {
        text-align: center;
        font-size: 15.5px;
        color: #5c6f61;
        font-weight: 500;
        letter-spacing: 0.3px;
    }

    /* ============ HERO KPI CARDS ============ */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 18px;
        margin-bottom: 8px;
    }
    .kpi-card {
        border-radius: 18px;
        padding: 22px 20px;
        color: #ffffff;
        box-shadow: 0px 12px 30px rgba(0,0,0,0.12);
        position: relative;
        overflow: hidden;
        transition: 0.25s ease;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        box-shadow: 0px 18px 38px rgba(0,0,0,0.18);
    }
    .kpi-card::after {
        content: "";
        position: absolute;
        right: -20px;
        bottom: -20px;
        width: 90px;
        height: 90px;
        border-radius: 50%;
        background: rgba(255,255,255,0.12);
    }
    .kpi-icon { font-size: 26px; margin-bottom: 6px; }
    .kpi-value {
        font-size: 32px;
        font-weight: 800;
        line-height: 1.1;
        margin-bottom: 2px;
    }
    .kpi-label {
        font-size: 13.5px;
        font-weight: 600;
        opacity: 0.92;
        letter-spacing: 0.3px;
    }

    /* ============ SECTION HEADERS ============ */
    .nrsp-section-wrap {
        margin: 30px 0 16px 0;
    }
    .nrsp-section {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 13px 22px;
        border-radius: 14px;
        font-size: 20px;
        font-weight: 700;
        color: #ffffff;
        box-shadow: 0px 8px 20px rgba(0,0,0,0.12);
        letter-spacing: 0.2px;
    }
    .nrsp-section .badge-dot {
        width: 10px; height: 10px;
        border-radius: 50%;
        background: rgba(255,255,255,0.85);
        box-shadow: 0 0 0 4px rgba(255,255,255,0.25);
    }

    /* ============ METRIC CARDS ============ */
    div[data-testid="stMetric"] {
        background: #ffffff;
        border-radius: 16px;
        padding: 16px 14px 14px 14px;
        border: 1px solid #e6efe9;
        border-top: 5px solid #0b6e4f;
        box-shadow: 0px 8px 22px rgba(0,60,30,0.08);
        transition: 0.2s ease;
        text-align: center;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        box-shadow: 0px 14px 30px rgba(0,60,30,0.16);
    }
    div[data-testid="stMetricLabel"] {
        color: #55665a !important;
        font-weight: 600 !important;
        justify-content: center !important;
        font-size: 13.5px !important;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    div[data-testid="stMetricValue"] {
        color: #08341e !important;
        font-weight: 800 !important;
        font-size: 30px !important;
        justify-content: center !important;
    }

    /* ============ BUTTONS ============ */
    .stButton>button {
        background: linear-gradient(135deg, #0e8a63, #063d1e);
        color: white;
        border-radius: 10px;
        border: none;
        font-weight: 600;
        padding: 9px 20px;
        letter-spacing: 0.3px;
        transition: 0.2s ease;
    }
    .stButton>button:hover {
        transform: translateY(-1px);
        box-shadow: 0px 8px 20px rgba(0,60,30,0.28);
    }

    .stDownloadButton>button {
        background: linear-gradient(135deg, #2196f3, #0d47a1);
        color: white;
        border-radius: 10px;
        border: none;
        font-weight: 600;
        padding: 9px 20px;
        letter-spacing: 0.3px;
        transition: 0.2s ease;
    }
    .stDownloadButton>button:hover {
        transform: translateY(-1px);
        box-shadow: 0px 8px 20px rgba(13,71,161,0.30);
    }

    /* ============ DATAFRAMES (raw / large tables) ============ */
    div[data-testid="stDataFrame"] {
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid #e2efe6;
        box-shadow: 0px 8px 22px rgba(0,0,0,0.06);
    }

    /* ============ CUSTOM STYLED TABLES ============ */
    .nrsp-table-wrap {
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0px 10px 26px rgba(0,40,20,0.10);
        border: 1px solid #e2efe6;
        margin-bottom: 6px;
    }
    table.nrsp-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 14px;
    }
    table.nrsp-table thead tr {
        background: linear-gradient(120deg, #0b6e4f, #0e8a63 55%, #1565c0);
    }
    table.nrsp-table thead th {
        color: #ffffff !important;
        font-weight: 700;
        padding: 13px 12px;
        text-align: center;
        white-space: nowrap;
        letter-spacing: 0.2px;
    }
    table.nrsp-table tbody td {
        padding: 11px 12px;
        text-align: center;
        color: #2b3a30;
        border-bottom: 1px solid #eef3ef;
    }
    table.nrsp-table tbody tr:nth-child(even) {
        background-color: #f6faf7;
    }
    table.nrsp-table tbody tr:hover {
        background-color: #eaf6ef;
        transition: 0.15s ease;
    }
    table.nrsp-table td.cell-pending {
        color: #c62828;
        font-weight: 700;
    }
    table.nrsp-table td.cell-done {
        color: #0b6e4f;
        font-weight: 700;
    }

    /* ============ INPUTS / SELECTBOXES (main area) ============ */
    .stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
        border-radius: 10px !important;
    }
    .stTextInput input:focus {
        border-color: #0b6e4f !important;
        box-shadow: 0 0 0 3px rgba(11,110,79,0.15) !important;
    }

    /* ============ ALERT BOXES ============ */
    div[data-testid="stAlert"] {
        border-radius: 12px;
        font-weight: 500;
    }

    hr {
        border: none;
        border-top: 2px solid #d9ece1;
        margin: 28px 0;
    }

    /* Plotly chart container */
    div[data-testid="stPlotlyChart"] {
        background: #ffffff;
        border-radius: 16px;
        padding: 10px;
        box-shadow: 0px 8px 22px rgba(0,0,0,0.06);
        border: 1px solid #e2efe6;
    }

    /* ============ SEARCH FORM CARD ============ */
    div[data-testid="stForm"] {
        background: #ffffff;
        border-radius: 18px;
        padding: 22px 26px;
        box-shadow: 0px 10px 26px rgba(0,60,30,0.08);
        border: 1px solid #e2efe6;
    }

    /* ============ BENEFICIARY PROFILE CARD ============ */
    .nrsp-profile-card {
        background: linear-gradient(160deg, #ffffff, #f4faf7);
        border-radius: 18px;
        padding: 0 0 18px 0;
        margin-bottom: 22px;
        box-shadow: 0px 12px 32px rgba(0,60,30,0.12);
        border: 1px solid #e2efe6;
        overflow: hidden;
    }
    .nrsp-profile-header {
        background: linear-gradient(120deg, #0b6e4f, #0e8a63 55%, #1565c0);
        padding: 18px 26px;
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .nrsp-profile-avatar {
        width: 46px; height: 46px;
        border-radius: 50%;
        background: rgba(255,255,255,0.22);
        display: flex; align-items: center; justify-content: center;
        font-size: 22px;
        flex-shrink: 0;
    }
    .nrsp-profile-name {
        color: #ffffff;
        font-weight: 700;
        font-size: 20px;
        line-height: 1.3;
    }
    .nrsp-profile-tag {
        color: #dffcec;
        font-size: 12.5px;
        font-weight: 500;
        opacity: 0.9;
    }
    .nrsp-field-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 14px;
        padding: 22px 26px 6px 26px;
    }
    .nrsp-field {
        background: #ffffff;
        border: 1px solid #e9f2ec;
        border-radius: 12px;
        padding: 11px 15px;
        box-shadow: 0px 3px 10px rgba(0,0,0,0.04);
    }
    .nrsp-field-label {
        font-size: 11.5px;
        color: #6d7d70;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.4px;
        margin-bottom: 3px;
    }
    .nrsp-field-value {
        font-size: 15px;
        color: #16281d;
        font-weight: 600;
        word-break: break-word;
    }


    /* ============ PROFILE IN SIDEBAR ============ */
    .side-dev { text-align:center; margin: 6px 0 26px 0; }
    .side-dev .dev-avatar { box-shadow: 0 6px 20px rgba(0,0,0,.35), 0 0 20px rgba(255,213,79,.5); }
    .side-dev-name { color:#fff; font-weight:800; font-size:17px; margin-top:10px; font-family:'Poppins',sans-serif; }
    .side-dev-role { color:#bfe8d3; font-size:12px; font-weight:500; }

    /* ============ CLICKABLE THINGS: STYLISH EVERYWHERE ============ */
    .stButton>button, .stDownloadButton>button, div[data-testid="stFormSubmitButton"] button {
        position: relative; overflow: hidden; border-radius: 12px !important;
        transition: transform .2s ease, box-shadow .25s ease, filter .2s ease !important;
    }
    .stButton>button::before, .stDownloadButton>button::before {
        content:""; position:absolute; top:0; left:-120%; width:60%; height:100%;
        background: linear-gradient(120deg, transparent, rgba(255,255,255,.45), transparent);
        transform: skewX(-20deg); transition: left .6s ease;
    }
    .stButton>button:hover::before, .stDownloadButton>button:hover::before { left: 140%; }
    .stButton>button:hover, .stDownloadButton>button:hover {
        transform: translateY(-3px) scale(1.02) !important; filter: brightness(1.08);
    }
    .stButton>button:active, .stDownloadButton>button:active { transform: scale(.96) !important; }

    /* Selectboxes / multiselect */
    div[data-baseweb="select"] > div {
        border-radius: 12px !important; border: 1.5px solid #cfe3d6 !important;
        background: #ffffff !important; transition: .2s ease;
    }
    div[data-baseweb="select"] > div:hover {
        border-color: #0b6e4f !important; box-shadow: 0 6px 18px rgba(11,110,79,.15);
        transform: translateY(-1px);
    }
    div[data-baseweb="select"] > div:focus-within {
        border-color: #0b6e4f !important; box-shadow: 0 0 0 4px rgba(11,110,79,.15) !important;
    }
    ul[role="listbox"] li { transition: .15s ease; }
    ul[role="listbox"] li:hover { background: #e6f5ec !important; padding-left: 20px; }
    span[data-baseweb="tag"] {
        background: linear-gradient(120deg, #0b6e4f, #1565c0) !important; color:#fff !important;
        border-radius: 8px !important;
    }

    /* Checkbox / radio */
    label[data-baseweb="checkbox"] { padding: 6px 12px; border-radius: 10px; transition: .2s ease; }
    label[data-baseweb="checkbox"]:hover { background: #e6f5ec; transform: translateX(3px); }
    label[data-baseweb="checkbox"] span[role="checkbox"],
    label[data-baseweb="radio"] > div:first-child { transition: .2s ease; }

    /* Expanders & tabs */
    div[data-testid="stExpander"] {
        border-radius: 14px; border: 1px solid #dcebe1; overflow: hidden;
        box-shadow: 0 6px 18px rgba(0,60,30,.06); transition: .2s ease;
    }
    div[data-testid="stExpander"]:hover { box-shadow: 0 10px 26px rgba(0,60,30,.14); }
    button[data-baseweb="tab"] { border-radius: 10px 10px 0 0; transition: .2s ease; font-weight:600; }
    button[data-baseweb="tab"]:hover { background: #e6f5ec; }

    /* Sidebar controls glow */
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div:hover {
        box-shadow: 0 0 0 3px rgba(255,255,255,.35), 0 8px 20px rgba(0,0,0,.25);
    }

    /* Cards fade in */
    .kpi-card, div[data-testid="stMetric"], .nrsp-table-wrap, .nrsp-section, .nrsp-profile-card {
        animation: fadeUp .7s ease both;
    }
    @keyframes fadeUp { from {opacity:0; transform: translateY(18px);} to {opacity:1; transform:none;} }

    /* Logos: lift & glow on hover */
    div[data-testid="stImage"] img { transition: transform .3s ease, filter .3s ease; border-radius: 10px; }
    div[data-testid="stImage"] img:hover { transform: scale(1.07); filter: drop-shadow(0 8px 16px rgba(0,80,40,.35)); }

    /* Nicer scrollbar */
    ::-webkit-scrollbar { width: 10px; height: 10px; }
    ::-webkit-scrollbar-thumb { background: linear-gradient(#0b6e4f, #1565c0); border-radius: 10px; }
    ::-webkit-scrollbar-track { background: #e8f1ec; }

    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(DEV_CSS, unsafe_allow_html=True)

st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <h3>NRSP · SPHF MIS</h3>
        <p>Flood Reconstruction Monitoring</p>
    </div>
    <div class="side-dev">
        """ + profile_avatar_html(120) + """
        <div class="side-dev-name">""" + DEV_NAME + """</div>
        <div class="side-dev-role">MIS – M&amp;E Officer</div>
    </div>
    """,
    unsafe_allow_html=True
)

_SECTION_PALETTE = [
    "#0b6e4f", "#1565c0", "#8e24aa", "#ef6c00",
    "#00897b", "#c62828", "#2c3e50", "#6a1b9a",
    "#00695c", "#ad1457", "#37474f", "#4527a0"
]
_section_state = {"i": 0}


def section_header(title):
    """Render a colorful, professional section header (replaces st.subheader)."""
    color = _SECTION_PALETTE[_section_state["i"] % len(_SECTION_PALETTE)]
    _section_state["i"] += 1
    st.markdown(
        f"""
        <div class="nrsp-section-wrap">
            <div class="nrsp-section" style="background: linear-gradient(120deg, {color}, {color}cc);">
                <span class="badge-dot"></span>{title}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_table(df):
    """Render a compact summary DataFrame as a polished, presentation-quality HTML table."""

    if df is None or df.empty:
        st.info("No data available.")
        return

    headers = df.columns.tolist()

    rows_html = ""
    for _, row in df.iterrows():
        cells_html = ""
        for h in headers:
            val = row[h]
            col_lower = str(h).lower()
            cell_class = ""

            if isinstance(val, (int, float)) and not isinstance(val, bool):
                if "pending" in col_lower and float(val) > 0:
                    cell_class = "cell-pending"
                elif ("done" in col_lower or "verified" in col_lower or "disbursed" in col_lower) and float(val) > 0:
                    cell_class = "cell-done"
                display_val = f"{val:,.0f}" if float(val) == int(val) else f"{val:,.2f}"
            else:
                display_val = _html_lib.escape(str(val)) if pd.notna(val) else ""

            cells_html += f'<td class="{cell_class}">{display_val}</td>'

        rows_html += f"<tr>{cells_html}</tr>"

    header_html = "".join(f"<th>{_html_lib.escape(str(h))}</th>" for h in headers)

    table_html = f"""
    <div class="nrsp-table-wrap">
        <table class="nrsp-table">
            <thead><tr>{header_html}</tr></thead>
            <tbody>{rows_html}</tbody>
        </table>
    </div>
    """

    st.markdown(table_html, unsafe_allow_html=True)


def render_beneficiary_card(row, columns):
    """Render a single beneficiary record as a polished profile/ID card.
    Works with ANY set of columns — it does not assume a fixed schema."""

    name_col = next(
        (c for c in columns if "name" in c.lower() and "father" not in c.lower() and "husband" not in c.lower()),
        None
    )
    header_name = str(row[name_col]).strip() if name_col and pd.notna(row[name_col]) else "Beneficiary Record"

    id_col = next((c for c in columns if "uuid" in c.lower()), None)
    tag_text = f"UUID: {row[id_col]}" if id_col and pd.notna(row[id_col]) else ""

    fields_html = ""
    for c in columns:
        val = row[c]
        display_val = _html_lib.escape(str(val).strip()) if pd.notna(val) and str(val).strip() != "" else "—"
        fields_html += f"""
        <div class="nrsp-field">
            <div class="nrsp-field-label">{_html_lib.escape(str(c))}</div>
            <div class="nrsp-field-value">{display_val}</div>
        </div>
        """

    st.markdown(
        f"""
        <div class="nrsp-profile-card">
            <div class="nrsp-profile-header">
                <div class="nrsp-profile-avatar">👤</div>
                <div>
                    <div class="nrsp-profile-name">{_html_lib.escape(header_name)}</div>
                    <div class="nrsp-profile-tag">{_html_lib.escape(tag_text)}</div>
                </div>
            </div>
            <div class="nrsp-field-grid">
                {fields_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =========================
# LOAD DATA
# =========================

@st.cache_data(ttl=60)
def load_data():

    SHEET_ID = "1DefXTvqGRyq8lW7fF9Ud7ePhmi9W_Le-gYeRcImG26c"
    GID = "2141693356"

    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID}"

    try:
        # Keep as text so leading zeros (0300..., account no.) are not lost
        df = pd.read_csv(
            url,
            dtype={"Mobile Number": str, "CNIC No.": str, "Account No.": str}
        )
        df.columns = df.columns.str.strip()

        # ------------------------------------------------------------
        # Withdrawal Date / Verification columns are mapped by their
        # POSITION in the sheet (Excel letter), so header text or
        # duplicate headers can never break the dashboard.
        #   1st : Q  = 1st Withdrawal date , R  = Plinth Verify
        #   2nd : V  = 2nd Withdrawal Date , W  = Lintel Verify
        #   3rd : AA = 3rd Withdrawal Date , AB = Roof Verify
        #   4th : AF = 4th Withdrawal Date , AG = Completion
        # ------------------------------------------------------------
        def _col_idx(letters):
            n = 0
            for ch in letters.upper():
                n = n * 26 + (ord(ch) - 64)
            return n - 1

        POSITION_MAP = {
            "Q":  "1st Withdrawal date",
            "R":  "Plinth Verify Yes/No",
            "V":  "2nd Withdrawal Date",
            "W":  "Lintel Verify Yes/No",
            "AA": "3rd Withdrawal Date",
            "AB": "Roof Verify Yes/No",
            "AF": "4th Withdrawal Date",
            "AG": "Completion Yes/No",
        }

        cols = df.columns.tolist()
        targets = set(POSITION_MAP.values())
        positions = {_col_idx(k): v for k, v in POSITION_MAP.items()}

        if max(positions) >= len(cols):
            st.error(
                "❌ Expected columns (up to AG) were not found in the Google Sheet. "
                "Please check the sheet structure."
            )
            st.stop()

        # Purane / duplicate columns jinke naam target names se match karte hain
        # (lekin naye positions par nahi hain) unhe hata do.
        drop_idx = [
            i for i, c in enumerate(cols)
            if (c in targets or any(c == t + f".{n}" for t in targets for n in range(1, 4)))
            and i not in positions
        ]
        for i, name in positions.items():
            cols[i] = name
        df.columns = cols
        if drop_idx:
            df = df.iloc[:, [i for i in range(len(cols)) if i not in drop_idx]]

        return df

    except Exception as e:
        st.error(f"Google Sheet Load Error: {e}")
        st.stop()

STAFF_GID = "224345141"

@st.cache_data(ttl=60)
def load_staff():

    SHEET_ID = "1DefXTvqGRyq8lW7fF9Ud7ePhmi9W_Le-gYeRcImG26c"

    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={STAFF_GID}"

    try:
        df = pd.read_csv(url)
        df.columns = df.columns.str.strip()
        return df

    except Exception as e:
        st.error(f"Staff Sheet Load Error: {e}")
        return pd.DataFrame()

def create_pending_pdf(df_report, bank, installment):
    """Create an A4 landscape PDF with wrapped cells and a table fitted to page width."""
    from reportlab.platypus import LongTable
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.units import mm

    buffer = BytesIO()
    page_size = landscape(A4)
    left_margin = right_margin = 8 * mm
    top_margin = bottom_margin = 12 * mm
    doc = SimpleDocTemplate(
        buffer,
        pagesize=page_size,
        leftMargin=left_margin,
        rightMargin=right_margin,
        topMargin=top_margin,
        bottomMargin=bottom_margin,
        title=f"{installment} - {bank} Pending Withdrawal Report",
    )

    styles = getSampleStyleSheet()
    elements = []

    # Logos (retain the existing branding)
    try:
        logo1 = Image(NRSP_LOGO, width=75, height=34)
        logo2 = Image(SPHF_LOGO, width=75, height=34)
        logo_table = Table([[logo1, "", logo2]], colWidths=[90, 600, 90])
        logo_table.setStyle(TableStyle([
            ("ALIGN", (0, 0), (0, 0), "LEFT"),
            ("ALIGN", (2, 0), (2, 0), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        elements.extend([logo_table, Spacer(1, 7)])
    except Exception:
        pass

    title_style = ParagraphStyle(
        "PendingReportTitle", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=13, leading=15, alignment=TA_CENTER, spaceAfter=4,
    )
    meta_style = ParagraphStyle(
        "PendingReportMeta", parent=styles["Normal"], fontName="Helvetica",
        fontSize=8, leading=10, alignment=TA_CENTER,
    )
    elements.append(Paragraph("NRSP - SPHF Monitoring Report", title_style))
    elements.append(Paragraph(
        f"Report: {_html_lib.escape(str(installment))} &nbsp;&nbsp; | &nbsp;&nbsp; "
        f"Bank: {_html_lib.escape(str(bank))} &nbsp;&nbsp; | &nbsp;&nbsp; "
        f"Total Beneficiaries: {len(df_report)}", meta_style
    ))
    elements.append(Spacer(1, 8))

    available_columns = df_report.columns.tolist()
    usable_width = page_size[0] - left_margin - right_margin

    # Relative widths keep the table inside A4 landscape regardless of column count.
    width_weights = {
        "S. No.": 0.45, "UUID": 0.85, "Beneficiary Name": 1.35,
        "Father/Husband Name": 1.45, "Mobile Number": 1.0, "Gender": 0.55,
        "CNIC No.": 1.15, "District": 0.9, "Tehsil": 0.85, "UC": 0.7,
        "Village": 1.35, "Account No.": 1.35, "Bank": 1.15,
        "Remarks": 1.2,
    }
    weights = [width_weights.get(str(c), 1.0) for c in available_columns]
    total_weight = sum(weights) or 1
    col_widths = [usable_width * w / total_weight for w in weights]

    # Reduce font a little for wide reports; Paragraph handles line wrapping in every cell.
    ncols = max(1, len(available_columns))
    body_font = 6.5 if ncols <= 10 else (5.8 if ncols <= 14 else 5.2)
    header_font = min(7, body_font + 0.3)
    cell_style = ParagraphStyle(
        "PDFCell", parent=styles["Normal"], fontName="Helvetica",
        fontSize=body_font, leading=body_font + 1.2, alignment=TA_CENTER,
        wordWrap="CJK", splitLongWords=1, spaceAfter=0, spaceBefore=0,
    )
    header_style = ParagraphStyle(
        "PDFHeader", parent=cell_style, fontName="Helvetica-Bold",
        fontSize=header_font, leading=header_font + 1.2,
    )

    table_data = [[Paragraph(_html_lib.escape(str(c)), header_style) for c in available_columns]]
    for values in df_report.fillna("").astype(str).itertuples(index=False, name=None):
        row_cells = []
        for value in values:
            safe_value = _html_lib.escape(str(value)).replace("\n", "<br/>")
            row_cells.append(Paragraph(safe_value if safe_value else " ", cell_style))
        table_data.append(row_cells)

    table = LongTable(
        table_data, colWidths=col_widths, repeatRows=1,
        hAlign="LEFT", splitByRow=1, repeatCols=0,
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9D9D9")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.black),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.black),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 8))
    footer_style = ParagraphStyle(
        "PDFFooter", parent=styles["Normal"], fontSize=7, leading=9,
        alignment=TA_CENTER,
    )
    elements.append(Paragraph(
        'Designed &amp; Developed by <b>Waseem Baloch</b>', footer_style
    ))

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf

from reportlab.pdfbase import pdfmetrics
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase.ttfonts import TTFont
import datetime

try:
    pdfmetrics.registerFont(TTFont("Calibri", "calibri.ttf"))
    FONT = "Calibri"
except:
    FONT = "Helvetica"


def create_completion_certificate_pdf(beneficiary):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=portrait(A4),
        leftMargin=25,
        rightMargin=25,
        topMargin=20,
        bottomMargin=20
    )

    styles = getSampleStyleSheet()

    title_style = styles["Title"]
    title_style.fontName = FONT
    title_style.alignment = TA_CENTER
    title_style.fontSize = 24
    title_style.leading = 30

    normal = styles["Normal"]
    normal.fontName = FONT
    normal.fontSize = 10
    normal.leading = 24

    elements = []

    # ==========================
    # LOGOS
    # ==========================

    try:

        govt = Image(
            GOVT_LOGO,
            width=65,
            height=60
        )

    except:
        govt = ""

    try:

        sphf = Image(
            SPHF_LOGO,
            width=70,
            height=60
        )

    except:
        sphf = ""

    try:

        nrsp = Image(
            NRSP_LOGO,
            width=80,
            height=45
        )

    except:
        nrsp = ""

    logo_table = Table(
        [[govt, sphf, nrsp]],
        colWidths=[170,170,170]
    )

    logo_table.setStyle(
        TableStyle([
            ("ALIGN",(0,0),(0,0),"LEFT"),
            ("ALIGN",(1,0),(1,0),"CENTER"),
            ("ALIGN",(2,0),(2,0),"RIGHT"),
            ("VALIGN",(0,0),(-1,-1),"MIDDLE")
        ])
    )

    elements.append(logo_table)
    elements.append(Spacer(1,20))

    # ==========================
    # TITLE
    # ==========================

    elements.append(
        Paragraph(
            "HOUSE COMPLETION CERTIFICATE",
            title_style
        )
    )

    elements.append(
        Paragraph(
            "Sindh People's Housing for Flood Affectees (SPHF)",
            styles["Heading2"]
        )
    )

    elements.append(Spacer(1,15))

    # ==========================
    # CERTIFICATE TEXT
    # ==========================

    certificate_text = f"""
    This is to certify that <b>{beneficiary['Beneficiary Name']}</b>,
    Son / Daughter / Wife of
    <b>{beneficiary['Father/Husband Name']}</b>,
    bearing CNIC No.
    <b>{beneficiary['CNIC No.']}</b>,
    resident of
    <b>{beneficiary['Village']}</b>,
    Union Council
    <b>{beneficiary['UC']}</b>,
    Tehsil
    <b>{beneficiary['Tehsil']}</b>,
    District
    <b>{beneficiary['District']}</b>,
    has successfully completed the reconstruction of a flood resilient
    house under the Sindh People's Housing for Flood Affectees (SPHF)
    Project implemented by NRSP in collaboration with the Government
    of Balochistan.

    The construction has been completed in accordance with the approved
    technical standards and project guidelines.
    """

    elements.append(
        Paragraph(
            certificate_text,
            normal
        )
    )

    elements.append(Spacer(1,15))

    # ==========================
    # BENEFICIARY INFORMATION
    # ==========================

    info_data = [

        ["UUID", beneficiary["UUID"]],

        ["Beneficiary Name",
         beneficiary["Beneficiary Name"]],

        ["Father / Husband",
         beneficiary["Father/Husband Name"]],

        ["CNIC",
         beneficiary["CNIC No."]],

        ["Village",
         beneficiary["Village"]],

        ["UC",
         beneficiary["UC"]],

        ["Tehsil",
         beneficiary["Tehsil"]],

        ["District",
         beneficiary["District"]]

    ]

    info_table = Table(
        info_data,
        colWidths=[150,330]
    )

    info_table.setStyle(

        TableStyle([

            ("GRID",(0,0),(-1,-1),0.5,colors.black),

            ("BACKGROUND",(0,0),(0,-1),
             colors.HexColor("#EAF4EA")),

            ("FONTNAME",(0,0),(-1,-1),FONT),

            ("FONTSIZE",(0,0),(-1,-1),12),

            ("BOTTOMPADDING",(0,0),(-1,-1),8),

            ("TOPPADDING",(0,0),(-1,-1),8),

            ("VALIGN",(0,0),(-1,-1),"MIDDLE")

        ])

    )

    elements.append(info_table)

    elements.append(Spacer(1,15))

    # ==========================
    # SIGNATURES
    # ==========================

    sign_table = Table(
        [[
            "____________________\nBeneficiary",

            "____________________\nEngineer",

            "____________________\nMIS-M&E Officer",

            "____________________\nDistrict Manager"
        ]],
        colWidths=[120,120,120,120]
    )

    sign_table.setStyle(
        TableStyle([

            ("ALIGN",(0,0),(-1,-1),"CENTER"),
            ("VALIGN",(0,0),(-1,-1),"BOTTOM"),
            ("TOPPADDING",(0,0),(-1,-1),12),
            ("BOTTOMPADDING",(0,0),(-1,-1),10),
            ("FONTNAME",(0,0),(-1,-1),FONT),
            ("FONTSIZE",(0,0),(-1,-1),12)

        ])
    )

    elements.append(sign_table)

    elements.append(Spacer(1,15))

    # ==========================
    # ISSUE DATE
    # ==========================

    issue_date = datetime.datetime.now().strftime("%d-%m-%Y")

    elements.append(
        Paragraph(
            f"<b>Date of Issue :</b> {issue_date}",
            normal
        )
    )

    elements.append(Spacer(1,20))

    # ==========================
    # FOOTER
    # ==========================

    elements.append(
        Paragraph(
            "<para align='center'><font size='10'>"
            "Generated from NRSP SPHF MIS Dashboard"
            "<br/>Designed & Developed by <b>Waseem Baloch</b>"
            "</font></para>",
            styles["Normal"]
        )
    )

    # ==========================
    # BUILD PDF
    # ==========================

    doc.build(elements)

    pdf = buffer.getvalue()

    buffer.close()

    return pdf
    
df = load_data()

# =========================
# COLUMN VALIDATION
# =========================

required_columns = [
    "District",
    "Bank",

    "SPHF 1st Disbursement status Yes/No",
    "1st installment withdrawal Yes/No",

    "SPHF 2nd Disbursement status Yes/No",
    "2nd installment withdrawal Yes/No",

    "SPHF 3rd Disbursement status Yes/No",
    "3rd installment withdrawal Yes/No",

    "SPHF 4th Disbursement status Yes/No",
    "4th installment withdrawal Yes/No",

    "1st Withdrawal date",
    "2nd Withdrawal Date",
    "3rd Withdrawal Date",
    "4th Withdrawal Date",

    "Plinth Verify Yes/No",
    "Lintel Verify Yes/No",
    "Roof Verify Yes/No",
    "Completion Yes/No",

    "Remarks",

    "UUID",
    "CNIC No.",
    "Beneficiary Name",
    "Father/Husband Name",
    "Mobile Number",
    "Gender",
    "Tehsil",
    "UC",
    "Village",
    "Account No.",
    "S. No."
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    st.error("❌ Missing Columns Found in Google Sheet")
    st.write(missing_columns)
    st.stop()
    
# =========================
# HEADER WITH LOGOS
# =========================

st.markdown(
    """
    <style>
    .nrsp-banner [data-testid="stHorizontalBlock"] {
        align-items: center;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown('<div class="nrsp-banner">', unsafe_allow_html=True)

col1, col2, col3 = st.columns([1.3, 3, 1.3])

with col1:
    st.image(NRSP_LOGO, width=190)

with col2:
    st.markdown(
        """
        <div class="nrsp-title">NRSP – SPHF Flood Reconstruction MIS</div>
        <div class="nrsp-subtitle">Government of Balochistan &nbsp;•&nbsp; SPHF Project &nbsp;•&nbsp; National Rural Support Programme</div>
        """,
        unsafe_allow_html=True
    )

with col3:
    st.image(SPHF_LOGO, width=190)

st.markdown('</div>', unsafe_allow_html=True)


# =========================
# HELPERS
# =========================

def is_yes(series):
    return (
        series.fillna("")
        .astype(str)
        .str.strip()
        .str.upper()
        .eq("YES")
    )

def yes_count(series):
    return is_yes(series).sum()

def no_remarks(series):
    return (
        series.fillna("")
        .astype(str)
        .str.strip()
        .eq("")
    )
    

# =========================
# COLUMN NAMES
# =========================

DISTRICT = "District"
BANK = "Bank"

SPHF1 = "SPHF 1st Disbursement status Yes/No"
WD1 = "1st installment withdrawal Yes/No"

SPHF2 = "SPHF 2nd Disbursement status Yes/No"
WD2 = "2nd installment withdrawal Yes/No"

SPHF3 = "SPHF 3rd Disbursement status Yes/No"
WD3 = "3rd installment withdrawal Yes/No"

SPHF4 = "SPHF 4th Disbursement status Yes/No"
WD4 = "4th installment withdrawal Yes/No"

# Withdrawal Date columns used only for Stage Verification Pending PDF filtering
WD_DATE1 = "1st Withdrawal date"
WD_DATE2 = "2nd Withdrawal Date"
WD_DATE3 = "3rd Withdrawal Date"
WD_DATE4 = "4th Withdrawal Date"

PLINTH = "Plinth Verify Yes/No"
LINTEL = "Lintel Verify Yes/No"
ROOF = "Roof Verify Yes/No"
COMP = "Completion Yes/No"
REMARKS = "Remarks"


# =========================
# FILTER
# =========================

districts = ["All"] + sorted(
    df[DISTRICT]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)

st.sidebar.markdown("### 🏘️ Filters")

selected_district = st.sidebar.selectbox(
    "District Filter",
    districts
)

df_all = df.copy()   # original data (sirf PDF ke liye)

if selected_district != "All":
    df = df[df[DISTRICT].astype(str) == selected_district]


# Sirf PDF lists ke liye Ghari rule
def pdf_district_rule(data):
    data = data.copy()

    uc_norm = data["UC"].fillna("").astype(str).str.strip().str.lower()
    dist_norm = (
        data["District"].fillna("").astype(str)
        .str.strip().str.lower().str.replace(" ", "", regex=False)
    )

    ghari_in_jaffarabad = (
        uc_norm.eq("ghari") &
        dist_norm.str.contains("jaf+arabad", regex=True)
    )

    # Sheet me Sohbatpur ki jo spelling hai wohi use hogi
    sohbat_labels = data.loc[
        dist_norm.str.contains("so(?:h)?batpur", regex=True), "District"
    ]
    target = sohbat_labels.iloc[0] if len(sohbat_labels) else "Sohbatpur"

    data.loc[ghari_in_jaffarabad, "District"] = target
    return data


pdf_base = pdf_district_rule(df_all)

if selected_district != "All":
    pdf_base = pdf_base[
        pdf_base[DISTRICT].astype(str) == selected_district
    ]

# =========================
# INSTALLMENT LOGIC
# =========================

d1 = yes_count(df[WD1])
p1 = (
    is_yes(df[SPHF1]) &
    ~is_yes(df[WD1]) &
    no_remarks(df[REMARKS])
).sum()

d2 = yes_count(df[WD2])
p2 = (
    is_yes(df[SPHF2]) &
    ~is_yes(df[WD2]) &
    no_remarks(df[REMARKS])
).sum()

d3 = yes_count(df[WD3])
p3 = (
    is_yes(df[SPHF3]) &
    ~is_yes(df[WD3]) &
    no_remarks(df[REMARKS])
).sum()

d4 = yes_count(df[WD4])
p4 = (
    is_yes(df[SPHF4]) &
    ~is_yes(df[WD4]) &
    no_remarks(df[REMARKS])
).sum()

total_done = d1 + d2 + d3 + d4
total_pending = p1 + p2 + p3 + p4

# =========================
# SPHF DISBURSEMENT OVERVIEW
# =========================

sp1 = yes_count(df[SPHF1])
sp2 = yes_count(df[SPHF2])
sp3 = yes_count(df[SPHF3])
sp4 = yes_count(df[SPHF4])

total_disbursed = sp1 + sp2 + sp3 + sp4

total_beneficiaries = len(df)
completion_verified = yes_count(df[COMP])
completion_pct = round(
    (completion_verified / total_beneficiaries) * 100, 1
) if total_beneficiaries > 0 else 0

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card" style="background:linear-gradient(135deg,#0b6e4f,#063d1e);">
            <div class="kpi-icon">👨‍👩‍👧‍👦</div>
            <div class="kpi-value">{total_beneficiaries:,}</div>
            <div class="kpi-label">TOTAL BENEFICIARIES</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#1565c0,#0d3b73);">
            <div class="kpi-icon">🏦</div>
            <div class="kpi-value">{total_disbursed:,}</div>
            <div class="kpi-label">TOTAL DISBURSEMENTS</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#ef6c00,#a24800);">
            <div class="kpi-icon">⏳</div>
            <div class="kpi-value">{total_pending:,}</div>
            <div class="kpi-label">WITHDRAWALS PENDING</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#8e24aa,#4a148c);">
            <div class="kpi-icon">🏆</div>
            <div class="kpi-value">{completion_pct}%</div>
            <div class="kpi-label">HOUSES COMPLETED</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

section_header("🏦 SPHF Disbursement Overview")

r1c1, r1c2, r1c3, r1c4, r1c5 = st.columns(5)

r1c1.metric("1st Disbursed", sp1)
r1c2.metric("2nd Disbursed", sp2)
r1c3.metric("3rd Disbursed", sp3)
r1c4.metric("4th Disbursed", sp4)
r1c5.metric("Total Disbursed", total_disbursed)

sp_df = pd.DataFrame({
    "Installment":["1st","2nd","3rd","4th"],
    "Disbursed":[sp1,sp2,sp3,sp4]
})

st.plotly_chart(
    px.bar(
        sp_df,
        x="Installment",
        y="Disbursed",
        title="SPHF Installment Disbursement",
        color="Installment",
        color_discrete_sequence=px.colors.qualitative.Bold,
        text="Disbursed"
    ),
    use_container_width=True
)

section_header("💰 Overall Trenches Withdrawal Summary")

r2c1, r2c2, r2c3 = st.columns(3)

r2c1.metric("Withdrawals Done", total_done)
r2c2.metric("Withdrawals Pending", total_pending)

pending_pct = round(
    (total_pending / (total_done + total_pending)) * 100, 2
) if (total_done + total_pending) > 0 else 0

r2c3.metric("Pending %", f"{pending_pct}%")

section_header("🏗️ Verification Progress")

r3c1, r3c2, r3c3, r3c4 = st.columns(4)

r3c1.metric("Plinth Verified", yes_count(df[PLINTH]))
r3c2.metric("Lintel Verified", yes_count(df[LINTEL]))
r3c3.metric("Roof Verified", yes_count(df[ROOF]))
r3c4.metric("Completion Verified", yes_count(df[COMP]))


# =========================
# INSTALLMENT SUMMARY
# =========================

section_header("📊 Installment Wise Withdrawal Summary")

inst_df = pd.DataFrame({
    "Installment": ["1st", "2nd", "3rd", "4th"],
    "Done": [d1, d2, d3, d4],
    "Pending": [p1, p2, p3, p4]
})

render_table(inst_df)

fig1 = px.bar(
    inst_df,
    x="Installment",
    y=["Done", "Pending"],
    barmode="group",
    title="Installment Wise Done vs Pending",
    color_discrete_sequence=["#0b6e4f", "#e67e22"]
)

st.plotly_chart(fig1, use_container_width=True)


# =========================
# BANK WISE INSTALLMENT REPORT
# =========================

section_header("🏦 Bank Wise Installment Withdrawal Report")

bank_rows = []

for bank, g in df.groupby(BANK):

    bd1 = yes_count(g[WD1])
    bp1 = (is_yes(g[SPHF1]) & ~is_yes(g[WD1])).sum()

    bd2 = yes_count(g[WD2])
    bp2 = (is_yes(g[SPHF2]) & ~is_yes(g[WD2])).sum()

    bd3 = yes_count(g[WD3])
    bp3 = (is_yes(g[SPHF3]) & ~is_yes(g[WD3])).sum()

    bd4 = yes_count(g[WD4])
    bp4 = (is_yes(g[SPHF4]) & ~is_yes(g[WD4])).sum()

    bank_rows.append({

        "Bank": bank,

        "1st Done": bd1,
        "1st Pending": bp1,

        "2nd Done": bd2,
        "2nd Pending": bp2,

        "3rd Done": bd3,
        "3rd Pending": bp3,

        "4th Done": bd4,
        "4th Pending": bp4,

        "Total Done": bd1+bd2+bd3+bd4,
        "Total Pending": bp1+bp2+bp3+bp4
    })

bank_detail_df = pd.DataFrame(bank_rows)

render_table(bank_detail_df)

# Download Button

csv_bank_detail = bank_detail_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "📥 Download Bank Wise Installment Report",
    csv_bank_detail,
    "Bank_Wise_Installment_Report.csv",
    "text/csv"
)

# =========================
# BANK WISE WITHDRAWAL PENDING
# =========================

section_header("⏳ Bank Wise Withdrawal Pending")

pending_rows = []

for bank, g in df.groupby(BANK):

    bp1 = (is_yes(g[SPHF1]) & ~is_yes(g[WD1])).sum()

    bp2 = (is_yes(g[SPHF2]) & ~is_yes(g[WD2])).sum()

    bp3 = (is_yes(g[SPHF3]) & ~is_yes(g[WD3])).sum()

    bp4 = (is_yes(g[SPHF4]) & ~is_yes(g[WD4])).sum()

    pending_rows.append({

        "Bank": bank,

        "1st Pending": bp1,
        "2nd Pending": bp2,
        "3rd Pending": bp3,
        "4th Pending": bp4,

        "Total Pending": bp1 + bp2 + bp3 + bp4

    })

bank_pending_df = pd.DataFrame(pending_rows)

render_table(bank_pending_df)

csv_pending = bank_pending_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "📥 Download Bank Wise Pending Report",
    csv_pending,
    "Bank_Wise_Pending_Report.csv",
    "text/csv"
)

# =========================
# DISTRICT VERIFICATION
# =========================

section_header("✅ District Wise Verification Done")

dist_done_rows = []

for district, g in df.groupby(DISTRICT):

    dist_done_rows.append({

        "District": district,

        "Plinth Done": yes_count(g[PLINTH]),
        "Lintel Done": yes_count(g[LINTEL]),
        "Roof Done": yes_count(g[ROOF]),
        "Completion Done": yes_count(g[COMP])

    })

dist_done_df = pd.DataFrame(dist_done_rows)

render_table(dist_done_df)

csv_done = dist_done_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "📥 Download District Verification Done Report",
    csv_done,
    "District_Verification_Done.csv",
    "text/csv"
)

# =========================
# DISTRICT VERIFICATION PENDING
# =========================

section_header("⏳ District Wise Verification Pending")

dist_pending_rows = []

for district, g in df.groupby(DISTRICT):

    dist_pending_rows.append({

        "District": district,

        "Plinth Pending":
            len(g) - yes_count(g[PLINTH]),

        "Lintel Pending":
            len(g) - yes_count(g[LINTEL]),

        "Roof Pending":
            len(g) - yes_count(g[ROOF]),

        "Completion Pending":
            len(g) - yes_count(g[COMP])

    })

dist_pending_df = pd.DataFrame(dist_pending_rows)

render_table(dist_pending_df)

csv_pending = dist_pending_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "📥 Download District Verification Pending Report",
    csv_pending,
    "District_Verification_Pending.csv",
    "text/csv"
)


# =========================
# PENDING WITHDRAWAL DOWNLOAD
# =========================

section_header("📥 Download Pending Withdrawal Beneficiary List")

selected_bank = st.selectbox(
    "🏦 Select Bank",
    sorted(df[BANK].dropna().unique()),
    key="pending_bank"
)

installment = st.selectbox(
    "💳 Select Installment",
    [
        "1st Installment",
        "2nd Installment",
        "3rd Installment",
        "4th Installment"
    ]
)

if installment == "1st Installment":

    pending_df = pdf_base[
        is_yes(pdf_base[SPHF1]) &
        ~is_yes(pdf_base[WD1]) &
        no_remarks(pdf_base[REMARKS]) &
        (pdf_base[BANK] == selected_bank)
    ]

elif installment == "2nd Installment":

    pending_df = pdf_base[
        is_yes(pdf_base[SPHF2]) &
        ~is_yes(pdf_base[WD2]) &
        no_remarks(pdf_base[REMARKS]) &
        (pdf_base[BANK] == selected_bank)
    ]

elif installment == "3rd Installment":

    pending_df = pdf_base[
        is_yes(pdf_base[SPHF3]) &
        ~is_yes(pdf_base[WD3]) &
        no_remarks(pdf_base[REMARKS]) &
        (pdf_base[BANK] == selected_bank)
    ]

else:

    pending_df = pdf_base[
        is_yes(pdf_base[SPHF4]) &
        ~is_yes(pdf_base[WD4]) &
        no_remarks(pdf_base[REMARKS]) &
        (pdf_base[BANK] == selected_bank)
    ]
    
st.info(
    f"Total Pending Beneficiaries: {len(pending_df)}"
)

# A to M Columns Only

download_cols = [
    "S. No.",
    "UUID",
    "Beneficiary Name",
    "Father/Husband Name",
    "Mobile Number",
    "CNIC No.",
    "District",
    "Tehsil",
    "UC",
    "Village",
    "Account No.",
    "Bank"
]

pending_download = pending_df[download_cols].copy()

# --------------------------
# Disbursed Date column (selected installment ki disbursed date)
# Sheet column names: "Disbursed Date 1st installment" ... "4th installment"
# Agar sheet me column na mile to blank aayega (app crash nahi hogi).
# --------------------------
_disb_date_names = {
    "1st Installment": "Disbursed Date 1st installment",
    "2nd Installment": "Disbursed Date 2nd installment",
    "3rd Installment": "Disbursed Date 3rd installment",
    "4th Installment": "Disbursed Date 4th installment",
}
_disb_target = _disb_date_names[installment].strip().lower()
_disb_col = next(
    (c for c in pending_df.columns
     if " ".join(str(c).split()).lower() == _disb_target),
    None
)

if _disb_col is not None:
    _raw_disb = pending_df.loc[pending_download.index, _disb_col]
    _parsed_disb = pd.to_datetime(_raw_disb, errors="coerce", dayfirst=True)
    _disb_text = _parsed_disb.dt.strftime("%d-%m-%Y")
    # Jo date parse na ho usay original text me hi rehne do
    _disb_text = _disb_text.where(
        _parsed_disb.notna(),
        _raw_disb.fillna("").astype(str)
    )
    pending_download["Disbursed Date"] = _disb_text.fillna("")
else:
    pending_download["Disbursed Date"] = ""

# Village A-Z
pending_download = pending_download.sort_values(
    by="Village",
    ascending=True
)

pdf = create_pending_pdf(
    pending_download,
    selected_bank,
    f"{installment} Pending Withdrawal"
)

st.download_button(
    label="📄 Download PDF Report",
    data=pdf,
    file_name=f"{selected_bank}_{installment}_Pending_List.pdf",
    mime="application/pdf"
)

# =========================
# STAGE VERIFICATION PENDING DOWNLOAD
# =========================

section_header("🏗 Stage Verification Pending Download")

stage = st.selectbox(
    "Select Stage",
    [
        "Plinth",
        "Lintel",
        "Roof",
        "Completion"
    ],
    key="stage_name"
)

bank_option = st.selectbox(
    "🏦 Select Bank",
    ["All"] + sorted(df[BANK].dropna().unique().tolist()),
    key="stage_bank"
)

district_option = st.selectbox(
    "📍 Select District",
    ["All"] + sorted(df[DISTRICT].dropna().unique().tolist()),
    key="stage_district"
)

stage_df = pdf_base.copy()

if bank_option != "All":
    stage_df = stage_df[
        stage_df[BANK] == bank_option
    ]

if district_option != "All":
    stage_df = stage_df[
        stage_df[DISTRICT] == district_option
    ]

# --------------------------
# Select the correct withdrawal date column for the selected stage.
# This keeps 1st/2nd/3rd/4th withdrawal dates completely separate.
# --------------------------
if stage == "Plinth":
    stage_withdrawal_date_col = WD_DATE1
elif stage == "Lintel":
    stage_withdrawal_date_col = WD_DATE2
elif stage == "Roof":
    stage_withdrawal_date_col = WD_DATE3
else:
    stage_withdrawal_date_col = WD_DATE4

# Convert dates only for filtering/display; original data is not changed.
stage_df = stage_df.copy()
stage_df["__WithdrawalDate"] = pd.to_datetime(
    stage_df[stage_withdrawal_date_col],
    errors="coerce",
    dayfirst=True
)

# --------------------------
# PLINTH
# --------------------------

if stage == "Plinth":

    stage_df = stage_df[
        is_yes(stage_df[SPHF1]) &
        is_yes(stage_df[WD1]) &
        ~is_yes(stage_df[PLINTH])
    ]

# --------------------------
# LINTEL
# --------------------------

elif stage == "Lintel":

    stage_df = stage_df[
        is_yes(stage_df[SPHF2]) &
        is_yes(stage_df[WD2]) &
        ~is_yes(stage_df[LINTEL])
    ]

# --------------------------
# ROOF
# --------------------------

elif stage == "Roof":

    stage_df = stage_df[
        is_yes(stage_df[SPHF3]) &
        is_yes(stage_df[WD3]) &
        ~is_yes(stage_df[ROOF])
    ]

# --------------------------
# COMPLETION
# --------------------------

else:

    stage_df = stage_df[
        is_yes(stage_df[SPHF4]) &
        is_yes(stage_df[WD4]) &
        ~is_yes(stage_df[COMP])
    ]

# --------------------------
# EXCEL-STYLE MULTI-DATE FILTER
# --------------------------
# Searchable multiselect. "Select All" keeps all available dates selected.
valid_stage_dates = (
    stage_df["__WithdrawalDate"]
    .dropna()
    .dt.normalize()
    .drop_duplicates()
    .sort_values()
)

stage_date_values = [
    d.strftime("%d-%m-%Y") for d in valid_stage_dates
]

select_all_dates = st.checkbox(
    "☑ Select All Withdrawal Dates",
    value=True,
    key="stage_select_all_dates"
)

if select_all_dates:
    selected_stage_dates = stage_date_values
else:
    selected_stage_dates = st.multiselect(
        "📅 Select Withdrawal Date(s) — multiple selection allowed",
        stage_date_values,
        default=stage_date_values,
        key="stage_withdrawal_dates"
    )

if not select_all_dates:
    selected_date_set = set(selected_stage_dates)
    stage_df = stage_df[
        stage_df["__WithdrawalDate"]
        .dt.strftime("%d-%m-%Y")
        .isin(selected_date_set)
    ]

# Village A-Z
stage_df = stage_df.sort_values(
    "Village"
)

st.success(
    f"Total {stage} Pending : {len(stage_df)}"
)

# =====================================
# STAGE VERIFICATION PDF DOWNLOAD
# =====================================

download_cols = [
    "S. No.",
    "UUID",
    "Beneficiary Name",
    "Father/Husband Name",
    "Mobile Number",
    "Gender",
    "CNIC No.",
    "District",
    "Tehsil",
    "UC",
    "Village",
    stage_withdrawal_date_col
]

stage_download = stage_df[download_cols].copy()
stage_download = stage_download.rename(
    columns={stage_withdrawal_date_col: "Withdrawal Date"}
)

# Show dates consistently in the PDF.
stage_download["Withdrawal Date"] = pd.to_datetime(
    stage_download["Withdrawal Date"],
    errors="coerce",
    dayfirst=True
).dt.strftime("%d-%m-%Y")
stage_download["Withdrawal Date"] = stage_download["Withdrawal Date"].fillna("")

stage_download["Remarks"] = ""

# Village A-Z
stage_download = stage_download.sort_values(
    by="Village",
    ascending=True
)

# Remove internal helper column; it never enters the PDF.
stage_df = stage_df.drop(columns=["__WithdrawalDate"], errors="ignore")

if select_all_dates:
    date_label = "All Withdrawal Dates"
elif selected_stage_dates:
    date_label = ", ".join(selected_stage_dates)
else:
    date_label = "No Withdrawal Date Selected"

pdf_stage = create_pending_pdf(
    stage_download,
    bank_option,
    f"{stage} Verification Pending | Withdrawal Date: {date_label}"
)

st.download_button(
    label="📄 Download Stage Verification Pending PDF",
    data=pdf_stage,
    file_name=f"{stage}_Verification_Pending.pdf",
    mime="application/pdf"
)

# -------------------------------------
# UC WISE STAGE VERIFICATION PENDING PDFs
# -------------------------------------

import re as _re
import zipfile as _zipfile


def _safe_name(text):
    cleaned = _re.sub(r"[^A-Za-z0-9_-]+", "_", str(text).strip()).strip("_")
    return cleaned or "Unknown"


@st.cache_data(show_spinner=False)
def build_uc_wise_pdfs(data, stage_name, bank_name, date_text):
    """Return ({uc_label: pdf_bytes}, zip_bytes) - one PDF per UC for the given data."""
    uc_series = data["UC"].fillna("").astype(str).str.strip()
    uc_series = uc_series.where(uc_series != "", "No UC")

    pdfs = {}
    for uc_name in sorted(uc_series.unique()):
        uc_data = data[uc_series == uc_name]
        pdfs[uc_name] = create_pending_pdf(
            uc_data,
            bank_name,
            f"{stage_name} Verification Pending | UC: {uc_name} | Withdrawal Date: {date_text}"
        )

    zip_buffer = BytesIO()
    used_names = set()
    with _zipfile.ZipFile(zip_buffer, "w", _zipfile.ZIP_DEFLATED) as zf:
        for uc_name, pdf_bytes in pdfs.items():
            fname = f"{stage_name}_Pending_UC_{_safe_name(uc_name)}"
            candidate, n = fname, 2
            while candidate in used_names:
                candidate = f"{fname}_{n}"
                n += 1
            used_names.add(candidate)
            zf.writestr(candidate + ".pdf", pdf_bytes)

    return pdfs, zip_buffer.getvalue()


section_header(f"📍 UC Wise {stage} Verification Pending PDFs")

if stage_download.empty:
    st.info(f"No {stage} verification pending records for the selected filters.")
else:
    uc_pdfs, uc_zip = build_uc_wise_pdfs(
        stage_download, stage, bank_option, date_label
    )

    st.info(f"Total UCs with {stage} Pending: {len(uc_pdfs)}")

    st.download_button(
        label=f"📦 Download All UCs Separately ({len(uc_pdfs)} PDFs in one ZIP)",
        data=uc_zip,
        file_name=f"{stage}_Verification_Pending_UC_Wise.zip",
        mime="application/zip",
        key="uc_zip_download"
    )

    uc_counts = (
        stage_download["UC"].fillna("").astype(str).str.strip()
        .replace("", "No UC").value_counts()
    )

    for uc_name, uc_pdf in uc_pdfs.items():
        uc_col1, uc_col2 = st.columns([3, 2])
        uc_col1.markdown(
            f"**{_html_lib.escape(uc_name)}** — {int(uc_counts.get(uc_name, 0))} pending"
        )
        uc_col2.download_button(
            label=f"📄 {uc_name} PDF",
            data=uc_pdf,
            file_name=f"{stage}_Pending_UC_{_safe_name(uc_name)}.pdf",
            mime="application/pdf",
            key=f"uc_pdf_{_safe_name(uc_name)}"
        )

# =========================
# PLR LIST (EXCEL) - Verified, next installment pending
# =========================

# (Stage, Verify column, next installment, SPHF column, Withdrawal column)
PLR_RULES = [
    ("Plinth", PLINTH, "2nd", SPHF2, WD2),
    ("Lintel", LINTEL, "3rd", SPHF3, WD3),
    ("Roof",   ROOF,   "4th", SPHF4, WD4),
]

PLR_ID_COLS = [
    "UUID", "Beneficiary Name", "Father/Husband Name", "Mobile Number",
    "Gender", "CNIC No.", "District", "Tehsil", "UC", "Village",
    "Account No.", "Bank"
]


def build_plr_lists(data):
    """Return (sheets, checks).

    Installments are released in sequence (2nd -> 3rd -> 4th), so each
    beneficiary appears in only ONE list: the earliest pending installment,
    provided the related stage is verified.
    """
    data = data.sort_values(["District", "UC", "Village"])
    status_cols = [PLINTH, LINTEL, ROOF, SPHF1, SPHF2, SPHF3, SPHF4]

    def _make(rows, extra):
        out = rows[PLR_ID_COLS].copy()
        for name, values in extra.items():
            out[name] = values
        for c in status_cols + [REMARKS]:
            out[c] = rows[c]
        out.insert(0, "S. No.", range(1, len(out) + 1))
        return out

    def _add_note(notes, mask, text):
        notes[mask] += text + "; "

    sheets = {}
    notes = pd.Series("", index=data.index)
    earlier_received = pd.Series(True, index=data.index)   # all earlier ones received
    any_due = pd.Series(False, index=data.index)
    next_inst = pd.Series("", index=data.index)

    for i, (stage_name, verify_col, inst, sphf_col, wd_col) in enumerate(PLR_RULES):
        # Withdrawal = Yes also means the installment was received
        received = is_yes(data[sphf_col]) | is_yes(data[wd_col])
        first_missing = earlier_received & ~received
        due = first_missing & is_yes(data[verify_col])

        sheets[stage_name] = _make(data[due], {"Next Installment": f"{inst} Installment"})
        next_inst[due] = f"{inst} Installment"
        any_due |= due

        # A later stage is verified but this one is not: check the sheet
        later_verified = pd.Series(False, index=data.index)
        for _, later_col, _, _, _ in PLR_RULES[i + 1:]:
            later_verified |= is_yes(data[later_col])
        _add_note(
            notes, first_missing & ~is_yes(data[verify_col]) & later_verified,
            f"{inst} installment pending: {stage_name} is not verified but a later stage is"
        )
        _add_note(
            notes, is_yes(data[wd_col]) & ~is_yes(data[sphf_col]),
            f"{inst} Withdrawal is Yes but Disbursement is not Yes"
        )

        earlier_received &= received

    sheets = {
        "All PLR": _make(data[any_due], {"Next Installment": next_inst[any_due]}),
        **sheets
    }

    flagged = notes != ""
    checks = _make(data[flagged], {"Check Reason": notes[flagged].str.rstrip("; ")})
    return sheets, checks


@st.cache_data(show_spinner=False)
def create_plr_excel(sheets, conflicts, filter_text):
    """Formatted Excel file: Summary + All PLR + Plinth + Lintel + Roof."""
    from openpyxl import Workbook
    from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    head_fill = PatternFill("solid", fgColor="0B6E4F")
    head_font = Font(bold=True, color="FFFFFF")
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _clean(v):
        if pd.isna(v):
            return ""
        if isinstance(v, float) and v.is_integer():
            return str(int(v))
        return ILLEGAL_CHARACTERS_RE.sub("", str(v)).strip()

    def _write(ws, frame):
        ws.append([str(c) for c in frame.columns])
        for values in frame.itertuples(index=False, name=None):
            ws.append([_clean(v) for v in values])

        for row in ws.iter_rows():
            for cell in row:
                cell.border = border
                if cell.data_type == "f":          # keep text starting with "=" from becoming a formula
                    cell.data_type = "s"
        for cell in ws[1]:
            cell.fill = head_fill
            cell.font = head_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        for i, column in enumerate(ws.iter_cols(), start=1):
            longest = max((len(str(c.value or "")) for c in column[1:]), default=0)
            ws.column_dimensions[get_column_letter(i)].width = min(max(longest + 3, 12), 40)

        # keep S. No. numeric
        for r in range(2, ws.max_row + 1):
            ws.cell(r, 1).value = r - 1

        ws.freeze_panes = "D2"
        ws.auto_filter.ref = ws.dimensions
        ws.page_setup.orientation = "landscape"
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToHeight = 0
        ws.print_title_rows = "1:1"

    wb = Workbook()
    summary = wb.active
    summary.title = "Summary"
    summary.append(["NRSP - SPHF PLR List"])
    summary["A1"].font = Font(bold=True, size=14)
    summary.append([filter_text])
    summary.append([])
    summary.append(["Sheet", "Condition", "Total"])
    for cell in summary[4]:
        cell.fill = head_fill
        cell.font = head_font

    for stage_name, _, inst, _, _ in PLR_RULES:
        summary.append([
            stage_name,
            f"{stage_name} Verified = Yes, {inst} installment pending",
            len(sheets[stage_name])
        ])
    summary.append([
        "All PLR",
        "Total of Plinth + Lintel + Roof",
        len(sheets["All PLR"])
    ])
    if not conflicts.empty:
        summary.append([
            "Data Check",
            "Please verify these entries (see Check Reason column)",
            len(conflicts)
        ])
    summary.column_dimensions["A"].width = 16
    summary.column_dimensions["B"].width = 68
    summary.column_dimensions["C"].width = 10

    for name, frame in sheets.items():
        _write(wb.create_sheet(name), frame)
    if not conflicts.empty:
        _write(wb.create_sheet("Data Check"), conflicts)

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


section_header("📗 PLR List Download (Excel)")

st.caption(
    "Stage verified and installment pending. Each beneficiary appears in only one list, based on the earliest pending installment (2nd → 3rd → 4th)."
)

plr_c1, plr_c2 = st.columns(2)

plr_district = plr_c1.selectbox(
    "📍 Select District",
    ["All"] + sorted(pdf_base[DISTRICT].dropna().astype(str).unique().tolist()),
    key="plr_district"
)

plr_bank = plr_c2.selectbox(
    "🏦 Select Bank",
    ["All"] + sorted(pdf_base[BANK].dropna().astype(str).unique().tolist()),
    key="plr_bank"
)

plr_skip_remarks = st.checkbox(
    "Exclude cases with Remarks",
    value=False,
    key="plr_skip_remarks"
)

plr_data = pdf_base
if plr_district != "All":
    plr_data = plr_data[plr_data[DISTRICT].astype(str) == plr_district]
if plr_bank != "All":
    plr_data = plr_data[plr_data[BANK].astype(str) == plr_bank]
if plr_skip_remarks:
    plr_data = plr_data[no_remarks(plr_data[REMARKS])]

plr_sheets, plr_conflicts = build_plr_lists(plr_data)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Plinth → 2nd Pending", len(plr_sheets["Plinth"]))
m2.metric("Lintel → 3rd Pending", len(plr_sheets["Lintel"]))
m3.metric("Roof → 4th Pending", len(plr_sheets["Roof"]))
m4.metric("Total Beneficiaries", len(plr_sheets["All PLR"]))

if not plr_conflicts.empty:
    st.warning(
        f"⚠️ {len(plr_conflicts)} record(s) need checking. "
        "See the 'Data Check' sheet in the Excel file for the reason."
    )

plr_filter_text = (
    f"District: {plr_district} | Bank: {plr_bank} | "
    f"Remarks cases: {'Excluded' if plr_skip_remarks else 'Included'}"
)

st.download_button(
    label="📗 Download PLR Excel File",
    data=create_plr_excel(plr_sheets, plr_conflicts, plr_filter_text),
    file_name=f"PLR_List_{datetime.date.today():%d-%m-%Y}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    key="plr_excel_download"
)

# =========================
# REMARKS
# =========================

section_header("📝 AH Remarks Cases")

remarks_df = df[
    df[REMARKS]
    .fillna("")
    .astype(str)
    .str.strip()
    != ""
]

st.info(f"Total Remarks Cases: {len(remarks_df)}")

if remarks_df.empty:
    st.success("No Remarks Cases Found.")
else:
    st.dataframe(
        remarks_df,
        use_container_width=True
    )

    csv_remarks = remarks_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Download Remarks Report",
        csv_remarks,
        "AH_Remarks_Cases.csv",
        "text/csv"
    )

# =========================
# COMPLETION CERTIFICATES
# =========================

section_header("🏆 House Completion Certificates")

st.info(
    "Generate professional completion certificates for completed SPHF beneficiaries."
)

certificate_uuid = st.text_input(
    "Enter Beneficiary UUID",
    key="certificate_uuid"
).strip()

generate_certificate = st.button(
    "Generate Completion Certificate",
    key="generate_certificate"
)

if generate_certificate:

    if certificate_uuid == "":

        st.warning("Please enter Beneficiary UUID.")

    else:

        beneficiary = df[
            df["UUID"].astype(str).str.strip() == certificate_uuid
        ]

        if beneficiary.empty:

            st.error("❌ No beneficiary found for this UUID.")

        else:

            beneficiary = beneficiary.iloc[0]

            # Check Completion Status
            completion = str(
                beneficiary["Completion Yes/No"]
            ).strip().upper()

            if completion != "YES":

                st.warning(
                    "⚠️ This beneficiary has not completed the house yet. Certificate cannot be generated."
                )

            else:

                st.success(
                    f"Certificate Loaded Successfully for {beneficiary['Beneficiary Name']}"
                )                
                st.markdown("---")

                col1, col2, col3 = st.columns([1,1,1])

                with col1:
                    st.image(GOVT_LOGO, width=100)

                with col2:
                    st.image(SPHF_LOGO, width=100)

                with col3:
                    st.image(NRSP_LOGO, width=100)

                st.markdown(
                    "<h1 style='text-align:center;color:#006400;'>HOUSE COMPLETION CERTIFICATE</h1>",
                        unsafe_allow_html=True,
                )

                st.markdown(
                    "<h3 style='text-align:center;'>Sindh People's Housing for Flood Affectees (SPHF)</h3>",
                        unsafe_allow_html=True,
                )

                st.divider()

                st.write("### Beneficiary Information")

                st.table({
                    "Field": [
                        "UUID",
                        "Beneficiary Name",
                        "Father / Husband",
                        "CNIC",
                        "Village",
                        "UC",
                        "Tehsil",
                        "District"
                ],
                "Value": [
                    beneficiary["UUID"],
                    beneficiary["Beneficiary Name"],
                    beneficiary["Father/Husband Name"],
                    beneficiary["CNIC No."],
                    beneficiary["Village"],
                    beneficiary["UC"],
                    beneficiary["Tehsil"],
                    beneficiary["District"]
                ]
            })

                pdf_certificate = create_completion_certificate_pdf(
                    beneficiary
                )

                st.download_button(
                    label="📄 Download Official Completion Certificate",
                    data=pdf_certificate,
                    file_name=f"Completion_Certificate_{beneficiary['UUID']}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            
# =========================
# SEARCH
# =========================

section_header("🔍 Search Beneficiary")

search = st.text_input(
    "Enter UUID or CNIC"
).strip()

if search:

    result = df[
        df["UUID"].astype(str).str.contains(search, case=False, na=False)
        |
        df["CNIC No."].astype(str).str.contains(search, case=False, na=False)
    ]

    st.success(f"Total Records Found: {len(result)}")

    if result.empty:
        st.warning("No record found.")
    else:
        st.dataframe(
            result,
            use_container_width=True
        )

# =========================
# OVERALL PROJECT BENEFICIARIES (separate master sheet)
# =========================

OVERALL_SHEET_ID = "1NpWBcDN8pxcG2FPmYvwL73QizQE77gts"

@st.cache_data(ttl=60)
def load_overall_beneficiaries():

    url = f"https://docs.google.com/spreadsheets/d/{OVERALL_SHEET_ID}/export?format=csv"

    try:
        odf = pd.read_csv(url)
        odf.columns = odf.columns.str.strip()
        return odf

    except Exception as e:
        st.error(f"Overall Beneficiaries Sheet Load Error: {e}")
        return pd.DataFrame()

section_header("🌍 Overall Project Beneficiaries")

overall_df = load_overall_beneficiaries()

if overall_df.empty:

    st.warning(
        "⚠️ Overall Beneficiaries data could not be loaded. "
        "Please make sure the sheet is shared as \"Anyone with the link — Viewer\"."
    )

else:

    ocol1, ocol2 = st.columns([1, 3])

    with ocol1:
        st.metric("📋 Total Overall Beneficiaries", f"{len(overall_df):,}")

    with ocol2:
        st.info(
            "This is the complete master list of all project beneficiaries. "
            "Search below by UUID or CNIC Number to view a full beneficiary profile."
        )

    with st.form("overall_search_form"):

        sc1, sc2 = st.columns([4, 1])

        with sc1:
            overall_query = st.text_input(
                "🔎 Search by UUID or CNIC Number",
                placeholder="e.g. 42101-1234567-1  or  a UUID"
            ).strip()

        with sc2:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            overall_search_submit = st.form_submit_button("🔍 Search")

    if overall_search_submit:

        if overall_query == "":

            st.warning("Please enter a UUID or CNIC Number to search.")

        else:

            id_cols = [
                c for c in overall_df.columns
                if "uuid" in c.lower() or "cnic" in c.lower()
            ]

            if not id_cols:

                st.error("❌ No UUID/CNIC column found in the Overall Beneficiaries sheet.")

            else:

                match_mask = pd.Series(False, index=overall_df.index)

                for c in id_cols:
                    match_mask = match_mask | (
                        overall_df[c]
                        .astype(str)
                        .str.contains(overall_query, case=False, na=False)
                    )

                matches = overall_df[match_mask]

                if matches.empty:

                    st.error(
                        "❌ No beneficiary found with this UUID / CNIC in the Overall Project Database."
                    )

                else:

                    st.success(f"✅ {len(matches)} Record(s) Found")

                    for _, matched_row in matches.iterrows():
                        render_beneficiary_card(matched_row, overall_df.columns)

# =========================
# PROJECT STAFF
# =========================

section_header("👥 NRSP Project Staff")

staff_df = load_staff()
staff_df.columns = staff_df.columns.str.strip()

cols = st.columns(3)

for i, (_, row) in enumerate(staff_df.iterrows()):

    with cols[i % 3]:

        designation = str(row["Designation"]).replace("**", "").strip()

        st.markdown(
            f"""
            <div style="
                border:1px solid #e0e0e0;
                border-radius:16px;
                padding:18px;
                text-align:center;
                box-shadow:0px 6px 18px rgba(0,60,30,0.08);
                margin-bottom:20px;
                background: linear-gradient(160deg, #ffffff, #f3fbf6);
                border-top: 4px solid #0b6e4f;
            ">
            """,
            unsafe_allow_html=True
        )

        if (
            "Pic URL" in staff_df.columns
            and pd.notna(row["Pic URL"])
            and str(row["Pic URL"]).strip() != ""
        ):
            try:
                st.image(row["Pic URL"], width=150)
            except Exception:
                pass

        st.markdown(
            f"""
            <h4 style="color:#0b6e4f;margin-bottom:2px;">
                {row['Name']}
            </h4>

            <p style="
                color:#555;
                font-size:15px;
                font-weight:bold;
            ">
                {designation}
            </p>
            """,
            unsafe_allow_html=True
        )

        st.markdown("</div>", unsafe_allow_html=True)
        
# =========================
# WATERMARK
# =========================

st.markdown(
    """
    <hr>
    <div style="
        text-align:center;
        color:#888888;
        font-size:13px;
        opacity:0.75;
        padding-top:10px;
        padding-bottom:10px;
    ">
        <div style="display:flex;align-items:center;justify-content:center;gap:16px;flex-wrap:wrap;">
            """ + profile_avatar_html(84) + """
            <div style="text-align:left;">
                Designed &amp; Developed by<br>
                <b style="font-size:18px;font-family:Poppins,sans-serif;color:#0b6e4f;">""" + DEV_NAME + """</b><br>
                MIS – M&amp;E Officer, NRSP SPHF Project
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)
