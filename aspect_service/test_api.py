"""
Script test nhanh API service
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("🔍 Testing /health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_predict():
    """Test predict endpoint"""
    print("\n📝 Testing /predict endpoint...")
    test_texts = [
        "Bộ phim này tuy nội dung không quá mới nhưng diễn xuất của các diễn viên quá xuất sắc",
        "Phim có cốt truyện hay nhưng âm thanh hơi nhỏ",
        "Diễn viên diễn xuất tốt, kỹ xảo đẹp mắt"
    ]
    
    for text in test_texts:
        try:
            response = requests.post(
                f"{BASE_URL}/predict",
                json={"text": text, "return_tokens": False}
            )
            result = response.json()
            print(f"\nText: {text}")
            print(f"Aspects: {result.get('aspects', [])}")
        except Exception as e:
            print(f"❌ Error: {e}")

def test_batch():
    """Test batch predict endpoint"""
    print("\n📦 Testing /predict/batch endpoint...")
    texts = [
        "Phim có cốt truyện hay",
        "Diễn viên diễn xuất tốt",
        "Kỹ xảo đẹp mắt"
    ]
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict/batch",
            params={"return_tokens": False},
            json=texts
        )
        results = response.json()
        for i, result in enumerate(results):
            print(f"\nText {i+1}: {result.get('text', '')}")
            print(f"Aspects: {result.get('aspects', [])}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🧪 Testing Aspect Extraction API\n")
    print("=" * 50)
    
    # Test health
    if not test_health():
        print("\n❌ Service không hoạt động. Hãy đảm bảo service đang chạy.")
        exit(1)
    
    # Test predict
    test_predict()
    
    # Test batch
    test_batch()
    
    print("\n" + "=" * 50)
    print("✅ Testing completed!")

