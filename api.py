import io
import torch
import torchvision.transforms as T
from PIL import Image
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from model import TransResGRUSE

app = FastAPI(title="Cyclone Damage Assessment API")

# Enable CORS so our frontend can access the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For production, change to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================
# 🔹 Config
# ============================
CLASS_NAMES = ["No / Minor Damage", "Major Damage", "Destroyed"]
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MODEL_PATH = "best_transresgru_se.pt"

# ============================
# 🔹 Load Model (TRAINED)
# ============================
model = TransResGRUSE()
try:
    state_dict = torch.load(MODEL_PATH, map_location=DEVICE)
    model.load_state_dict(state_dict)
    model.to(DEVICE)
    model.eval()
    print("✅ Model loaded successfully.")
except Exception as e:
    print(f"❌ Error loading model: {e}")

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
        return "Low Risk", "Monitoring recommended"
    elif pred == "Major Damage":
        return "Medium Risk", "Repair and inspection required"
    else:
        return "High Risk", "Immediate rescue and relief required"

@app.get("/")
def read_root():
    return {"message": "Cyclone Damage Assessment API is running."}

@app.post("/predict")
async def predict_damage(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File provided is not an image.")

    try:
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        
        x = transform(image).unsqueeze(0).to(DEVICE)

        with torch.no_grad():
            outputs = model(x)
            probs = torch.softmax(outputs, dim=1)[0]
            
        no_minor = probs[0].item()
        major = probs[1].item()
        destroyed = probs[2].item()

        # Threshold-based decision logic (matching original Streamlit app)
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

        return {
            "prediction": prediction,
            "confidence": round(confidence, 2),
            "risk_level": risk,
            "recommended_action": action,
            "probabilities": {
                "no_minor": round(no_minor * 100, 2),
                "major": round(major * 100, 2),
                "destroyed": round(destroyed * 100, 2)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
