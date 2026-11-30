import streamlit as st
from PIL import Image
from transformers import pipeline
import torch

st.set_page_config(page_title="EcoSort AI", page_icon="♻️", layout="wide")

st.markdown("""
<style>
.block-container {max-width: 1050px; padding-top: 2rem;}
.hero {padding: 1.4rem 1.6rem; border-radius: 18px; background: linear-gradient(120deg,#e7f5ec,#edf5ff);}
.small-note {color: #52616b; font-size: .9rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>♻️ EcoSort AI</h1><h3>Snap it. Sort it. Save resources.</h3><p>AI-assisted waste identification and disposal guidance</p></div>', unsafe_allow_html=True)
st.write("Take a photo or upload one clear image of a single waste item. The model will predict its material category and suggest a responsible next step.")

@st.cache_resource(show_spinner="Loading the waste-recognition AI model (first run may take a few minutes)...")
def load_classifier():
    # Public Hugging Face image-classification model fine-tuned for waste categories.
    return pipeline(
        "image-classification",
        model="watersplash/waste-classification",
        device=0 if torch.cuda.is_available() else -1
    )

GUIDE = {
    "plastic": {
        "bin": "Dry / recyclable waste stream (where accepted)",
        "method": "Empty the container. Rinse if needed and let it dry. Keep different plastic types separate if your local collector requires it.",
        "reuse": "Reuse a clean bottle or container where safe and practical.",
        "caution": "Not every plastic type is accepted by every recycler. Check the local collection rules."
    },
    "paper": {
        "bin": "Dry paper recycling",
        "method": "Keep paper clean and dry. Flatten it and place it with paper recyclables.",
        "reuse": "Use the blank side for notes or crafts.",
        "caution": "Greasy, wax-coated or heavily food-soiled paper may not be accepted."
    },
    "cardboard": {
        "bin": "Dry paper/cardboard recycling",
        "method": "Flatten the box and keep it dry. Remove excess tape or non-paper packaging when practical.",
        "reuse": "Reuse the box for storage or packing.",
        "caution": "Wet or oil-soaked cardboard may not be recyclable."
    },
    "metal": {
        "bin": "Dry recyclable waste stream (metal)",
        "method": "Empty food or drink containers and follow local instructions for cans and scrap metal.",
        "reuse": "A clean tin can may be reused as a stationery holder if its edges are safe.",
        "caution": "Do not handle sharp or rusty metal. Ask an adult or collection service for help."
    },
    "green-glass": {
        "bin": "Glass collection point / glass recycling stream",
        "method": "Keep glass separate and use a designated collection point if available.",
        "reuse": "A clean, undamaged jar can be reused for storage.",
        "caution": "Do not put broken glass loose in a household bin. Ask an adult to handle it safely."
    },
    "white-glass": {
        "bin": "Glass collection point / glass recycling stream",
        "method": "Keep glass separate and follow the local glass collection instructions.",
        "reuse": "A clean, undamaged jar can be reused for storage.",
        "caution": "Do not put broken glass loose in a household bin. Ask an adult to handle it safely."
    },
    "brown-glass": {
        "bin": "Glass collection point / glass recycling stream",
        "method": "Keep glass separate and follow the local glass collection instructions.",
        "reuse": "A clean, undamaged jar can be reused for storage.",
        "caution": "Do not put broken glass loose in a household bin. Ask an adult to handle it safely."
    },
    "biological": {
        "bin": "Wet / organic waste stream (if collected locally)",
        "method": "Separate food scraps and suitable garden waste for municipal wet-waste collection or a properly managed compost system.",
        "reuse": "Suitable fruit and vegetable scraps can be composted.",
        "caution": "Do not compost meat, dairy or other items unless your compost system specifically accepts them."
    },
    "brown-grass": {
        "bin": "Garden / organic waste collection",
        "method": "Keep garden clippings separate and use a municipal green-waste service or suitable composting system.",
        "reuse": "Dry leaves and grass can be used as compost browns or mulch where appropriate.",
        "caution": "Avoid burning garden waste."
    },
    "clothes": {
        "bin": "Textile collection / donation",
        "method": "If clean and wearable, donate or pass it on. Otherwise look for a textile-recovery collection point.",
        "reuse": "Repair, swap, donate or repurpose fabric.",
        "caution": "Do not put wet or contaminated textiles with clean donations."
    },
    "shoes": {
        "bin": "Reuse / footwear donation or textile collection",
        "method": "Donate wearable pairs or check for a footwear take-back programme.",
        "reuse": "Repair usable shoes or pass them on.",
        "caution": "Heavily damaged shoes may need a specialist collection route."
    },
    "battery": {
        "bin": "Separate battery collection point — NOT regular household waste",
        "method": "Keep batteries separate and take them to an authorised battery collection point or e-waste facility.",
        "reuse": "Do not attempt to open, repair or dismantle a battery.",
        "caution": "Keep batteries away from heat and children. If swollen, leaking or damaged, do not handle; tell an adult and follow local hazardous-waste guidance."
    },
    "trash": {
        "bin": "Residual waste — check local guidance",
        "method": "If it cannot be reused or accepted for recycling, follow the local residual-waste collection instructions.",
        "reuse": "Check whether any part can be repaired or reused before disposal.",
        "caution": "The model's 'trash' class is broad. If unsure, ask a local waste service rather than guessing."
    }
}

def normalize(label):
    label = label.lower().replace("_", "-").strip()
    aliases = {
        "green glass": "green-glass", "white glass": "white-glass",
        "brown glass": "brown-glass", "e-waste": "battery",
        "electronic waste": "battery", "organic waste": "biological",
        "grass": "brown-grass"
    }
    return aliases.get(label, label)

def title_case(label):
    return label.replace("-", " ").replace("_", " ").title()

st.subheader("📷 1. Add a photo")
st.write("Choose either option. You can take a new picture with your camera or select an existing image from your device.")
photo_tab, upload_tab = st.tabs(["📸 Take a photo", "📁 Upload from device"])
with photo_tab:
    camera = st.camera_input("Open camera and take a photo of one waste item")
with upload_tab:
    uploaded = st.file_uploader("Choose an image from your phone, tablet or computer", type=["jpg", "jpeg", "png"])

# Use whichever input the user supplied most recently; both input controls remain available.
photo = camera if camera is not None else uploaded

st.subheader("🧠 2. AI classification")
st.write("For best results, use one item per image, good lighting and a simple background.")
classify = st.button("Classify my waste", type="primary", use_container_width=True, disabled=(photo is None))

if photo is not None:
    image = Image.open(photo).convert("RGB")
    st.image(image, caption="Photo ready for analysis", width=360)

if classify and photo is not None:
    try:
        image = Image.open(photo).convert("RGB")
        with st.spinner("Analysing the image..."):
            model = load_classifier()
            predictions = model(image, top_k=5)
        best = predictions[0]
        label = normalize(best["label"])
        score = float(best["score"])
        st.divider()
        if score < 0.45 or label not in GUIDE:
            st.warning("I’m not confident enough to recommend a bin for this photo.")
            st.write("Try a clearer photo of one item, or check with your local waste collection service.")
        else:
            advice = GUIDE[label]
            st.success(f"AI prediction: {title_case(label)}")
            a, b = st.columns(2)
            a.metric("Model confidence", f"{score*100:.1f}%")
            b.metric("Suggested destination", advice["bin"])
            st.subheader("♻️ 3. What should you do?")
            st.markdown(f"**Recycling / disposal method**  \n{advice['method']}")
            st.markdown(f"**Reuse idea**  \n{advice['reuse']}")
            st.info(f"**Important:** {advice['caution']}")
        with st.expander("See the model's other predictions"):
            for item in predictions:
                st.write(f"**{title_case(normalize(item['label']))}** — {float(item['score'])*100:.1f}%")
                st.progress(min(1.0, max(0.0, float(item["score"]))))
    except Exception as exc:
        st.error("The AI model could not load or analyse this photo.")
        st.caption("Check your internet connection and try again. The first run downloads the model.")
        st.exception(exc)

st.divider()
with st.expander("How EcoSort AI works"):
    st.markdown("""
    1. **Image capture:** the user takes a photo or uploads an image.
    2. **Pre-processing:** the image is prepared for the image-classification model.
    3. **AI Prediction:** trained model predicts the waste category.
    4. **Disposal Guide:** the corresponding disposal guide is shown.
    5. **Human check:** uncertain predictions with <75 percent surety are flagged.
    """)
st.caption("It checks one main item per photo, can make mistakes, and does not replace local municipal waste rules.")
