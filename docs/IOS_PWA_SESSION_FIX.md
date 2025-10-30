# iOS PWA Session Persistence Fix

## Problem
Users were getting signed out every time they closed the Health Lens app on iPhone, causing frustration and requiring frequent re-login.

## Root Cause
The app was using `sessionStorage` for authentication tokens, which iOS Safari clears when a PWA is closed or backgrounded for extended periods.

## Solution Implemented

### 1. Switch to localStorage for Authentication
**Changed**: `sessionStorage` → `localStorage` for token storage

**Before**:
```javascript
sessionStorage.setItem('healthlens_token', token);
const token = sessionStorage.getItem('healthlens_token');
sessionStorage.removeItem('healthlens_token');
```

**After**:
```javascript
localStorage.setItem('healthlens_token', token);
const token = localStorage.getItem('healthlens_token');
localStorage.removeItem('healthlens_token');
```

### 2. Token Validation on App Start
Added `validateAndRestoreSession()` function that:
- Tests stored token validity by calling `/api/auth/profile`
- Restores full session if token is valid
- Clears invalid tokens automatically
- Handles network errors gracefully

### 3. iOS PWA Lifecycle Handling
Added event listeners for:

#### Visibility Changes
```javascript
document.addEventListener('visibilitychange', () => {
  if (!document.hidden && token) {
    // App became visible, refresh data
    fetchMeds(token);
    fetchMedicationDoses(token);
  }
});
```

#### Page Show Events
```javascript
window.addEventListener('pageshow', (event) => {
  if (event.persisted && token) {
    // Page restored from cache, refresh data
    refreshAllData();
  }
});
```

#### Before Unload
```javascript
window.addEventListener('beforeunload', () => {
  // Ensure token is saved before app closes
  if (token) {
    localStorage.setItem('healthlens_token', token);
  }
});
```

### 4. Enhanced PWA Manifest
Updated `manifest.json` with:
- Correct app name: "Health Lens"
- Added `scope` and `prefer_related_applications` properties
- Better iOS compatibility settings

### 5. Service Worker Registration
Added service worker (`sw.js`) for:
- Better PWA persistence on iOS
- Offline capability
- Background sync support
- Push notification handling (future use)

## Technical Benefits

### 1. Persistent Authentication
- **localStorage** survives app closures and iOS memory management
- Tokens persist across device restarts
- No more unexpected sign-outs

### 2. Smart Session Restoration
- Validates token before using it
- Handles expired tokens gracefully
- Refreshes data when app becomes active

### 3. iOS-Optimized Behavior
- Handles iOS PWA lifecycle properly
- Responds to app backgrounding/foregrounding
- Works with iOS memory management

### 4. Better User Experience
- Seamless app reopening
- No need to re-login constantly
- Data stays fresh when app is restored

## User Experience Improvements

### Before Fix:
1. User opens Health Lens app
2. User logs in
3. User closes app (swipes up)
4. User reopens app → **Signed out, must login again**

### After Fix:
1. User opens Health Lens app
2. User logs in
3. User closes app (swipes up)
4. User reopens app → **Still signed in, data refreshed**

## iOS-Specific Considerations

### 1. Memory Management
iOS aggressively manages memory and may clear web app data. The fix:
- Uses persistent localStorage instead of session-based storage
- Validates tokens on app resume
- Refreshes data when app becomes active

### 2. PWA Lifecycle
iOS PWAs have unique lifecycle events. The fix:
- Listens for `visibilitychange` events
- Handles `pageshow` with `persisted` flag
- Saves data before app closes

### 3. Safari Behavior
iOS Safari in PWA mode behaves differently. The fix:
- Registers service worker for better persistence
- Uses proper PWA manifest settings
- Handles cache restoration events

## Testing Scenarios

### ✅ Fixed Scenarios:
1. **Close and reopen app**: User stays logged in
2. **Switch to other apps**: Session persists when returning
3. **Device restart**: Login persists (if token still valid)
4. **Background for hours**: App refreshes data on return
5. **Network interruption**: Graceful handling of token validation

### 🔧 Edge Cases Handled:
1. **Expired tokens**: Automatically cleared and user prompted to login
2. **Network errors**: App still loads with cached token
3. **Invalid tokens**: Cleared automatically
4. **First-time users**: Normal login flow unchanged

## Future Enhancements

### 1. Biometric Re-authentication
- Use stored biometric preference
- Quick Face ID/Touch ID for sensitive actions
- Enhanced security without frequent logins

### 2. Background Sync
- Sync medication data in background
- Handle offline dose tracking
- Queue actions when offline

### 3. Push Notifications
- Medication reminders even when app closed
- Family member alerts
- Adherence notifications

## Implementation Notes

### Files Modified:
- `src/frontend/templates/index.html` - Main authentication logic
- `src/frontend/static/manifest.json` - PWA configuration
- `src/frontend/static/sw.js` - Service worker (new file)

### Key Functions Added:
- `validateAndRestoreSession()` - Token validation
- PWA lifecycle event handlers
- Service worker registration

### Backward Compatibility:
- Existing users will need to login once more
- All preferences and data preserved
- No database changes required

This fix significantly improves the iOS PWA experience by eliminating unexpected sign-outs and providing a more native app-like experience.