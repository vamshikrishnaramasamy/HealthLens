# Automatic Missed Dose Alert System

## Overview

The Health Lens app now includes an automatic missed dose alert system that monitors medication schedules and sends email notifications to family members when a user hasn't taken their medication within one hour of the scheduled time.

## How It Works

### 1. Background Scheduler
- A background thread runs continuously while the app is running
- Checks for missed doses every 5 minutes
- Operates independently of user interactions

### 2. Missed Dose Detection
- Compares current time with scheduled medication times
- Considers a dose "missed" if it's more than 1 hour overdue
- Only triggers alerts for doses that haven't been marked as taken

### 3. Email Notifications
- Automatically sends emails to all confirmed family members
- Uses professional email templates with medication details
- Includes patient name, medication name, dosage, and time information

### 4. Alert Management
- Prevents duplicate alerts for the same missed dose
- Marks doses as "missed" in the database after sending alerts
- Tracks alert history for reporting purposes

## Features

### Automatic Detection
- No manual intervention required
- Works 24/7 while the app is running
- Handles multiple medications and schedules

### Family Integration
- Sends alerts to all confirmed family members
- Includes detailed medication information
- Professional, non-alarming email format

### Smart Filtering
- Only sends one alert per missed dose
- Ignores doses that are eventually taken (even if late)
- Handles timezone considerations

### User Interface
- Shows missed dose notifications in the app
- Displays which family members were notified
- Provides clear medication and timing information

## Configuration

### Email Setup
The system requires SMTP email configuration:

```bash
export SMTP_SERVER="smtp.gmail.com"
export SMTP_PORT="587"
export SMTP_EMAIL="your-email@gmail.com"
export SMTP_PASSWORD="your-app-password"
```

### Scheduler Settings
- Check interval: 5 minutes (configurable in `scheduler.py`)
- Missed dose threshold: 1 hour (configurable)
- Alert cooldown: Prevents duplicate alerts

## Technical Implementation

### Backend Components

1. **Scheduler Service** (`services/scheduler.py`)
   - Background thread management
   - Missed dose detection logic
   - Email alert coordination

2. **Email Service** (`services/email_service.py`)
   - SMTP email sending
   - Professional email templates
   - Error handling and logging

3. **Database Models**
   - `DoseTracking`: Tracks individual doses and their status
   - `FamilyMember`: Stores family member contact information
   - Status tracking: `pending`, `taken`, `missed`

4. **API Endpoints**
   - `/api/medications/missed-doses`: Get missed dose history
   - `/api/medications/dose-taken`: Mark doses as taken
   - Automatic background processing

### Frontend Integration

1. **Missed Dose Display**
   - Red notification banner for missed doses
   - Shows medication details and timing
   - Indicates family notification status

2. **Real-time Updates**
   - Fetches missed dose data on login
   - Updates during regular data refresh cycles
   - Shows current missed dose count

## Email Template

The system sends professional emails with:
- Clear subject line indicating missed dose
- Patient name and medication details
- Timestamp of missed dose
- Helpful tips for caregivers
- Non-alarming, supportive tone

## Testing

### Manual Testing
Run the test script to verify functionality:

```bash
python test_scheduler.py
```

### Production Monitoring
- Check server logs for scheduler activity
- Monitor email delivery success rates
- Track missed dose patterns for insights

## Benefits

### For Patients
- Automatic safety net for medication adherence
- No need to manually notify family members
- Reduces anxiety about forgetting doses

### For Family Members
- Immediate notification of missed doses
- Detailed information to provide appropriate help
- Peace of mind knowing they'll be informed

### For Caregivers
- Professional, informative alerts
- Helps maintain medication compliance
- Supports remote care management

## Privacy and Security

- Only sends alerts to confirmed family members
- Uses secure SMTP connections
- No sensitive medical data in email subjects
- Respects user privacy preferences

## Future Enhancements

Potential improvements include:
- SMS notifications in addition to email
- Customizable alert timing (not just 1 hour)
- Integration with wearable devices
- Advanced analytics and reporting
- Machine learning for personalized reminders

## Troubleshooting

### Common Issues

1. **No emails being sent**
   - Check SMTP configuration
   - Verify email credentials
   - Check server logs for errors

2. **Duplicate alerts**
   - Check database for proper status updates
   - Verify scheduler isn't running multiple instances

3. **Missing family members**
   - Ensure family members have confirmed emails
   - Check family member active status

### Logs and Monitoring

The system logs important events:
- Missed dose detections
- Email sending attempts
- Scheduler start/stop events
- Error conditions

Check the server logs for detailed information about system operation.