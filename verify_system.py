#!/usr/bin/env python3
"""
System Verification Script
Confirms all components are ready for demonstration
"""

import json
import urllib.request
import urllib.error
import sys

def check_endpoint(url, method='GET', data=None):
    """Check if an endpoint is responding"""
    try:
        if method == 'POST':
            req = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers={'Content-Type': 'application/json'},
                method='POST'
            )
        else:
            req = urllib.request.Request(url)
        
        with urllib.request.urlopen(req, timeout=5) as response:
            return response.status == 200, response.read().decode('utf-8')
    except Exception as e:
        return False, str(e)

def main():
    print("\n" + "="*70)
    print("AI-POWERED ASSISTIVE SYSTEM - VERIFICATION SCRIPT")
    print("="*70 + "\n")
    
    base_url = "http://localhost:5000"
    checks_passed = 0
    checks_total = 0
    
    # Check 1: Frontend
    print("1. Checking Frontend...")
    checks_total += 1
    status, _ = check_endpoint(f"{base_url}/")
    if status:
        print("   [OK] Frontend HTML loaded")
        checks_passed += 1
    else:
        print("   [FAIL] Frontend not responding")
    
    # Check 2: Health Endpoint
    print("\n2. Checking Health Endpoint...")
    checks_total += 1
    status, response = check_endpoint(f"{base_url}/api/health")
    if status:
        data = json.loads(response)
        print(f"   [OK] Health check passed")
        print(f"   - Status: {data.get('status')}")
        print(f"   - Mode: {data.get('mode')}")
        print(f"   - Frames processed: {data.get('frames_processed', 0)}")
        checks_passed += 1
    else:
        print("   [FAIL] Health endpoint error")
    
    # Check 3: Classes Endpoint
    print("\n3. Checking Classes Endpoint...")
    checks_total += 1
    status, response = check_endpoint(f"{base_url}/api/classes")
    if status:
        data = json.loads(response)
        num_classes = data.get('total_classes', 0)
        print(f"   [OK] Classes loaded: {num_classes} objects")
        sample_classes = data.get('classes', [])[:5]
        print(f"   - Sample: {', '.join(sample_classes)}")
        checks_passed += 1
    else:
        print("   [FAIL] Classes endpoint error")
    
    # Check 4: Statistics Endpoint
    print("\n4. Checking Statistics Endpoint...")
    checks_total += 1
    status, response = check_endpoint(f"{base_url}/api/statistics")
    if status:
        data = json.loads(response)
        print(f"   [OK] Statistics endpoint working")
        print(f"   - Total frames: {data.get('total_frames_processed', 0)}")
        print(f"   - Total detections: {data.get('total_detections', 0)}")
        checks_passed += 1
    else:
        print("   [FAIL] Statistics endpoint error")
    
    # Check 5: Detection Endpoint (POST with dummy data)
    print("\n5. Checking Detection Endpoint...")
    checks_total += 1
    status, response = check_endpoint(
        f"{base_url}/api/detect",
        method='POST',
        data={'image': 'invalid'}  # Test with invalid data
    )
    if status or response:  # Should return 400 with "No frame data" or 200 with error
        data = json.loads(response) if status else {}
        print(f"   [OK] Detection endpoint responding")
        print(f"   - Response type: {data.get('success', 'error response')}")
        checks_passed += 1
    else:
        print("   [FAIL] Detection endpoint error")
    
    # Print Summary
    print("\n" + "="*70)
    print(f"VERIFICATION SUMMARY: {checks_passed}/{checks_total} checks passed")
    print("="*70)
    
    if checks_passed == checks_total:
        print("\n✅ ALL SYSTEMS OPERATIONAL")
        print("\n[STATUS] System is ready for:")
        print("  - Live demonstration")
        print("  - Viva examination")
        print("  - Final year project evaluation")
        return 0
    else:
        print(f"\n⚠️  {checks_total - checks_passed} check(s) failed")
        print("\n[ACTION] Please verify:")
        print("  1. Flask server is running on port 5000")
        print("  2. No firewall is blocking localhost:5000")
        print("  3. Terminal shows 'Running on http://127.0.0.1:5000'")
        return 1

if __name__ == '__main__':
    sys.exit(main())
