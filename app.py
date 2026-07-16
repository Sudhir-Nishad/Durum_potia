try:
    import cv2
except Exception as exc:
    cv2 = None
    CV2_IMPORT_ERROR = exc
else:
    CV2_IMPORT_ERROR = None

import numpy as np

try:
    import torch
    import torch.nn as nn
    from torchvision import models, transforms
except Exception as exc:
    torch = None
    nn = None
    models = None
    transforms = None
    TORCH_IMPORT_ERROR = exc
else:
    TORCH_IMPORT_ERROR = None

from PIL import Image

try:
    from ultralytics import YOLO
except Exception as exc:
    YOLO = None
    ULTRALYTICS_IMPORT_ERROR = exc
else:
    ULTRALYTICS_IMPORT_ERROR = None

from pathlib import Path
import streamlit as st
import subprocess
import sys
import time
import io
import zipfile
import gc

# ReportLab libraries for professional PDF generation
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# ════════════════════════════════════════════════════════════════
# PAGE INITIALIZATION
# ════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="GrainVision AI Studio",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if cv2 is None or torch is None or YOLO is None:
    st.error(
        "The app could not start because a required dependency failed to import. "
        "This is usually caused by missing native system libraries in the deployment image. "
        "Please redeploy after the Linux packages are installed, or contact the maintainer."
    )
    if CV2_IMPORT_ERROR is not None:
        st.code(f"OpenCV import error: {CV2_IMPORT_ERROR}")
    if TORCH_IMPORT_ERROR is not None:
        st.code(f"PyTorch import error: {TORCH_IMPORT_ERROR}")
    if ULTRALYTICS_IMPORT_ERROR is not None:
        st.code(f"Ultralytics import error: {ULTRALYTICS_IMPORT_ERROR}")
    st.stop()

# ════════════════════════════════════════════════════════════════
# DESIGN TOKENS
#   bg #FCFAF5 · brown #5C3D1E · gold #C79222
#   beige #F8F3E7 · border #E7D3A4 · beam #4DA3FF
# ════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap');

:root {
    --bg:      #FCFAF5;
    --brown:   #5C3D1E;
    --gold:    #C79222;
    --beige:   #F8F3E7;
    --border:  #E7D3A4;
    --beam:    #4DA3FF;
    --muted:   #8C7A5C;
    --chamber: #241A0F;
}

/* ---------- Chrome removal ---------- */
[data-testid="stSidebar"], #MainMenu, header, footer,
[data-testid="stHeader"] { display: none !important; }

/* ---------- Base ---------- */
html, body, [class*="css"] { font-family: 'Inter', system-ui, sans-serif; }
.stApp { background: var(--bg); }
.block-container {
    padding-top: 2.6rem;
    padding-bottom: 3.5rem;
    max-width: 1180px;
}
[data-testid="stVerticalBlock"] { gap: 0 !important; }

/* ---------- Typography ---------- */
.gg-title {
    font-family: 'Fraunces', serif;
    font-weight: 700;
    font-size: 36px;
    line-height: 1.1;
    letter-spacing: -0.4px;
    color: var(--brown);
    margin: 0;
}
.gg-subtitle {
    font-size: 11.5px;
    font-weight: 600;
    letter-spacing: 3.2px;
    text-transform: uppercase;
    color: var(--gold);
    margin: 9px 0 0 0;
}
.gg-section {
    font-family: 'Fraunces', serif;
    font-weight: 600;
    font-size: 19px;
    color: var(--brown);
    margin: 0 0 18px 0;
}
.gg-panel-label {
    font-size: 10.5px;
    font-weight: 600;
    letter-spacing: 2.2px;
    text-transform: uppercase;
    color: var(--muted);
    margin: 0 0 12px 2px;
}
.gg-spacer-xl { height: 40px; }
.gg-spacer-lg { height: 28px; }
.gg-spacer-md { height: 18px; }
.gg-spacer-sm { height: 12px; }

/* ---------- Left control panel ---------- */
.gg-controls {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 26px 24px 6px 24px;
    box-shadow: 0 10px 26px -18px rgba(92, 61, 30, .35);
}

/* ---------- Folder path chip ---------- */
.gg-path {
    display: flex;
    align-items: flex-start;
    gap: 9px;
    background: var(--beige);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px 15px;
    margin: 14px 0 20px 0;
    font-size: 12.5px;
    font-weight: 500;
    line-height: 1.45;
    color: var(--brown);
    word-break: break-all;
    animation: gg-fade-in .35s ease both;
}
.gg-path svg { flex-shrink: 0; margin-top: 2px; }
.gg-path-cap {
    display: block;
    font-size: 9.5px;
    font-weight: 600;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 3px;
}

/* ---------- Buttons ---------- */
.stButton > button {
    width: 100%;
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    letter-spacing: .2px;
    border-radius: 12px;
    margin: 0 0 5px 0;
    transition: transform .2s cubic-bezier(.2,.8,.2,1), box-shadow .2s ease, filter .2s ease;
        
}
.stButton > button[kind="secondary"] {
    background: #FFFFFF !important;
    color: var(--brown) !important;
    border: 1px solid var(--border) !important;
    font-size: 14px;
    height: 3.0em;
    box-shadow: 0 4px 12px -6px rgba(92, 61, 30, .28);
}
.stButton > button[kind="secondary"]:hover:not(:disabled) {
    transform: translateY(-2px);
    background: var(--beige) !important;
    border-color: var(--gold) !important;
    box-shadow: 0 10px 20px -8px rgba(199, 146, 34, .42);
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #D9A233 0%, #C79222 45%, #A5761A 100%) !important;
    color: #FFFDF7 !important;
    border: none !important;
    font-size: 15px;
    height: 3.4em;
    box-shadow: 0 8px 20px -7px rgba(165, 118, 26, .62);
}
.stButton > button[kind="primary"]:hover:not(:disabled) {
    transform: translateY(-2px);
    filter: brightness(1.05);
    box-shadow: 0 14px 28px -9px rgba(165, 118, 26, .70);
}
.stButton > button:disabled {
    background: #EDE6D6 !important;
    color: #B3A88F !important;
    border: 1px solid #E2D9C4 !important;
    box-shadow: none;
    transform: none;
    cursor: not-allowed;
}

/* ════════════════════════════════════════════════════════════════
   INSPECTION CHAMBER  (conveyor + grains + laser — preserved)
   ════════════════════════════════════════════════════════════════ */
