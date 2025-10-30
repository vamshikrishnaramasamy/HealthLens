# Debug: Full Schedule Not Showing

## Issue
The "View full schedule" feature is not displaying the complete schedule for medications.

## Debugging Steps Added

### 1. Enhanced Error Handling
- Added console logging to `fetchMedicationDoses()` function
- Added debug logging to `getNextDoseTime()` function
- Added visual debug info in the UI (temporary)

### 2. Improved UI Feedback
- Shows "(loading...)" when data is not yet available
- Shows "(X doses)" count when data is available
- Added fallback to basic schedule if detailed dose data unavailable
- Added debug section showing raw data structure

### 3. Data Flow Check
**Expected Flow**:
1. `fetchMedicationDoses()` calls `/api/medications/doses-today`
2. Backend returns medication data with `dose_status` array
3. Frontend stores in `medicationDoses` state
4. UI renders full schedule from `dose_status` array

### 4. Potential Issues to Check

#### Backend Issues:
- `get_medication_time_slots()` not returning time slots
- `parse_medication_frequency()` not parsing frequency correctly
- Database missing `time_slots` data for medications
- DoseTracking records not being created

#### Frontend Issues:
- `medicationDoses` state not updating
- API call failing silently
- Data structure mismatch
- Timing issue with state updates

## How to Debug

### 1. Check Browser Console
Look for these debug messages:
```
Fetched medication doses: {medications: {...}}
Dose info for medication X: {...}
```

### 2. Check Network Tab
- Verify `/api/medications/doses-today` returns data
- Check response structure has `dose_status` array

### 3. Check Database
Verify medications have:
- `time_slots` field populated
- `frequency` field set correctly
- Active status = true

### 4. Test API Directly
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
     "http://localhost:5000/api/medications/doses-today"
```

## Expected Data Structure

### API Response:
```json
{
  "date": "2025-01-XX",
  "medications": {
    "1": {
      "medication_id": 1,
      "name": "Aspirin",
      "frequency": "BID",
      "daily_doses": 2,
      "doses_taken": 0,
      "dose_status": [
        {
          "dose_number": 1,
          "scheduled_time": "08:00",
          "taken": false,
          "taken_at": null
        },
        {
          "dose_number": 2,
          "scheduled_time": "20:00",
          "taken": false,
          "taken_at": null
        }
      ],
      "completion_rate": 0
    }
  }
}
```

### Frontend State:
```javascript
medicationDoses = {
  "1": {
    dose_status: [
      {scheduled_time: "08:00", taken: false},
      {scheduled_time: "20:00", taken: false}
    ]
  }
}
```

## Quick Fixes to Try

### 1. Force Refresh Data
Add a "Refresh" button to manually trigger `fetchMedicationDoses()`

### 2. Check Medication Setup
Ensure medications have proper:
- `time_slots`: `["08:00", "20:00"]` for BID
- `frequency`: "BID", "TID", etc.

### 3. Verify Backend Utils
Check that `get_medication_time_slots()` returns valid time arrays

### 4. Database Check
```sql
SELECT id, name, frequency, time_slots, active FROM medication WHERE active = 1;
```

## Temporary Workarounds

### 1. Use Basic Schedule
If detailed dose data unavailable, fall back to `med.schedule` array

### 2. Manual Time Slots
Show default times based on frequency:
- QD: 8:00 AM
- BID: 8:00 AM, 8:00 PM  
- TID: 8:00 AM, 2:00 PM, 8:00 PM

### 3. Debug Mode
Enable debug section to see raw data structure

## Next Steps

1. **Check Console Logs**: Look for debug output
2. **Verify API Response**: Check network tab for data structure
3. **Test with Sample Data**: Create medication with known schedule
4. **Remove Debug Code**: Once working, remove console.log and debug UI

The issue is likely in the data flow between backend and frontend, or in the medication setup not having proper time slots configured.