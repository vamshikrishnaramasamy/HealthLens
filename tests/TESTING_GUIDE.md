# 🧪 MediTrack Testing Guide

## 🚀 Quick Start

### 1. Generate HTTPS Certificates (for camera)
```bash
python3 generate_cert.py
```

### 2. Start the Server
```bash
python3 app.py
```

### 3. Access the App

#### **For Camera Features (Recommended):**
- **HTTPS**: `https://localhost:5000` or `https://192.168.1.35:5000`
- Accept the security warning for self-signed certificate
- Camera will work properly over HTTPS

#### **For Basic Testing (No Camera):**
- **HTTP**: `http://localhost:5000` or `http://192.168.1.35:5000`
- Use "Upload Image" button instead of camera

## 📱 Testing on iPhone

### **Setup:**
1. Connect iPhone to same WiFi network
2. Open Safari and go to `https://192.168.1.35:5000`
3. Accept security warning
4. Tap Share → "Add to Home Screen" (PWA install)

### **Camera Testing:**
1. Try "Use Camera" button
2. If permission denied: Settings → Safari → Camera → Allow
3. Alternative: Use "Upload Image" from photo library

### **Alarm Testing:**
1. Add medications (scan or manual)
2. Look for downloaded `.ics` files
3. Tap files to add to iPhone Calendar
4. Check Calendar app for recurring events

## 🔧 Troubleshooting

### **Camera Not Working:**

#### **On Laptop:**
- ✅ Use HTTPS: `https://localhost:5000`
- ✅ Accept security certificate warning
- ✅ Click "Allow" when browser asks for camera permission
- ✅ Alternative: Use "Upload Image" button

#### **On iPhone:**
- ✅ Use HTTPS: `https://192.168.1.35:5000`
- ✅ Settings → Safari → Camera → Allow
- ✅ Refresh page after changing settings
- ✅ Alternative: Use "Upload Image" from photo library

### **Common Issues:**

#### **"Camera requires HTTPS"**
- **Solution**: Use `https://` URLs instead of `http://`
- **Why**: Modern browsers require secure connection for camera access

#### **"Permission denied"**
- **Solution**: Click "Allow" in browser permission popup
- **iPhone**: Check Safari camera settings

#### **"Camera busy"**
- **Solution**: Close other apps using camera
- **Refresh**: Reload the page

#### **Certificate Warning**
- **Solution**: Click "Advanced" → "Proceed to localhost (unsafe)"
- **Safe**: Self-signed certificates are safe for local development

## 🎯 Feature Testing Checklist

### **✅ Basic Features:**
- [ ] User registration/login
- [ ] Add medications manually
- [ ] View medication list
- [ ] Profile settings

### **✅ Scanning Features:**
- [ ] Upload image (works without camera)
- [ ] Pill identification (demo mode)
- [ ] Prescription scanning (demo mode)
- [ ] Switch between pill/prescription modes

### **✅ Family Features:**
- [ ] Add family members
- [ ] Email confirmation flow
- [ ] Family medication management
- [ ] Sharing settings

### **✅ iPhone Features:**
- [ ] PWA installation
- [ ] Camera access (with HTTPS)
- [ ] Photo library upload
- [ ] Calendar file downloads
- [ ] Alarm integration

## 📊 Test Data

### **Sample Login:**
```
Email: test@example.com
Password: test123
```

### **Test Images:**
- Take photos of pill bottles
- Use prescription images from internet
- Test with different lighting/quality

### **Expected Behavior:**
- **Without Gemini API**: Demo mode with sample results
- **Without Email**: Console output instead of emails
- **All features**: Should work normally

## 🐛 Getting Help

If you encounter issues:

1. **Check browser console** (F12 → Console tab)
2. **Check server logs** in terminal
3. **Try HTTPS** if camera doesn't work
4. **Use Upload** as camera alternative
5. **Test on different devices/browsers**

## 🎉 Success Indicators

- ✅ App loads without errors
- ✅ Can create account and login
- ✅ Upload image works (even if camera doesn't)
- ✅ Pill/prescription scanning returns results
- ✅ Medications can be added to profile
- ✅ iPhone shows calendar downloads
- ✅ PWA installs on home screen

The app is designed to work even without camera access - the upload feature provides full functionality!