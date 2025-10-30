# Health Lens 💊

AI-powered medication management app with family care features.

## Features

- 🤖 **AI Pill Scanner** - Scan pills using Gemini AI for instant identification
- 📋 **Prescription Scanner** - Extract medications from prescription images
- ⏰ **Smart Reminders** - Never miss a dose with intelligent notifications
- 👨‍👩‍👧‍👦 **Family Care** - Manage medications for your entire family
- 📊 **Adherence Tracking** - Monitor medication compliance and streaks
- 🌙 **Dark Mode** - Easy on the eyes, day or night
- 📱 **Mobile Responsive** - Works perfectly on all devices

## Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: React (via Babel in-browser)
- **Database**: SQLite
- **AI**: Google Gemini API
- **Styling**: Tailwind CSS
- **Icons**: Lucide React

## Setup

### Prerequisites

- Python 3.8+
- pip
- Google Gemini API key (optional, for AI features)

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd HealthApp_Gemini
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables (optional):
```bash
# Create a .env file
echo "GEMINI_API_KEY=your_api_key_here" > .env
```

5. Run the app:
```bash
python run_app.py
```

6. Open your browser to `http://localhost:5000`

## Configuration

### Gemini AI (Optional)
To enable AI pill scanning and prescription analysis:
1. Get an API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Set the `GEMINI_API_KEY` environment variable
3. Restart the app

Without the API key, the app runs in demo mode with sample data.

### Email Notifications (Optional)
Configure email settings in your environment:
```bash
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_app_password
```

## Project Structure

```
HealthApp_Gemini/
├── src/
│   ├── backend/
│   │   ├── models/          # Database models
│   │   ├── routes/          # API endpoints
│   │   ├── services/        # Business logic (AI, email)
│   │   └── utils/           # Helper functions
│   └── frontend/
│       ├── static/          # Icons, images
│       └── templates/       # HTML templates
├── run_app.py              # Application entry point
├── requirements.txt        # Python dependencies
└── README.md
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Create new account
- `POST /api/auth/login` - Login
- `POST /api/auth/logout` - Logout

### Medications
- `GET /api/medications` - Get all medications
- `POST /api/medications` - Add medication
- `DELETE /api/medications/<id>` - Remove medication
- `POST /api/medications/dose-taken` - Mark dose as taken

### Scanner
- `POST /api/scan/pill` - Scan pill image
- `POST /api/scan/pill-by-name` - Search pill by name
- `POST /api/scan/prescription` - Scan prescription

### Family
- `GET /api/family/members` - Get family members
- `POST /api/family/members` - Add family member
- `GET /api/family/members/<id>` - Get member details
- `DELETE /api/family/members/<id>` - Remove member

## Features in Detail

### Manual Medication Entry
Add medications manually with:
- Name and dosage
- Frequency (once daily, twice daily, etc.)
- Multiple time slots per day
- Custom instructions

### Scan Confirmation
When scanning pills or prescriptions:
- Select frequency (how many times per day)
- Set individual times for each dose
- Review before adding

### Family Care Network
- Add family members with email verification
- Access code system for secure connections
- View family member medication schedules
- Track adherence for loved ones

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License.

## Acknowledgments

- Google Gemini AI for pill identification
- Lucide for beautiful icons
- Tailwind CSS for styling
- Flask community

## Support

For issues or questions, please open an issue on GitHub.

---

Made with ❤️ for better medication management
