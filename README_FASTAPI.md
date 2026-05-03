# AfriHealth - AI-Powered Medical Triage System

## Overview
AfriHealth is an enterprise-grade medical triage system powered by IBM watsonx.ai. It provides instant, accurate symptom analysis and care recommendations, helping patients get the right care at the right time while reducing healthcare costs and ER overcrowding.

## Key Features
- **AI-Powered Triage**: Leverages IBM watsonx.ai Llama 3.3 70B model for accurate symptom analysis
- **Professional Landing Page**: Comprehensive value proposition and feature showcase
- **Analytics Dashboard**: Real-time metrics and performance insights
- **Demo Mode**: Pre-configured examples for presentations
- **PDF Reports**: Professional medical summaries for healthcare providers
- **Responsive Design**: Optimized for desktop, tablet, and mobile devices
- **HIPAA-Ready**: Security-first architecture with data protection

## Architecture
- **Backend**: FastAPI (Python web framework)
- **Frontend**: HTML5, CSS3, JavaScript (No frameworks - pure performance)
- **AI Engine**: IBM watsonx.ai (Llama 3.3 70B model)
- **PDF Generation**: FPDF2
- **Deployment**: Cloud-native, horizontally scalable

## Project Structure
```
AfriHealth/
├── main.py                 # FastAPI application
├── watsonx_client.py       # IBM watsonx.ai client
├── report.py               # PDF report generation
├── prompts.py              # AI prompts
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables
├── templates/              # HTML templates
│   ├── intake.html        # Patient intake form
│   └── triage.html        # Triage results page
└── static/                 # Static assets
    ├── css/
    │   └── style.css      # Stylesheet
    └── js/
        └── script.js      # Client-side JavaScript
```

## Setup Instructions

### 1. Install Dependencies
```bash
cd AfriHealth
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Ensure your `.env` file contains:
```
WATSONX_API_KEY=your_ibm_cloud_api_key
WATSONX_PROJECT_ID=your_watson_studio_project_id
WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

### 3. Run the Application
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Access the Application
Open your browser and navigate to:
```
http://localhost:8000
```

## API Endpoints

### GET /
- **Description**: Display professional landing page
- **Response**: HTML page with features, impact metrics, and demo links

### GET /intake
- **Description**: Display patient intake form
- **Query Parameters**:
  - `demo` (optional): Pre-fill with demo data (values: minor, moderate, urgent)
- **Response**: HTML page

### POST /analyze
- **Description**: Analyze patient symptoms and return triage results
- **Form Data**:
  - `name` (string): Patient name
  - `age` (integer): Patient age
  - `symptoms` (string): Symptom description (minimum 10 characters)
  - `duration` (string): Duration of symptoms
- **Response**: HTML page with triage results
- **Processing Time**: < 3 seconds

### GET /report/{session_id}
- **Description**: Download PDF report for a session
- **Response**: PDF file download
- **Note**: Session ID is URL-decoded automatically

### GET /analytics
- **Description**: Display analytics dashboard
- **Response**: HTML page with real-time metrics and charts

### GET /health
- **Description**: Health check endpoint
- **Response**: JSON status

## Features

### 1. Professional Landing Page
- Compelling value proposition
- Feature showcase with icons
- Real-world impact metrics
- How it works section
- Demo scenarios
- Call-to-action sections

### 2. Patient Intake Form
- Clean, responsive form design
- Real-time validation with character counter
- Loading states during analysis
- Demo mode with pre-filled data
- Accessibility-focused design

### 3. Triage Results
- Color-coded urgency levels (Low, Medium, High)
- Animated urgency badges
- Detailed clinical summary
- Care recommendations
- Warning signs and red flags
- Follow-up instructions
- Collapsible sections for better UX

### 4. PDF Report Generation
- Professional doctor summary report
- Downloadable PDF format
- Includes all triage information
- Color-coded urgency indicators
- Clinical formatting

### 5. Analytics Dashboard
- Real-time usage metrics
- Urgency level distribution charts
- Assessment trend analysis
- System performance indicators
- Key insights and recommendations
- Responsive sidebar navigation

### 6. Demo Mode
- Three pre-configured scenarios:
  - Low urgency (minor cold)
  - Medium urgency (severe headache)
  - High urgency (chest pain)
- Perfect for presentations and testing

## IBM Cloud Services Used

### IBM watsonx.ai
- **Model**: meta-llama/llama-3-1-70b-instruct
- **Service**: Watson Machine Learning (WML)
- **Purpose**: AI-powered symptom analysis and triage

All processing happens on IBM Cloud infrastructure. No external AI services are used.

## Development

### Running in Development Mode
```bash
uvicorn main:app --reload
```

### Running in Production
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Security Notes
- Session data is stored in-memory (for demo purposes)
- For production, implement proper session management with Redis or database
- Add authentication and authorization as needed
- Use HTTPS in production
- Validate and sanitize all user inputs

## Differences from Streamlit Version
1. **Frontend**: Custom HTML/CSS/JS instead of Streamlit components
2. **Session Management**: In-memory dictionary instead of Streamlit session state
3. **Routing**: FastAPI routes instead of Streamlit page navigation
4. **Deployment**: Standard ASGI deployment instead of Streamlit Cloud

## Browser Compatibility
- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers supported

## Troubleshooting

### Port Already in Use
```bash
# Use a different port
uvicorn main:app --port 8001
```

### Module Not Found
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### watsonx.ai Connection Issues
- Verify your API key in `.env`
- Check your project ID
- Ensure you have access to the Llama model in your IBM Cloud account

## License
This is a demo application for IBM Hackathon.

## Disclaimer
This system provides preliminary assessments and should not replace professional medical advice.
