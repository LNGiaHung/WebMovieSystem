"""
Aspect Term Extraction (ATE) Microservice
FastAPI service để host model BiGRU-CRF cho aspect extraction
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import torch
import torch.nn as nn
from torchcrf import CRF
import re
import os
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Aspect Term Extraction API",
    description="Microservice để extract aspect terms từ text tiếng Việt",
    version="1.0.0"
)

# CORS middleware để cho phép gọi từ các domain khác
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Trong production nên chỉ định domain cụ thể
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== Model Definition ====================
class BiGruCrf(nn.Module):
    def __init__(self, vocab_size, embedding_dim, hidden_size, num_labels, dropout=0.3):
        super(BiGruCrf, self).__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        self.dropout = nn.Dropout(dropout)
        self.gru = nn.GRU(
            embedding_dim,
            hidden_size,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if dropout > 0 else 0
        )
        self.hidden2tag = nn.Linear(hidden_size * 2, num_labels)
        self.crf = CRF(num_labels, batch_first=True)

    def forward(self, x, tags=None, mask=None):
        emb = self.dropout(self.embedding(x))
        gru_out, _ = self.gru(emb)
        emissions = self.hidden2tag(self.dropout(gru_out))
        if tags is not None:
            return -self.crf(emissions, tags, mask=mask, reduction='mean')
        return self.crf.decode(emissions, mask=mask)

# ==================== Global Variables ====================
model = None
word2idx = None
idx2lab = None
device = None
max_len = 200

# ==================== Request/Response Models ====================
class PredictRequest(BaseModel):
    text: str
    return_tokens: Optional[bool] = False  # Có trả về tokens và labels không

class PredictResponse(BaseModel):
    aspects: List[str]
    text: str
    tokens: Optional[List[str]] = None
    labels: Optional[List[str]] = None
    timestamp: str

class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    device: str
    timestamp: str

# ==================== Model Loading ====================
def load_model(model_path: str = "full_model_pipeline.pt"):
    """Load model và config từ checkpoint"""
    global model, word2idx, idx2lab, device, max_len
    
    try:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Loading model on device: {device}")
        
        checkpoint = torch.load(model_path, map_location=device)
        config = checkpoint["config"]
        
        # Tạo lại model
        model = BiGruCrf(
            vocab_size=config["vocab_size"],
            embedding_dim=config["embedding_dim"],
            hidden_size=config["hidden_size"],
            num_labels=config["num_labels"],
            dropout=config["dropout"]
        ).to(device)
        
        # Load weights
        model.load_state_dict(checkpoint["model_state_dict"])
        model.eval()
        
        # Load vocab và labels
        word2idx = config["word2idx"]
        idx2lab = config["idx2lab"]
        max_len = config.get("max_len", 200)
        
        logger.info("✅ Model loaded successfully")
        logger.info(f"   Vocab size: {len(word2idx)}")
        logger.info(f"   Num labels: {len(idx2lab)}")
        logger.info(f"   Max length: {max_len}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Error loading model: {e}")
        raise

# ==================== Prediction Functions ====================
def tokenize_text(text: str) -> List[str]:
    """Tokenize text tiếng Việt"""
    # Tách từ và dấu câu
    tokens = re.findall(r"\w+|[^\w\s]", text)
    return tokens

def encode_sentence(tokens: List[str], word2idx: dict, max_len: int) -> torch.Tensor:
    """Encode sentence thành tensor"""
    ids = [word2idx.get(w, word2idx.get("<UNK>", 1)) for w in tokens]
    
    if len(ids) < max_len:
        ids += [word2idx.get("<PAD>", 0)] * (max_len - len(ids))
    else:
        ids = ids[:max_len]
    
    return torch.tensor([ids], dtype=torch.long).to(device)

def extract_aspects(tokens: List[str], pred_ids: List[int], idx2lab: dict) -> List[str]:
    """Extract aspects từ tokens và predicted labels"""
    aspects = []
    current = []
    
    # Tạo mapping từ label name sang index để check
    lab2idx = {lab: idx for idx, lab in idx2lab.items()}
    b_idx = lab2idx.get("B", -1)
    i_idx = lab2idx.get("I", -1)
    
    for tok, pred_id in zip(tokens, pred_ids):
        lab = idx2lab.get(pred_id, "O")
        
        # Check nếu là B (beginning) hoặc B-ASPECT
        if lab == "B" or lab == "B-ASPECT" or pred_id == b_idx:
            if current:
                aspects.append(" ".join(current))
            current = [tok]
        # Check nếu là I (inside) hoặc I-ASPECT
        elif lab == "I" or lab == "I-ASPECT" or pred_id == i_idx:
            if current:
                current.append(tok)
        else:  # O (outside)
            if current:
                aspects.append(" ".join(current))
                current = []
    
    if current:
        aspects.append(" ".join(current))
    
    return aspects

def predict(text: str, return_tokens: bool = False) -> dict:
    """Predict aspects từ text"""
    global model, word2idx, idx2lab, max_len
    
    if model is None:
        raise HTTPException(status_code=503, detail="Model chưa được load")
    
    # Tokenize
    tokens = tokenize_text(text)
    if len(tokens) == 0:
        return {
            "aspects": [],
            "text": text,
            "tokens": tokens if return_tokens else None,
            "labels": None,
            "timestamp": datetime.now().isoformat()
        }
    
    # Encode
    input_ids = encode_sentence(tokens, word2idx, max_len)
    mask = (input_ids != word2idx.get("<PAD>", 0))
    
    # Predict
    with torch.no_grad():
        pred_ids = model(input_ids, mask=mask)[0]  # CRF decode trả về list of lists
    
    # Chỉ lấy predictions cho tokens thực tế (không phải padding)
    actual_len = min(len(tokens), max_len)
    # pred_ids từ CRF decode đã là list, chỉ cần slice
    pred_ids = pred_ids[:actual_len]
    
    # Extract aspects
    aspects = extract_aspects(tokens[:actual_len], pred_ids, idx2lab)
    
    # Format labels nếu cần
    labels = None
    if return_tokens:
        labels = [idx2lab.get(pid, "O") for pid in pred_ids]
    
    return {
        "aspects": aspects,
        "text": text,
        "tokens": tokens[:actual_len] if return_tokens else None,
        "labels": labels,
        "timestamp": datetime.now().isoformat()
    }

# ==================== API Endpoints ====================
@app.on_event("startup")
async def startup_event():
    """Load model khi service khởi động"""
    model_path = os.getenv("MODEL_PATH", "full_model_pipeline.pt")
    if os.path.exists(model_path):
        load_model(model_path)
    else:
        logger.warning(f"⚠️ Model file không tìm thấy tại: {model_path}")

@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "model_loaded": model is not None,
        "device": str(device) if device else "unknown",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy" if model is not None else "model_not_loaded",
        "model_loaded": model is not None,
        "device": str(device) if device else "unknown",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/predict", response_model=PredictResponse)
async def predict_endpoint(request: PredictRequest):
    """
    Predict aspects từ text
    
    Args:
        text: Text cần extract aspects
        return_tokens: Có trả về tokens và labels không (default: False)
    
    Returns:
        aspects: List các aspect terms được extract
        text: Text gốc
        tokens: Tokens (nếu return_tokens=True)
        labels: Labels (nếu return_tokens=True)
    """
    try:
        result = predict(request.text, request.return_tokens)
        return PredictResponse(**result)
    except Exception as e:
        logger.error(f"Error in prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/batch")
async def predict_batch(texts: List[str], return_tokens: bool = False):
    """
    Predict aspects cho nhiều texts cùng lúc
    
    Args:
        texts: List các texts
        return_tokens: Có trả về tokens và labels không
    
    Returns:
        List các predictions
    """
    try:
        results = []
        for text in texts:
            result = predict(text, return_tokens)
            results.append(result)
        return results
    except Exception as e:
        logger.error(f"Error in batch prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reload")
async def reload_model(model_path: Optional[str] = None):
    """Reload model từ file"""
    try:
        path = model_path or os.getenv("MODEL_PATH", "full_model_pipeline.pt")
        load_model(path)
        return {"status": "success", "message": f"Model reloaded from {path}"}
    except Exception as e:
        logger.error(f"Error reloading model: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

