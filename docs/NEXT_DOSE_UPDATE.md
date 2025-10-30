# Next Dose Time Update

## Overview
Enhanced Health Lens to dynamically show the next scheduled dose time for each medication, updating automatically after a dose is marked as taken.

## New Features

### 1. Dynamic Next Dose Display
- **Before**: Showed all scheduled times for the day
- **After**: Shows only the next upcoming dose time
- **Behavior**: Automatically updates to show the next dose after marking one as taken

### 2. Smart Time Calculation
**Function**: `getNextDoseTime(medicationDoses, medicationId)`

**Logic**:
1. **Current Day Priority**: Shows next untaken dose for today
2. **Time-Based**: Only shows doses at or after current time
3. **Cycle Completion**: When all doses taken, shows first dose for next cycle
4. **Fallback**: Handles medications without detailed dose data

### 3. Enhanced User Feedback
- **Specific Messages**: "Aspirin dose taken at 8:30 AM!" instead of generic message
- **Real-time Updates**: UI refreshes immediately after marking dose as taken
- **Progress Tracking**: Shows "Today: 1/2 doses taken (50%)"

### 4. Expandable Schedule View
- **Compact Display**: Shows only next dose by default
- **Full Schedule**: Click "View full schedule" to see all doses for the day
- **Status Indicators**: ✓ Taken / Pending for each scheduled time

### 5. Automatic Refresh
- **Minute Updates**: Refreshes every minute during waking hours (6 AM - 11 PM)
- **Midnight Reset**: Automatically resets for new day
- **Smart Timing**: Only refreshes when needed to preserve battery

## User Experience Improvements

### Before Taking First Dose:
```
Aspirin 100mg • BID
Next: 8:00 AM • Schedule: 8:00 AM, 6:00 PM

[8:00 AM] [Take]    [Remove]
```

### After Taking First Dose:
```
Aspirin 100mg • BID
Next: 6:00 PM • Schedule: 8:00 AM, 6:00 PM
Today: 1/2 doses taken (50%)

[6:00 PM] [Take]    [Remove]
```

### After Taking All Doses:
```
Aspirin 100mg • BID
Next: 8:00 AM • Schedule: 8:00 AM, 6:00 PM
Today: 2/2 doses taken (100%)

[Next: 8:00 AM] [Take]    [Remove]
```

## Technical Implementation

### Frontend Changes
**File**: `src/frontend/templates/index.html`

1. **New Function**: `getNextDoseTime()` - Calculates next dose
2. **Updated Display**: Shows single next dose instead of all doses
3. **Enhanced Feedback**: Better success messages with medication names
4. **Periodic Refresh**: Updates every minute during active hours

### Key Functions:

```javascript
// Calculate next dose time for a medication
function getNextDoseTime(medicationDoses, medicationId) {
  // Find next untaken dose after current time
  // Handle day transitions and cycle completion
}

// Enhanced dose marking with better feedback
async function markDoseTaken(medicationId, doseTime) {
  // Mark dose as taken
  // Refresh data immediately
  // Show specific success message
}
```

### Backend Integration
- **Existing API**: Uses current `/api/medications/doses-today` endpoint
- **No Changes**: Backend logic remains the same
- **Data Structure**: Leverages existing dose tracking system

## Benefits

### 1. Clearer Interface
- **Reduced Clutter**: Shows only relevant next dose
- **Better Focus**: Users see exactly what they need to take next
- **Less Confusion**: No need to scan multiple time slots

### 2. Real-time Updates
- **Immediate Feedback**: UI updates instantly after taking dose
- **Current Information**: Always shows the most relevant next dose
- **Progress Tracking**: Clear indication of daily completion

### 3. Smart Scheduling
- **Time-Aware**: Only shows doses at or after current time
- **Cycle Management**: Handles daily medication cycles properly
- **Future Planning**: Shows next day's first dose when today is complete

### 4. Enhanced Usability
- **One-Click Action**: Single "Take" button for next dose
- **Detailed View**: Expandable schedule for full day overview
- **Status Awareness**: Clear progress indicators

## Edge Cases Handled

1. **All Doses Taken**: Shows next cycle's first dose
2. **Past Due Doses**: Still shows overdue doses that need to be taken
3. **No Dose Data**: Fallback to "Now" with current time
4. **Midnight Transition**: Automatically resets for new day
5. **Multiple Frequencies**: Works with QD, BID, TID, QID schedules

## Future Enhancements

1. **Snooze Feature**: Delay next dose reminder
2. **Custom Intervals**: User-defined time between doses
3. **Smart Notifications**: Context-aware reminders
4. **Dose History**: Quick access to recent dose times
5. **Medication Insights**: Patterns and adherence analytics

This update significantly improves the user experience by showing exactly when the next dose should be taken and updating dynamically as doses are completed throughout the day.