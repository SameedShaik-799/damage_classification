
import streamlit as st
import torch
import torchvision.transforms as T
from PIL import Image
from model import TransResGRUSE
st.write("APP VERSION 2")


# ============================
# 🔹 Config
# ============================
CLASS_NAMES = ["No / Minor Damage", "Major Damage", "Destroyed"]
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MODEL_PATH = "best_transresgru_se.pt"   # ✅ your trained model file

# ============================
# 🔹 Load Model (TRAINED)
# ============================
@st.cache_resource
def load_model():
    model = TransResGRUSE()
    
    # 🔥 LOAD TRAINED WEIGHTS
    state_dict = torch.load(
        "best_transresgru_se.pt",
        map_location=DEVICE
    )
    model.load_state_dict(state_dict)

    model.to(DEVICE)
    model.eval()
    return model


model = load_model()

# ============================
# 🔹 Image Transform
# ============================
transform = T.Compose([
    T.Resize((288, 288)),
    T.ToTensor(),
    T.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    )
])

# ============================
# 🔹 Risk Mapping
# ============================
def climate_action(pred):
    if pred == "No / Minor Damage":
        return "🟢 Low Risk", "Monitoring recommended"
    elif pred == "Major Damage":
        return "🟠 Medium Risk", "Repair and inspection required"
    else:
        return "🔴 High Risk", "Immediate rescue and relief required"

# ============================
# 🔹 Streamlit UI
# ============================
st.set_page_config(page_title="AI Climate Action", layout="centered")

st.title("🌍 AI-Powered Cyclone Damage Assessment")
st.subheader("SDG-13: Climate Action")

st.success("✅ Trained AI model loaded successfully")

st.write(
    "This application uses a **hybrid deep learning model** trained on "
    "post-cyclone satellite imagery to automatically assess structural damage."
)

uploaded_file = st.file_uploader(
    "Upload Satellite Image",
    type=["png", "jpg", "jpeg"]
)


# ============================
# 🔹 Prediction (IMPROVED)
# ============================
# ============================
# 🔹 Prediction (IMPROVED)
# ============================
if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, caption="Uploaded Satellite Image", use_column_width=True)

    x = transform(image).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        outputs = model(x)
        probs = torch.softmax(outputs, dim=1)[0]  # shape: [3]

    # Show class probabilities
    st.write("### 📊 Class Probabilities:")
    for i, class_name in enumerate(CLASS_NAMES):
        st.write(f"{class_name}: {probs[i].item()*100:.2f}%")

    no_minor = probs[0].item()
    major = probs[1].item()
    destroyed = probs[2].item()

    # Threshold-based decision logic
    if destroyed >= 0.20:
        prediction = "Destroyed"
        confidence = destroyed * 100
    elif major >= 0.15:
        prediction = "Major Damage"
        confidence = major * 100
    else:
        prediction = "No / Minor Damage"
        confidence = no_minor * 100

    risk, action = climate_action(prediction)

    st.markdown("## 🧠 AI Prediction Result")
    st.success(f"**Damage Type:** {prediction}")
    st.info(f"**Confidence:** {confidence:.2f}%")
    st.warning(f"**Risk Level:** {risk}")
    st.error(f"**Recommended Action:** {action}")


