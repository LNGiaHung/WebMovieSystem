"""
Example client code để gọi Aspect Extraction API từ server movie
"""

import requests
import json
from typing import List, Dict

class AspectExtractionClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize client
        
        Args:
            base_url: URL của aspect service (default: http://localhost:8000)
        """
        self.base_url = base_url.rstrip('/')
    
    def health_check(self) -> Dict:
        """Kiểm tra service có hoạt động không"""
        try:
            response = requests.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def predict(self, text: str, return_tokens: bool = False) -> Dict:
        """
        Extract aspects từ một text
        
        Args:
            text: Text cần extract aspects
            return_tokens: Có trả về tokens và labels không
        
        Returns:
            Dict chứa aspects, text, và optional tokens/labels
        """
        try:
            response = requests.post(
                f"{self.base_url}/predict",
                json={
                    "text": text,
                    "return_tokens": return_tokens
                },
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}
    
    def predict_batch(self, texts: List[str], return_tokens: bool = False) -> List[Dict]:
        """
        Extract aspects từ nhiều texts
        
        Args:
            texts: List các texts
            return_tokens: Có trả về tokens và labels không
        
        Returns:
            List các predictions
        """
        try:
            response = requests.post(
                f"{self.base_url}/predict/batch",
                params={"return_tokens": return_tokens},
                json=texts,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return [{"error": str(e)} for _ in texts]


# ==================== Example Usage ====================
if __name__ == "__main__":
    # Initialize client
    client = AspectExtractionClient("http://localhost:8000")
    
    # Health check
    print("🔍 Health check:")
    health = client.health_check()
    print(json.dumps(health, indent=2, ensure_ascii=False))
    print()
    
    # Single prediction
    print("📝 Single prediction:")
    text1 = "Bộ phim này tuy nội dung không quá mới nhưng diễn xuất của các diễn viên quá xuất sắc"
    result1 = client.predict(text1, return_tokens=True)
    print(f"Text: {result1['text']}")
    print(f"Aspects: {result1['aspects']}")
    print(f"Tokens: {result1.get('tokens', [])}")
    print(f"Labels: {result1.get('labels', [])}")
    print()
    
    # Batch prediction
    print("📦 Batch prediction:")
    texts = [
        "Phim có cốt truyện hay nhưng âm thanh hơi nhỏ",
        "Diễn viên diễn xuất tốt, kỹ xảo đẹp mắt",
        "Nội dung phim rất cảm động"
    ]
    results = client.predict_batch(texts)
    for i, result in enumerate(results):
        print(f"Text {i+1}: {result['text']}")
        print(f"  Aspects: {result['aspects']}")
        print()

