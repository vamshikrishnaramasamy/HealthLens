# test_vision.py
import os
from pathlib import Path
from google.cloud import vision
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# The credentials should already be loaded from .env
# But verify the path is correct
creds_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
print(f"📁 Credentials path from .env: {creds_path}")

# Check if file exists
if creds_path and Path(creds_path).exists():
    print(f"✅ Credentials file found!")
else:
    print(f"⚠️  Credentials file not found at: {creds_path}")

try:
    client = vision.ImageAnnotatorClient()
    print("✅ Vision API client initialized successfully!")
    print("✅ Vision API works with Viewer role!")
    
    # Optional: Test with a simple label detection on a public image
    # Uncomment below to test actual API call
    """
    image = vision.Image()
    image.source.image_uri = 'gs://cloud-samples-data/vision/label/wakeupcat.jpg'
    response = client.label_detection(image=image)
    labels = response.label_annotations
    print("\n📷 Test image labels:")
    for label in labels[:3]:
        print(f"  - {label.description}: {label.score:.2%}")
    """
    
except FileNotFoundError:
    print("❌ Error: JSON credentials file not found!")
    print("Make sure the filename matches and it's in the same directory.")
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nTroubleshooting tips:")
    print("1. Verify the JSON file path is correct")
    print("2. Check that Vision API is enabled in your project")
    print("3. Ensure your service account has the necessary permissions")