import sys
sys.path.insert(0, 'c:\\Users\\ankit\\Desktop\\social_media_analysis')
from app import app, predict, get_toxic_words
from flask import session

print("Testing text analysis...")
print()

with app.test_client() as client:
    # Test the /analyze endpoint
    test_text = "This is awesome content!"
    
    print(f"Input: {test_text}")
    response = client.post('/analyze', data={'text': test_text}, follow_redirects=False)
    
    print(f"Response Status: {response.status_code}")
    print(f"Response Data Length: {len(response.data)} bytes")
    
    # Check if 'text' is in the response
    if b'awful' in response.data or b'awesome' in response.data or test_text.encode() in response.data:
        print("✅ Text IS in the response")
    else:
        print("❌ Text NOT in the response")
    
    # Check what's actually being returned
    if b'No text analyzed' in response.data:
        print("⚠️  Showing 'No text analyzed'")
    
    print()
    print("Response preview:")
    print(response.data[:500].decode('utf-8', errors='ignore'))
