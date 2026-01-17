#!/usr/bin/env python3
"""
Generate self-signed SSL certificates for Health Lens HTTPS support
"""

import subprocess
import sys
import os

def generate_certificates():
    """Generate self-signed SSL certificates"""
    try:
        # Check if certificates already exist
        if os.path.exists('cert.pem') and os.path.exists('key.pem'):
            print("✓ SSL certificates already exist")
            return True
        
        print("🔐 Generating self-signed SSL certificates...")
        
        # Generate private key and certificate
        cmd = [
            'openssl', 'req', '-x509', '-newkey', 'rsa:4096', 
            '-keyout', 'key.pem', '-out', 'cert.pem', 
            '-days', '365', '-nodes',
            '-subj', '/C=US/ST=State/L=City/O=Health Lens/CN=localhost'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✓ SSL certificates generated successfully")
            print("✓ Files created: cert.pem, key.pem")
            return True
        else:
            print(f"✗ Error generating certificates: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("✗ OpenSSL not found. Please install OpenSSL:")
        print("   • macOS: brew install openssl")
        print("   • Ubuntu/Debian: sudo apt-get install openssl")
        print("   • Windows: Download from https://slproweb.com/products/Win32OpenSSL.html")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == '__main__':
    success = generate_certificates()
    if success:
        print("\n🚀 Now run: python3 app.py")
        print("📱 Access via HTTPS for camera functionality:")
        print("   • https://localhost:5000")
        print("   • https://192.168.1.35:5000")
        print("\n⚠️  You'll need to accept the security warning for self-signed certificates")
    else:
        print("\n💡 Alternative: Use 'Upload Image' button instead of camera")
    
    sys.exit(0 if success else 1)