.gg-chamber {
    position: relative;
    width: 100%;
    height: 268px;
    background:
        radial-gradient(ellipse at 50% 120%, #3A2A18 0%, transparent 62%),
        linear-gradient(180deg, #2E2114 0%, var(--chamber) 100%);
    border: 1px solid #6B5324;
    border-radius: 18px;
    overflow: hidden;
    box-shadow:
        0 0 0 1px rgba(199,146,34,.14),
        0 22px 44px -20px rgba(36, 26, 15, .55),
        inset 0 0 60px rgba(0,0,0,.42);
    animation: gg-fade-in .5s ease both;
}
.gg-chamber::before {
    content: "";
    position: absolute; inset: 0; z-index: 0;
    background:
        repeating-linear-gradient(0deg,  rgba(199,146,34,.05) 0 1px, transparent 1px 26px),
        repeating-linear-gradient(90deg, rgba(199,146,34,.05) 0 1px, transparent 1px 26px);
}
.gg-chamber.gg-idle { opacity: .55; filter: saturate(.6); }
.gg-chamber.gg-done { border-color: #4E8A57; }

/* Captions */
.gg-cap-top {
    position: absolute; top: 18px; left: 0; right: 0; z-index: 6;
    text-align: center;
    font-size: 10.5px; font-weight: 600;
    letter-spacing: 2.6px; text-transform: uppercase;
    color: #E4C87B;
}
.gg-cap-bottom {
    position: absolute; bottom: 12px; left: 0; right: 0; z-index: 6;
    text-align: center;
    font-size: 10.5px; font-weight: 500; letter-spacing: .5px;
    color: #9C8757;
}
.gg-dots span { animation: gg-blink 1.4s infinite; opacity: 0; }
.gg-dots span:nth-child(2) { animation-delay: .22s; }
.gg-dots span:nth-child(3) { animation-delay: .44s; }
@keyframes gg-blink { 0%,100% { opacity: 0; } 50% { opacity: 1; } }

/* Conveyor belt */
.gg-belt {
    position: absolute; left: 0; right: 0; bottom: 46px; z-index: 1;
    height: 10px;
    background: linear-gradient(180deg, #4A3720 0%, #2F2313 100%);
    border-top: 1px solid #7A5F2C;
    overflow: hidden;
}
.gg-belt::after {
    content: "";
    position: absolute; inset: 0; right: -30px;
    background: repeating-linear-gradient(90deg,
        rgba(231,200,119,.30) 0px, rgba(231,200,119,.30) 2px,
        transparent 2px, transparent 15px);
    animation: gg-belt-run 1.15s linear infinite;
    will-change: transform;
}
@keyframes gg-belt-run {
    from { transform: translateX(0); }
    to   { transform: translateX(-15px); }
}

/* Grain lane — SVG kernels ride the belt */
.gg-lane {
    position: absolute; left: 0; right: 0; bottom: 54px; z-index: 3;
    height: 46px;
}
.gg-kernel {
    position: absolute; bottom: 0; left: -60px;
    animation: gg-ride 6s linear infinite;
    will-change: transform;
}
/* Travels the full 65% column + overshoot */
@keyframes gg-ride {
    from { transform: translateX(0); }
    to   { transform: translateX(calc(65vw + 120px)); }
}
.gg-kernel .gg-body {
    filter: drop-shadow(0 2px 3px rgba(0,0,0,.55));
    animation: gg-glow 2.8s ease-in-out infinite;
    transform-box: fill-box;
    transform-origin: center;
}
@keyframes gg-glow {
    0%, 62%, 100% { filter: drop-shadow(0 2px 3px rgba(0,0,0,.55)); }
    70% { filter: drop-shadow(0 0 7px rgba(255,214,110,.95))
                  drop-shadow(0 0 14px rgba(77,163,255,.5)); }
    80% { filter: drop-shadow(0 0 4px rgba(255,214,110,.6)); }
}

/* Blue laser scan beam */
.gg-beam {
    position: absolute; top: 0; bottom: 0; left: -3%; z-index: 5;
    width: 3px;
    background: linear-gradient(180deg,
        rgba(77,163,255,0) 0%,
        rgba(77,163,255,.95) 18%,
        rgba(180,220,255,1) 50%,
        rgba(77,163,255,.95) 82%,
        rgba(77,163,255,0) 100%);
    box-shadow: 0 0 14px 3px rgba(77,163,255,.75), 0 0 42px 12px rgba(77,163,255,.28);
    animation: gg-sweep 4s cubic-bezier(.55,0,.45,1) infinite;
    will-change: transform;
}
.gg-beam::before {
    content: "";
    position: absolute; top: 0; bottom: 0; left: -26px; width: 26px;
    background: linear-gradient(90deg, rgba(77,163,255,0) 0%, rgba(77,163,255,.22) 100%);
}
.gg-beam::after {
    content: "";
    position: absolute; top: 0; bottom: 0; left: 3px; width: 26px;
    background: linear-gradient(90deg, rgba(77,163,255,.22) 0%, rgba(77,163,255,0) 100%);
}
@keyframes gg-sweep {
    0%   { transform: translateX(0); }
    50%  { transform: translateX(calc(65vw - 40px)); }
    100% { transform: translateX(0); }
}

/* Micro-particles at the scan line */
.gg-spark {
    position: absolute; bottom: 70px; z-index: 4;
    width: 2px; height: 2px; border-radius: 50%;
    background: #FFD980;
    opacity: 0;
    animation: gg-spark 2.8s ease-out infinite;
}
@keyframes gg-spark {
    0%, 60% { opacity: 0; transform: translate(0,0) scale(.6); }
    68%     { opacity: 1; transform: translate(0,-6px) scale(1); }
    100%    { opacity: 0; transform: translate(6px,-22px) scale(.3); }
}

/* ════════════════════════════════════════════════════════════════
   CIRCULAR PROGRESS  — the only progress UI
   ════════════════════════════════════════════════════════════════ */
.gg-ring-panel {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 26px;
    margin-top: 20px;
    padding: 20px 24px;
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 18px;
    box-shadow: 0 10px 26px -18px rgba(92, 61, 30, .35);
    animation: gg-fade-in .4s ease both;
}
.gg-ring { position: relative; width: 132px; height: 132px; flex-shrink: 0; }
.gg-ring svg { display: block; transform: rotate(-90deg); }
.gg-ring-track { stroke: #EFE7D5; }
.gg-ring-fill {
    stroke: url(#gg-ring-grad);
    stroke-linecap: round;
    transition: stroke-dashoffset .45s cubic-bezier(.2,.8,.2,1);
    filter: drop-shadow(0 0 5px rgba(199,146,34,.45));
}
.gg-ring-core {
    position: absolute; inset: 13px;
    background: #FFFFFF;
    border-radius: 50%;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    box-shadow: inset 0 0 0 1px rgba(231,211,164,.55);
}
.gg-ring-pct {
    font-family: 'Fraunces', serif;
    font-weight: 700;
    font-size: 29px;
    line-height: 1;
    color: var(--brown);
    letter-spacing: -.5px;
}
.gg-ring-unit { font-size: 15px; color: var(--gold); }
.gg-ring-cap {
    margin-top: 5px;
    font-size: 8.5px; font-weight: 600;
    letter-spacing: 1.3px; text-transform: uppercase;
    color: var(--muted);
}
.gg-ring-meta { min-width: 0; }
.gg-ring-status {
    font-size: 13.5px; font-weight: 600;
    color: var(--brown);
    margin-bottom: 5px;
}
.gg-ring-file {
    font-size: 11.5px;
    color: var(--muted);
    word-break: break-all;
    line-height: 1.5;
}
.gg-ring-count { font-size: 11.5px; color: var(--gold); font-weight: 600; margin-top: 5px; }

/* ════════════════════════════════════════════════════════════════
   RESULT CARDS  — Total Grains / Durum / Potia only
   ════════════════════════════════════════════════════════════════ */
@keyframes gg-fade-in {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
}
.gg-results { animation: gg-fade-in .6s ease both; }
.gg-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 16px;
}
.gg-card {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 24px 18px;
    text-align: center;
    box-shadow: 0 6px 18px -12px rgba(92,61,30,.30);
    transition: transform .22s cubic-bezier(.2,.8,.2,1), box-shadow .22s ease;
}
.gg-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 16px 30px -14px rgba(92,61,30,.36);
}
.gg-card-icon {
    display: flex; align-items: center; justify-content: center;
    width: 42px; height: 42px;
    margin: 0 auto 12px auto;
    border-radius: 12px;
    background: var(--beige);
    border: 1px solid var(--border);
}
.gg-card-value {
    font-family: 'Fraunces', serif;
    font-weight: 700;
    font-size: 31px;
    line-height: 1;
    color: var(--brown);
}
.gg-card-label {
    margin-top: 9px;
    font-size: 11px; font-weight: 600;
    letter-spacing: 1.1px; text-transform: uppercase;
    color: var(--muted);
}
.gg-card-sub { margin-top: 5px; font-size: 11.5px; font-weight: 600; color: var(--gold); }
.gg-card.acc-gold  .gg-card-icon  { background: #FDF3DC; border-color: var(--gold); }
.gg-card.acc-amber .gg-card-icon  { background: #FBF1E9; border-color: #E0B4A5; }
.gg-card.acc-amber .gg-card-value { color: #A6532F; }
.gg-card.acc-amber .gg-card-sub   { color: #A6532F; }

.gg-save {
    display: flex; align-items: center; gap: 9px;
    background: var(--beige);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px 18px;
    margin-top: 18px;
    font-size: 12.5px;
    color: var(--brown);
}

[data-testid="stAlert"] { border-radius: 12px; }

/* ---------- FORCE STABLE FIXED FLAT HEIGHT FOR FILE UPLOADER COMPONENT ---------- */
.stFileUploader,
.stFileUploader > div,
div[data-testid="stFileUploader"] {
    max-height: 90px !important;
    height: 90px !important;
    overflow: hidden !important;
}

/* ---------- ABSOLUTE REMOVAL FORCE FOR INTERNAL FILE LIST ROWS ---------- */
div[data-testid="stFileUploaderFileList"],
div[data-testid="stFileUploaderFilesContainer"],
div[data-testid="stFileUploader"] + div,
.stFileUploader > div:nth-child(2),
.stFileUploader > div:nth-child(3),
ul[data-testid="stUploadedFilesList"],
.stFileUploader files {
    display: none !important;
    height: 0px !important;
    max-height: 0px !important;
    overflow: hidden !important;
    visibility: hidden !important;
    opacity: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
}

/* ---------- Golden themed Progress Bar Custom overrides ---------- */
div[data-testid="stProgress"] > div > div > div > div {
    background-color: var(--gold) !important;
}

/* ---------- Responsive ---------- */
@media (max-width: 1000px) {
    .gg-chamber { height: 230px; }
    @keyframes gg-ride {
        from { transform: translateX(0); }
        to   { transform: translateX(calc(92vw + 120px)); }
    }
    @keyframes gg-sweep {
        0%   { transform: translateX(0); }
        50%  { transform: translateX(calc(92vw - 40px)); }
        100% { transform: translateX(0); }
    }
    .gg-ring-panel { flex-direction: column; text-align: center; }
    .gg-title { font-size: 29px; }
}
@media (max-width: 640px) {
    .gg-grid { grid-template-columns: 1fr; }
    .gg-title { font-size: 25px; }
}
</style>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# INTERNAL PIPELINE PARAMETERS  ── prediction logic unchanged
# ════════════════════════════════════════════════════════════════
IMG_SIZE = 224
DURUM_CLASSES = ["durum", "normal"]
POTIA_CLASSES = ["potia", "non_potia"]

T_DURUM = 0.50
T_POTIA = 0.50
MARGIN_LIMIT = 0.10

VIEW_A_MARKER = "cropped_bottom_top"  # secondary view marker in filenames

# Batch size for grain-patch inference. Purely a throughput knob — the model
# is evaluated per-patch identically whether patches arrive alone or batched.
INFER_BATCH = 64

# ════════════════════════════════════════════════════════════════
# MODEL WEIGHTS — shipped inside the repo (checked into GitHub), loaded
# straight from local disk. No downloading, no external hosting.
#
# Expected repository layout (paths are relative to this app.py file):
#   ./best_L.pt
#   ./models_durum/best_model.pth
#   ./models_potia/best_model.pth
# ════════════════════════════════════════════════════════════════
APP_DIR = Path(__file__).resolve().parent

YOLO_WEIGHTS_PATH = APP_DIR / "best_L.pt"
TRANSLUCENT_WEIGHTS_PATH = APP_DIR / "models_durum" / "best_model.pth"
NORMAL_WEIGHTS_PATH = APP_DIR / "models_potia" / "best_model.pth"


def ensure_local_weights_exist():
    """Fail fast with a clear message if any weights file is missing from
    the repo checkout (e.g. Git LFS pointer not pulled, wrong branch, or
    file simply not committed)."""
    required = {
        "YOLO detector (best_L.pt)": YOLO_WEIGHTS_PATH,
        "Durum expert (models_durum/best_model.pth)": TRANSLUCENT_WEIGHTS_PATH,
        "Potia expert (models_potia/best_model.pth)": NORMAL_WEIGHTS_PATH,
    }
    missing = [f"{label} -> expected at {path}" for label, path in required.items() if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "The following model weight file(s) were not found in the repository checkout:\n"
            + "\n".join(missing)
            + "\n\nMake sure these files are committed to the GitHub repo at exactly these "
              "paths (relative to app.py), and that Git LFS objects have been pulled if the "
              "files are tracked with Git LFS."
        )


@st.cache_resource
def load_detector(weights_path):
    """Cached: the YOLO detector is constructed once per process."""
    return YOLO(str(weights_path))


@st.cache_resource
def load_expert_classifier(weights_path, device):
    """Cached: each ResNet50 expert is constructed and moved to device once."""
    model = models.resnet50(weights=None)
    in_features = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Linear(in_features, 512),
        nn.BatchNorm1d(512),
        nn.ReLU(inplace=True),
        nn.Dropout(p=0.4),
        nn.Linear(512, 128),
        nn.BatchNorm1d(128),
        nn.ReLU(inplace=True),
        nn.Dropout(p=0.3),
        nn.Linear(128, 2)
    )
    model.load_state_dict(torch.load(str(weights_path), map_location=device))
    model.to(device)
    model.eval()
    return model


@st.cache_resource
def get_device():
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


val_transform = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


# ════════════════════════════════════════════════════════════════
# UI COMPONENT BUILDERS & AUXILIARY FUNCTIONS
# ════════════════════════════════════════════════════════════════
def _pct(part, whole):
    return f"{(part / whole) * 100:.2f}%" if whole > 0 else "0.00%"


def _kernel_svg(w, h, rot, uid):
    """Realistic wheat kernel: golden body, brown outline, crease, brush, highlight."""
    return f"""
<svg width="{w}" height="{h}" viewBox="0 0 30 44" fill="none"
     xmlns="http://www.w3.org/2000/svg" style="transform: rotate({rot}deg);">
  <defs>
    <linearGradient id="gk{uid}" x1="6" y1="2" x2="26" y2="42" gradientUnits="userSpaceOnUse">
      <stop offset="0"   stop-color="#F2C566"/>
      <stop offset=".45" stop-color="#D9A23A"/>
      <stop offset="1"   stop-color="#A97A22"/>
    </linearGradient>
  </defs>
  <path class="gg-body"
        d="M15 1.5c6.4 0 12 7.6 12 18.5 0 12.4-5.1 22.5-12 22.5S3 32.4 3 20C3 9.1 8.6 1.5 15 1.5Z"
        fill="url(#gk{uid})" stroke="#6E4C16" stroke-width="1.4"/>
  <path d="M15 5.5c-1.6 5.4-1.6 25.4 0 33" stroke="#7C5719" stroke-width="1.5"
        stroke-linecap="round" opacity=".8"/>
  <path d="M12.6 3.2 11 .8M15 2.6V0M17.4 3.2 19 .8" stroke="#6E4C16"
        stroke-width="1.1" stroke-linecap="round" opacity=".75"/>
  <ellipse cx="10.2" cy="15" rx="2.3" ry="6.4" fill="#FFE7AE" opacity=".38"
           transform="rotate(-12 10.2 15)"/>
</svg>"""


def _grain_lane():
    """Varied size, rotation, phase, height and speed for a natural stream."""
    spec = [
        (17, 25, -14, 0.0, 2, 6.0),
        (21, 31,   9, 0.8, 0, 6.4),
        (14, 21,  26, 1.5, 6, 5.7),
        (19, 28,  -7, 2.2, 1, 6.2),
        (23, 34,  17, 3.0, 0, 6.6),
        (15, 23, -22, 3.7, 5, 5.9),
        (20, 30,   4, 4.5, 2, 6.3),
        (16, 24, -31, 5.2, 4, 6.0),
    ]
    return "".join(
        f'<div class="gg-kernel" style="bottom:{bottom}px; '
        f'animation-delay:-{delay}s; animation-duration:{dur}s;">'
        f'{_kernel_svg(w, h, rot, i)}</div>'
        for i, (w, h, rot, delay, bottom, dur) in enumerate(spec)
    )


def _sparks():
    spec = [(10, 0.05), (32, 0.30), (55, 0.55), (78, 0.80), (92, 1.05)]
    return "".join(
        f'<span class="gg-spark" style="left:{left}%; animation-delay:-{delay}s;"></span>'
        for left, delay in spec
    )


def chamber_html(state="scanning"):
    """state: idle | scanning | done — conveyor animation preserved throughout."""
    if state == "idle":
        return f"""
<div class="gg-chamber gg-idle">
  <div class="gg-cap-top">Inspection Chamber &middot; Standby</div>
  <div class="gg-belt"></div>
  <div class="gg-lane">{_grain_lane()}</div>
  <div class="gg-cap-bottom">Select a sample folder to begin</div>
</div>"""
    if state == "done":
        return f"""
<div class="gg-chamber gg-done">
  <div class="gg-cap-top" style="color:#8FD69C;">Inspection Complete</div>
  <div class="gg-belt"></div>
  <div class="gg-lane">{_grain_lane()}</div>
  <div class="gg-cap-bottom" style="color:#8FD69C;">
    All samples analyzed &middot; Reports generated
  </div>
</div>"""
    return f"""
<div class="gg-chamber">
  <div class="gg-cap-top">Scanning Grain Samples<span class="gg-dots"><span>.</span><span>.</span><span>.</span></span></div>
  <div class="gg-belt"></div>
  <div class="gg-lane">{_grain_lane()}</div>
  {_sparks()}
  <div class="gg-beam"></div>
  <div class="gg-cap-bottom">Analyzing........</div>
</div>"""


RING_R = 56
RING_C = 2 * 3.141592653589793 * RING_R


def ring_html(pct, status="Analyzing", filename="", count=""):
    """Single circular progress indicator — golden ring, white core, centered %."""
    offset = RING_C - (RING_C * pct / 100.0)
    file_line = f'<div class="gg-ring-file">{filename}</div>' if filename else ""
    count_line = f'<div class="gg-ring-count">{count}</div>' if count else ""
    return f"""
<div class="gg-ring-panel">
  <div class="gg-ring">
    <svg width="132" height="132" viewBox="0 0 132 132">
      <defs>
        <linearGradient id="gg-ring-grad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%"   stop-color="#E0AE45"/>
          <stop offset="55%"  stop-color="#C79222"/>
          <stop offset="100%" stop-color="#A5761A"/>
        </linearGradient>
      </defs>
      <circle class="gg-ring-track" cx="66" cy="66" r="{RING_R}"
              fill="none" stroke-width="11"/>
      <circle class="gg-ring-fill"  cx="66" cy="66" r="{RING_R}"
              fill="none" stroke-width="11"
              stroke-dasharray="{RING_C:.2f}"
              stroke-dashoffset="{offset:.2f}"/>
    </svg>
    <div class="gg-ring-core">
      <div class="gg-ring-pct">{pct}<span class="gg-ring-unit">%</span></div>
      <div class="gg-ring-cap">Complete</div>
    </div>
  </div>
  <div class="gg-ring-meta">
    <div class="gg-ring-status">{status}</div>
    {file_line}
    {count_line}
  </div>
</div>"""


ICON_GRAIN = """<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#C79222"
 stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
 <path d="M12 22V9"/><path d="M12 9c0-3 2-5 5-5 0 3-2 5-5 5Z"/>
 <path d="M12 9c0-3-2-5-5-5 0 3 2 5 5 5Z"/><path d="M12 16c0-3 2-5 5-5 0 3-2 5-5 5Z"/>
 <path d="M12 16c0-3-2-5-5-5 0 3 2 5 5 5Z"/></svg>"""

ICON_DURUM = """<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#C79222"
 stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
 <path d="M12 2 4 6v6c0 5 3.4 9.4 8 10 4.6-.6 8-5 8-10V6l-8-4Z"/><path d="m9 12 2 2 4-4"/></svg>"""

ICON_POTIA = """<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#A6532F"
 stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
 <path d="M10.3 3.6 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.6a2 2 0 0 0-3.4 0Z"/>
 <path d="M12 9v4"/><path d="M12 17h.01"/></svg>"""

ICON_PIN = """<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#C79222"
 stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
 <path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>"""

ICON_SAVE = """<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#C79222"
 stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
 <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2Z"/>
 <path d="M17 21v-8H7v8"/><path d="M7 3v5h8"/></svg>"""


def stat_card(icon, value, label, sub="", accent=""):
    sub_html = f'<div class="gg-card-sub">{sub}</div>' if sub else ""
    return f"""
<div class="gg-card {accent}">
  <div class="gg-card-icon">{icon}</div>
  <div class="gg-card-value">{value}</div>
  <div class="gg-card-label">{label}</div>
  {sub_html}
</div>"""


# ════════════════════════════════════════════════════════════════
# PERFORMANCE HELPERS
#   - st.session_state NEVER holds large bytes objects; only small
#     file-path strings. Bytes are read from disk on demand and
#     cached (keyed on path + size + mtime) so repeated reads of the
#     same unchanged file cost nothing.
#   - st.fragment (with a safe no-op fallback for older Streamlit
#     versions) scopes reruns to just the download/preview widgets,
#     so switching the preview dropdown no longer reruns the whole app.
# ════════════════════════════════════════════════════════════════
def _no_op_fragment(func=None, **_kwargs):
    if func is None:
        def _decorator(f):
            return f
        return _decorator
    return func


_fragment = getattr(st, "fragment", None) or getattr(st, "experimental_fragment", None) or _no_op_fragment


@st.cache_data(show_spinner=False)
def _load_bytes_cached(path_str, _file_size, _file_mtime):
    with open(path_str, "rb") as f:
        return f.read()


def _cached_file_bytes(path_str):
    """Read a file's bytes, cached until that exact file (by size+mtime)
    changes. Keeps repeated widget reruns (e.g. switching the preview
    dropdown) from re-reading/re-registering large files unnecessarily."""
    p = Path(path_str)
    stat = p.stat()
    return _load_bytes_cached(str(p), stat.st_size, stat.st_mtime)


def render_results_panel(r):
    """Renders the post-analysis results (cards, download button, sample
    preview). Called directly once processing finishes (no st.rerun()
    needed), and again on any later natural rerun while phase=='complete'."""
    chamber_slot.markdown(chamber_html("done"), unsafe_allow_html=True)
    ring_slot.empty()

    cards = "".join([
        stat_card(ICON_GRAIN, f"{r['total']:,}", "Total Grains", "Inspected", "acc-gold"),
        stat_card(ICON_DURUM, f"{r['durum']:,}", "Durum", _pct(r['durum'], r['total']), "acc-gold"),
        stat_card(ICON_POTIA, f"{r['potia']:,}", "Potia", _pct(r['potia'], r['total']), "acc-amber"),
    ])
    with results_slot:
        st.markdown(f"""
<div class="gg-results">
  <div class="gg-spacer-xl"></div>
  <div class="gg-section">Batch Results Summary</div>
  <div class="gg-grid">{cards}</div>
  <div class="gg-save">{ICON_SAVE}
    <span>Annotated images and PDF reports are ready below.</span>
  </div>
</div>
""", unsafe_allow_html=True)
        st.markdown('<div class="gg-spacer-sm"></div>', unsafe_allow_html=True)

        @_fragment
        def _download_and_preview_fragment():
            zip_path = r.get('zip_path')
            if zip_path and Path(zip_path).exists():
                st.download_button(
                    label="⬇️  Download Full Results (.zip)",
                    data=_cached_file_bytes(zip_path),
                    file_name=f"{r['set_name']}_results.zip",
                    mime="application/zip",
                    width='stretch',
                )

            if r.get('sample_previews'):
                st.markdown('<div class="gg-spacer-xl"></div>', unsafe_allow_html=True)
                st.markdown('<div class="gg-section">Sample Previews</div>', unsafe_allow_html=True)

                preview_names = [sp['name'] for sp in r['sample_previews']]
                selected_name = st.selectbox(
                    "Choose a sample to preview",
                    options=preview_names,
                    key="preview_selector",
                )
                selected_preview = next(sp for sp in r['sample_previews'] if sp['name'] == selected_name)

                prev_c1, prev_c2 = st.columns(2)
                with prev_c1:
                    st.image(_cached_file_bytes(selected_preview['input_path']),
                             caption="Input (Normal View)", width='stretch')
                with prev_c2:
                    st.image(_cached_file_bytes(selected_preview['output_path']),
                             caption="Annotated Output", width='stretch')

        _download_and_preview_fragment()


# ════════════════════════════════════════════════════════════════
# DATA EXTRACTION & PDF BUILDERS  ── unchanged
# ════════════════════════════════════════════════════════════════
def _shrink_for_preview(src_img, max_width=640):
    """Downscale a copy for on-screen display only; the saved/zipped output
    files remain full resolution."""
    h, w = src_img.shape[:2]
    if w > max_width:
        scale = max_width / float(w)
        src_img = cv2.resize(src_img, (max_width, int(h * scale)), interpolation=cv2.INTER_AREA)
    return src_img


def extract_grain_patch(original_img, x, y, w, h, size=224, pad_ratio=0.02):
    img_h, img_w = original_img.shape[:2]
    pad = int(max(w, h) * pad_ratio)
    x1, y1 = max(0, x - pad), max(0, y - pad)
    x2, y2 = min(img_w, x + w + pad), min(img_h, y + h + pad)
    crop = original_img[y1:y2, x1:x2]
    if crop.size == 0:
        return None
    ch, cw = crop.shape[:2]
    scale = size / max(ch, cw)
    new_h, new_w = max(1, int(ch * scale)), max(1, int(cw * scale))
    crop_resized = cv2.resize(crop, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
    canvas = np.full((size, size, 3), 0, dtype=np.uint8)
    y_off, x_off = (size - new_h) // 2, (size - new_w) // 2
    canvas[y_off:y_off + new_h, x_off:x_off + new_w] = crop_resized
    return canvas


def generate_pdf_report(pdf_path, image_path, sample_name, total, durum, potia, others):
    doc = SimpleDocTemplate(str(pdf_path), pagesize=letter, leftMargin=36, rightMargin=36,
                            topMargin=36, bottomMargin=36)
    story = []
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=20, leading=24,
                                 textColor=colors.HexColor('#5C3D1E'), spaceAfter=15)
    meta_style = ParagraphStyle('MetaStyle', parent=styles['Normal'], fontSize=10, leading=14,
                                textColor=colors.HexColor('#8C7A5C'), spaceAfter=20)

    data = [
        [Paragraph('<b>Metric</b>', styles['Normal']), Paragraph('<b>Count</b>', styles['Normal']),
         Paragraph('<b>Share</b>', styles['Normal'])],
        ['Total Grains Inspected', str(total), '100.00%'],
        ['Durum Grains (D)', str(durum), _pct(durum, total)],
        ['Potia Grains (P)', str(potia), _pct(potia, total)],
        ['Others / Foreign Objects (O)', str(others), _pct(others, total)],
    ]
    metrics_table = Table(data, colWidths=[200, 120, 160])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F8F3E7')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E7D3A4')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FDF8EC')]),
        ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(Paragraph("Sample Quality Report", title_style))
    story.append(Paragraph(f"<b>Sample ID:</b> {sample_name}", meta_style))
    story.append(metrics_table)
    story.append(Spacer(1, 20))
    story.append(RLImage(str(image_path), width=540, height=420, kind='proportional'))
    doc.build(story)


def generate_overall_final_report(pdf_path, folder_name, batch_stats):
    doc = SimpleDocTemplate(str(pdf_path), pagesize=letter, leftMargin=36, rightMargin=36,
                            topMargin=36, bottomMargin=36)
    story = []
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('MTitle', parent=styles['Heading1'], fontSize=22, leading=26,
                                 textColor=colors.HexColor('#5C3D1E'), spaceAfter=15)
    section_style = ParagraphStyle('MSection', parent=styles['Heading2'], fontSize=13, leading=17,
                                   textColor=colors.HexColor('#C79222'), spaceBefore=18, spaceAfter=10)
    header_breakdown_style = ParagraphStyle('HeaderBreakdown', parent=styles['Normal'],
                                            fontName='Helvetica-Bold', fontSize=9,
                                            textColor=colors.HexColor('#5C3D1E'))

    total_g = sum(s['total'] for s in batch_stats)
    total_d = sum(s['durum'] for s in batch_stats)
    total_p = sum(s['potia'] for s in batch_stats)
    total_o = sum(s['others'] for s in batch_stats)

    summary_data = [
        [Paragraph('<b>Metric</b>', styles['Normal']), Paragraph('<b>Total Count</b>', styles['Normal']),
         Paragraph('<b>Overall Share</b>', styles['Normal'])],
        ['Total Grains Evaluated', str(total_g), '100.00%'],
        ['Total Durum Grains (D)', str(total_d), _pct(total_d, total_g)],
        ['Total Potia Grains (P)', str(total_p), _pct(total_p, total_g)],
        ['Total Others / Foreign Objects (O)', str(total_o), _pct(total_o, total_g)],
    ]
    t1 = Table(summary_data, colWidths=[240, 110, 130])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F8F3E7')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E7D3A4')),
    ]))
    story.append(Paragraph("Batch Quality Summary Report", title_style))
    story.append(Paragraph(f"<b>Folder:</b> {folder_name}", styles['Normal']))
    story.append(Spacer(1, 15))
    story.append(Paragraph("1. Overall Summary", section_style))
    story.append(t1)

    story.append(Paragraph("2. Sample-Wise Breakdown", section_style))
    breakdown_data = [[
        Paragraph('<b>Sample</b>', header_breakdown_style),
        Paragraph('<b>Total</b>', header_breakdown_style),
        Paragraph('<b>Durum</b>', header_breakdown_style),
        Paragraph('<b>Potia</b>', header_breakdown_style),
        Paragraph('<b>Others</b>', header_breakdown_style)
    ]]
    for s in batch_stats:
        breakdown_data.append([Paragraph(s['sample_name'], styles['Normal']), str(s['total']),
                               str(s['durum']), str(s['potia']), str(s['others'])])
    t2 = Table(breakdown_data, colWidths=[240, 60, 60, 60, 60])
    t2.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E7D3A4'))]))
    story.append(t2)
    doc.build(story)


# ════════════════════════════════════════════════════════════════
# SESSION STATE
# ════════════════════════════════════════════════════════════════
if 'set_name' not in st.session_state:
    st.session_state.set_name = ""
if 'uploaded_files' not in st.session_state:
    st.session_state.uploaded_files = []
if '_last_raw_signature' not in st.session_state:
    st.session_state._last_raw_signature = None
if 'phase' not in st.session_state:
    st.session_state.phase = "idle"        # idle | running | complete
if 'results' not in st.session_state:
    st.session_state.results = None


def reset_interface():
    """Next Analysis — Completely purges the interface cache and widget stream tracking metrics."""
    st.session_state.set_name = ""
    st.session_state.uploaded_files = []
    st.session_state.phase = "idle"
    st.session_state.results = None
    st.session_state._last_raw_signature = None
    
    # Securely remove files from internal Streamlit memory widgets
    if "uploader_key" in st.session_state:
        st.session_state.uploader_key += 1
    else:
        st.session_state.uploader_key = 1


# Initialize static component generation index tracking
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0

# ════════════════════════════════════════════════════════════════
# HEADER
# ════════════════════════════════════════════════════════════════
st.markdown(
    '<div class="gg-title">GrainVision AI Studio</div>'
    '<div class="gg-subtitle">Sorting &nbsp;&middot;&nbsp; Inspection &nbsp;&middot;&nbsp; Reporting</div>'
    '<div class="gg-spacer-xl"></div>',
    unsafe_allow_html=True
)

# ════════════════════════════════════════════════════════════════
# TWO-COLUMN LAYOUT — 35% controls | 65% inspection
# ════════════════════════════════════════════════════════════════
left_col, right_col = st.columns([35, 65], gap="large")

# ---------------- LEFT: controls ----------------
with left_col:
    running = st.session_state.phase == "running"
    complete = st.session_state.phase == "complete"

    # 1. Input field for entering set name
    st.session_state.set_name = st.text_input(
        "📝 Enter Batch / Set Name",
        value=st.session_state.set_name,
        placeholder="e.g. GrainSet_Batch_A",
        disabled=running or complete
    ).strip()

    # 2. Upload images inside a strict container
    uploaded_raw = st.file_uploader(
        "📷 Upload Grain Images",
        type=["jpg"],
        accept_multiple_files=True,
        disabled=running or complete,
        key=f"grain_uploader_{st.session_state.uploader_key}"
    )
    
    # Linear Golden Progress Tracking Logic
    if uploaded_raw:
        # Only keep files whose name starts with the required prefix; anything
        # else selected in the file dialog is silently excluded from the batch.
        filtered_files = [f for f in uploaded_raw if f.name.startswith("cropped_bottom_")]
        skipped_files = [f for f in uploaded_raw if not f.name.startswith("cropped_bottom_")]

        # Check if a genuinely new selection was made (compare raw filenames,
        # since the filtered count can legitimately differ from the raw count)
        raw_signature = tuple(sorted(f.name for f in uploaded_raw))
        if raw_signature != st.session_state._last_raw_signature:
            progress_bar = st.progress(0)
            for i in range(1, 101, 10):
                time.sleep(0.03)
                progress_bar.progress(i)
            progress_bar.empty()
            st.session_state.uploaded_files = filtered_files
            st.session_state._last_raw_signature = raw_signature

        # Linear tracking sequence complete message token
        st.markdown("<p style='color: #4CAF50; font-weight: 600; font-size: 14px; margin-top: 4px;'>✅ Uploading complete</p>", unsafe_allow_html=True)

        st.caption(
            f"Selected: {len(uploaded_raw)}  •  "
            f"Accepted for analysis: {len(filtered_files)}  •  "
            f"Rejected: {len(skipped_files)}"
        )

        if skipped_files:
            with st.expander(f"⚠️ {len(skipped_files)} file(s) rejected — name must start with 'cropped_bottom_'"):
                for f in skipped_files:
                    st.write(f"❌ {f.name}")
    else:
        st.session_state.uploaded_files = []
        st.session_state._last_raw_signature = None

    valid_files_ready = bool(st.session_state.set_name and st.session_state.uploaded_files)

    # Path chip displays queue setup statistics details
    if valid_files_ready:
        st.markdown(
            f'<div class="gg-path">{ICON_PIN}'
            f'<span><span class="gg-path-cap">Batch Target: {st.session_state.set_name}</span>'
            f'{len(st.session_state.uploaded_files)} files staged in queue</span></div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown('<div class="gg-spacer-md"></div>', unsafe_allow_html=True)

    if complete:
        next_clicked = st.button("↻  Next Analysis", type="primary", width='stretch')
        start_pipeline = False
        if next_clicked:
            reset_interface()
            st.rerun()
    else:
        # 3. Process execution configuration button triggers action sequence
        start_pipeline = st.button(
            "🚀  Start Scanning & Analysis",
            type="primary",
            width='stretch',
            disabled=not valid_files_ready,
        )

    st.markdown('<div class="gg-spacer-md"></div></div>', unsafe_allow_html=True)

# ---------------- RIGHT: chamber + circular progress ----------------
with right_col:
    chamber_slot = st.empty()
    ring_slot = st.empty()

# ---------------- Results region (full width, below) ----------------
results_slot = st.container()

if start_pipeline:
    st.session_state.phase = "running"


# ════════════════════════════════════════════════════════════════
# RENDER: idle / complete states
# ════════════════════════════════════════════════════════════════
if st.session_state.phase == "idle":
    chamber_slot.markdown(chamber_html("idle"), unsafe_allow_html=True)

elif st.session_state.phase == "complete" and st.session_state.results:
    render_results_panel(st.session_state.results)


# ════════════════════════════════════════════════════════════════
# MAIN EVALUATION ROUTINE  ── prediction logic reading from buffers
# ════════════════════════════════════════════════════════════════
if st.session_state.phase == "running":
    set_name = st.session_state.set_name

    downloads_path = Path.home() / "Downloads"
    output_parent_dir = downloads_path / set_name
    output_dir = output_parent_dir / "output"
    report_dir = output_parent_dir / "report"

    valid_exts = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}

    chamber_slot.markdown(chamber_html("scanning"), unsafe_allow_html=True)
    ring_slot.markdown(ring_html(0, "Initializing", "Loading models"), unsafe_allow_html=True)

    # Filter files array based on name prefixes directly out of the memory buffer array
    all_eligible_files = sorted([
        f for f in st.session_state.uploaded_files
        if Path(f.name).suffix.lower() in valid_exts and f.name.startswith("cropped_bottom_")
    ], key=lambda x: x.name)

    view_normal_files = sorted([f for f in all_eligible_files if VIEW_A_MARKER not in f.name], key=lambda x: x.name)
    view_translucent_files = sorted([f for f in all_eligible_files if VIEW_A_MARKER in f.name], key=lambda x: x.name)

    n_normal = len(view_normal_files)
    n_translucent = len(view_translucent_files)

    # ---------------- Validation ----------------
    validation_error = None
    if n_normal == 0 and n_translucent == 0:
        validation_error = ("No valid grain images were found in this upload batch. "
                            "Please upload files whose filenames start with 'cropped_bottom_'.")
    elif n_normal == 0:
        validation_error = ("This batch only contains images from the light-through view. "
                            "Please add the matching normal-view images for every sample before scanning.")
    elif n_translucent == 0:
        validation_error = ("This batch only contains images from the normal view. "
                            "Please add the matching light-through view images for every sample before scanning.")
    elif n_normal != n_translucent:
        validation_error = (
            f"The two views don't match up: {n_normal} normal-view image(s) vs "
            f"{n_translucent} light-through view image(s). Every sample needs one image from each "
            f"view — please check for missing or extra files and try again."
        )

    if validation_error:
        st.session_state.phase = "idle"
        chamber_slot.markdown(chamber_html("idle"), unsafe_allow_html=True)
        ring_slot.empty()
        with results_slot:
            st.markdown('<div class="gg-spacer-lg"></div>', unsafe_allow_html=True)
            st.error(f"❌ {validation_error}")
    else:
        paired_sets = list(zip(view_normal_files, view_translucent_files))
        half_count = len(paired_sets)

        output_dir.mkdir(parents=True, exist_ok=True)
        report_dir.mkdir(parents=True, exist_ok=True)

        device = get_device()

        try:
            ensure_local_weights_exist()
        except Exception as model_dl_error:
            st.session_state.phase = "idle"
            chamber_slot.markdown(chamber_html("idle"), unsafe_allow_html=True)
            ring_slot.empty()
            with results_slot:
                st.markdown('<div class="gg-spacer-lg"></div>', unsafe_allow_html=True)
                st.error(f"❌ Could not load model weights: {model_dl_error}")
            st.stop()

        picker_model = load_detector(YOLO_WEIGHTS_PATH)
        expert_translucent = load_expert_classifier(TRANSLUCENT_WEIGHTS_PATH, device)
        expert_normal = load_expert_classifier(NORMAL_WEIGHTS_PATH, device)

        # Previews are written as small compressed JPEGs on disk — only their
        # paths (tiny strings) ever go into st.session_state. The ZIP is
        # opened once here and written to incrementally as each sample
        # finishes, streaming straight to disk instead of being assembled
        # entirely in RAM in one blocking pass at the end.
        previews_dir = output_parent_dir / "_previews"
        previews_dir.mkdir(parents=True, exist_ok=True)
        run_id = time.strftime("%Y%m%d_%H%M%S")
        zip_path = output_parent_dir / f"{set_name}_results_{run_id}.zip"
        zip_writer = zipfile.ZipFile(zip_path, mode="w", compression=zipfile.ZIP_DEFLATED)

        global_total, global_durum, global_potia, global_others = 0, 0, 0, 0
        batch_stats_registry = []
        sample_previews = []

        for index, (normal_file, trans_file) in enumerate(paired_sets):
            pct_complete = int(((index + 1) / half_count) * 100)

            ring_slot.markdown(
                ring_html(
                    pct_complete,
                    status="Analyzing Sample",
                    filename=normal_file.name,
                    count=f"Sample {index + 1} of {half_count}",
                ),
                unsafe_allow_html=True
            )

            # Reset pointer to start of memory buffer to execute safe clean reads across reruns
            normal_file.seek(0)
            trans_file.seek(0)

            # Convert uploaded byte stream buffers straight into opencv arrays cleanly
            file_bytes_1 = np.asarray(bytearray(normal_file.read()), dtype=np.uint8)
            file_bytes_2 = np.asarray(bytearray(trans_file.read()), dtype=np.uint8)
            
            img_case1 = cv2.imdecode(file_bytes_1, cv2.IMREAD_COLOR)
            img_case2 = cv2.imdecode(file_bytes_2, cv2.IMREAD_COLOR)

            if img_case1 is None or img_case2 is None:
                continue
            display_img = img_case1.copy()

            results = picker_model(img_case1, conf=0.5, imgsz=1024, verbose=False, max_det=600)
            raw_boxes = []
            for result in results:
                if result.boxes is not None:
                    for box in result.boxes.xyxy.cpu().numpy():
                        raw_boxes.append(box)
            if len(raw_boxes) == 0:
                continue

            final_boxes = []
            for index_i, box_i in enumerate(raw_boxes):
                x1_i, y1_i, x2_i, y2_i = map(int, box_i)
                area_i = (x2_i - x1_i) * (y2_i - y1_i)
                is_parent_cluster_box = False
                for index_j, box_j in enumerate(raw_boxes):
                    if index_i == index_j:
                        continue
                    x1_j, y1_j, x2_j, y2_j = map(int, box_j)
                    area_j = (x2_j - x1_j) * (y2_j - y1_j)
                    inter_area = (max(0, min(x2_i, x2_j) - max(x1_i, x1_j)) *
                                  max(0, min(y2_i, y2_j) - max(y1_i, y1_j)))
                    if area_i > area_j * 1.25 and area_j > 0:
                        if (inter_area / area_j) > 0.85:
                            is_parent_cluster_box = True
                            break
                if not is_parent_cluster_box:
                    final_boxes.append([x1_i, y1_i, x2_i, y2_i])

            # ---- Streaming pipeline: extract -> infer -> decide -> draw,
            # one INFER_BATCH-sized chunk of grains at a time. This keeps peak
            # memory flat no matter how many grains are in a single image
            # (previously all patches for the whole image were built into one
            # big list before any inference ran, which could spike memory on
            # images with a large grain count). Batch size, model calls, and
            # thresholds are unchanged — same numeric results, just computed
            # in smaller pieces instead of all at once.
            durum_count, potia_count, others_count = 0, 0, 0

            for chunk_start in range(0, len(final_boxes), INFER_BATCH):
                chunk = final_boxes[chunk_start:chunk_start + INFER_BATCH]

                chunk_boxes = []
                chunk_trans_tensors = []
                chunk_norm_tensors = []

                for box in chunk:
                    x1, y1, x2, y2 = box
                    w, h = x2 - x1, y2 - y1

                    patch_translucent = extract_grain_patch(img_case2, x1, y1, w, h, size=IMG_SIZE)
                    patch_normal = extract_grain_patch(img_case1, x1, y1, w, h, size=IMG_SIZE)

                    if patch_translucent is None or patch_normal is None:
                        continue

                    chunk_trans_tensors.append(
                        val_transform(Image.fromarray(cv2.cvtColor(patch_translucent, cv2.COLOR_BGR2RGB)))
                    )
                    chunk_norm_tensors.append(
                        val_transform(Image.fromarray(cv2.cvtColor(patch_normal, cv2.COLOR_BGR2RGB)))
                    )
                    chunk_boxes.append(box)

                if not chunk_boxes:
                    continue

                with torch.inference_mode():
                    batch_trans = torch.stack(chunk_trans_tensors).to(device, non_blocking=True)
                    batch_norm = torch.stack(chunk_norm_tensors).to(device, non_blocking=True)

                    out_trans = expert_translucent(batch_trans)
                    out_norm = expert_normal(batch_norm)

                    p_durum_chunk = torch.softmax(out_trans, dim=1)[:, 0].cpu().numpy()
                    p_potia_chunk = torch.softmax(out_norm, dim=1)[:, 0].cpu().numpy()

                for i, box in enumerate(chunk_boxes):
                    x1, y1, x2, y2 = box
                    p_durum = float(p_durum_chunk[i])
                    p_potia = float(p_potia_chunk[i])

                    is_durum_valid = p_durum >= T_DURUM
                    is_potia_valid = p_potia >= T_POTIA

                    if is_durum_valid and not is_potia_valid:
                        final_class = "durum"
                    elif is_potia_valid and not is_durum_valid:
                        final_class = "potia"
                    elif is_durum_valid and is_potia_valid:
                        if (p_durum - p_potia) > MARGIN_LIMIT:
                            final_class = "durum"
                        elif (p_potia - p_durum) > MARGIN_LIMIT:
                            final_class = "potia"
                        else:
                            final_class = "potia"
                    else:
                        final_class = "others"

                    if final_class == "durum":
                        durum_count += 1
                        label_text = "D"
                        box_color = (0, 215, 255)
                    elif final_class == "potia":
                        potia_count += 1
                        label_text = "P"
                        box_color = (255, 255, 255)
                    else:
                        others_count += 1
                        label_text = "O"
                        box_color = (255, 100, 0)

                    cv2.rectangle(display_img, (x1, y1), (x2, y2), box_color, 2)
                    cv2.putText(display_img, label_text, (x1 + 4, y1 + 15), cv2.FONT_HERSHEY_SIMPLEX,
                                0.5, box_color, 2, lineType=cv2.LINE_AA)

                # Explicitly drop this chunk's tensors before moving to the next
                del chunk_trans_tensors, chunk_norm_tensors, batch_trans, batch_norm

            if durum_count == 0 and potia_count == 0 and others_count == 0:
                continue

            d_str, p_str, o_str = f"Durum={durum_count}", f"Potia={potia_count}", f"Others={others_count}"
            font = cv2.FONT_HERSHEY_SIMPLEX
            d_sz, _ = cv2.getTextSize(d_str, font, 2, 5)
            p_sz, _ = cv2.getTextSize(p_str, font, 2, 5)
            o_sz, _ = cv2.getTextSize(o_str, font, 2, 5)
            sp_sz, _ = cv2.getTextSize(" , ", font, 2, 5)

            total_banner_width = d_sz[0] + sp_sz[0] + p_sz[0] + sp_sz[0] + o_sz[0] + 40
            cv2.rectangle(display_img, (15, 15), (15 + total_banner_width, 95), (0, 0, 0), -1)

            x_ptr = 30
            cv2.putText(display_img, d_str, (x_ptr, 68), font, 2, (0, 215, 255), 5, lineType=cv2.LINE_AA)
            x_ptr += d_sz[0]
            cv2.putText(display_img, " , ", (x_ptr, 68), font, 2, (0, 215, 255), 5, lineType=cv2.LINE_AA)
            x_ptr += sp_sz[0]
            cv2.putText(display_img, p_str, (x_ptr, 68), font, 2, (255, 255, 255), 5, lineType=cv2.LINE_AA)
            x_ptr += p_sz[0]
            cv2.putText(display_img, " , ", (x_ptr, 68), font, 2, (255, 255, 255), 5, lineType=cv2.LINE_AA)
            x_ptr += sp_sz[0]
            cv2.putText(display_img, o_str, (x_ptr, 68), font, 2, (255, 100, 0), 5, lineType=cv2.LINE_AA)

            sample_stem = Path(normal_file.name).stem
            out_img_file = output_dir / f"{sample_stem}.jpg"
            out_pdf_file = report_dir / f"{sample_stem}.pdf"

            cv2.imwrite(str(out_img_file), display_img)
            set_total = durum_count + potia_count + others_count
            generate_pdf_report(out_pdf_file, out_img_file, sample_stem, set_total,
                                durum_count, potia_count, others_count)

            # Stream this sample's files straight into the ZIP now, instead of
            # re-reading the whole output folder in one big pass at the end.
            # This spreads the I/O across the loop (behind the visible
            # progress ring) rather than causing one long blocking freeze
            # right after the ring hits 100%.
            zip_writer.write(out_img_file, arcname=f"output/{out_img_file.name}")
            zip_writer.write(out_pdf_file, arcname=f"report/{out_pdf_file.name}")

            # Small on-screen preview copies (max 640px, quality 75) are saved
            # to disk here, not kept as bytes in memory. Only the file paths
            # (tiny strings) are stored in sample_previews / session_state.
            # The saved output file and the ZIP above remain full resolution —
            # this only affects the on-screen preview.
            preview_input = _shrink_for_preview(img_case1)
            preview_output = _shrink_for_preview(display_img)
            jpeg_params = [int(cv2.IMWRITE_JPEG_QUALITY), 75]

            preview_input_path = previews_dir / f"{sample_stem}_input.jpg"
            preview_output_path = previews_dir / f"{sample_stem}_output.jpg"
            cv2.imwrite(str(preview_input_path), preview_input, jpeg_params)
            cv2.imwrite(str(preview_output_path), preview_output, jpeg_params)

            sample_previews.append({
                'name': sample_stem,
                'input_path': str(preview_input_path),
                'output_path': str(preview_output_path),
            })

            global_total += set_total
            global_durum += durum_count
            global_potia += potia_count
            global_others += others_count

            batch_stats_registry.append({
                'sample_name': sample_stem, 'total': set_total, 'durum': durum_count,
                'potia': potia_count, 'others': others_count
            })

            # Free this sample's large arrays before moving to the next pair
            del img_case1, img_case2, display_img, preview_input, preview_output
            del file_bytes_1, file_bytes_2, raw_boxes, final_boxes
            gc.collect()

        ring_slot.markdown(
            ring_html(100, "Preparing Report", "", f"{half_count} of {half_count} samples"),
            unsafe_allow_html=True
        )

        if len(batch_stats_registry) > 0:
            master_report_path = output_parent_dir / f"{set_name}_overall_final_report.pdf"
            generate_overall_final_report(master_report_path, set_name, batch_stats_registry)
            zip_writer.write(master_report_path, arcname=master_report_path.name)

        # Close the incrementally-written ZIP — its contents (per-sample
        # output images, per-sample PDFs, overall report) were streamed in
        # during the loop above, so there's no separate end-of-run pass
        # re-reading the whole output folder, and no giant in-RAM bytes blob.
        zip_writer.close()
        gc.collect()

        st.session_state.results = {
            'set_name': set_name,
            'total': global_total,
            'durum': global_durum,
            'potia': global_potia,
            'others': global_others,
            'zip_path': str(zip_path),          # small string, not bytes
            'sample_previews': sample_previews,  # list of small path strings
        }
        st.session_state.phase = "complete"
        gc.collect()
        st.toast("Analysis complete — download your results below", icon="💾")
        # Render immediately instead of calling st.rerun(): this avoids a
        # full top-to-bottom script re-execution (re-injecting the entire
        # CSS block, rebuilding every helper, etc.) at the exact moment
        # memory is already at its peak for this run.
        render_results_panel(st.session_state.results)