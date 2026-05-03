"""
AfriHealth - AI-Powered Medical Triage System
Main entry point for the application
"""

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from datetime import datetime
from typing import Optional
import io
from urllib.parse import unquote

from watsonx_client import get_triage_analysis
from report import generate_doctor_summary_pdf
from cloudant_client import CloudantClient

app = FastAPI(title="AfriHealth Medical Triage")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Initialize Cloudant client
try:
    cloudant_client = CloudantClient()
    print("[OK] Cloudant database connected successfully")
except Exception as e:
    print(f"[WARNING] Could not connect to Cloudant: {str(e)}")
    print("   Analytics will use mock data")
    cloudant_client = None

# In-memory session storage (for demo purposes)
sessions = {}


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Display the landing page"""
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/health-tools", response_class=HTMLResponse)
async def health_tools(request: Request):
    """Display the health monitoring tools page"""
    return templates.TemplateResponse(
        request=request,
        name="health_tools.html",
        context={}
    )


@app.get("/intake", response_class=HTMLResponse)
async def intake_form(request: Request, demo: Optional[str] = None):
    """Display the patient intake form"""
    
    # Demo data presets
    demo_data = {
        "minor": {
            "name": "Sarah Johnson",
            "age": 28,
            "symptoms": "I've been experiencing a runny nose, mild sore throat, and occasional sneezing. No fever, and I can still go about my daily activities. Just feeling a bit under the weather.",
            "duration": "2 days"
        },
        "moderate": {
            "name": "Michael Chen",
            "age": 45,
            "symptoms": "Severe headache on the right side of my head, accompanied by sensitivity to light and occasional blurred vision. The pain is throbbing and gets worse with movement. I've also felt nauseous.",
            "duration": "3 days"
        },
        "urgent": {
            "name": "Robert Williams",
            "age": 62,
            "symptoms": "Sharp chest pain in the center of my chest that radiates to my left arm. I'm experiencing shortness of breath, sweating, and feeling lightheaded. The pain started suddenly about 30 minutes ago.",
            "duration": "30 minutes"
        }
    }
    
    context = {
        "request": request,
        "demo_data": demo_data.get(demo) if demo else None
    }
    return templates.TemplateResponse(request=request, name="intake.html", context=context)


@app.post("/analyze", response_class=HTMLResponse)
async def analyze_symptoms(
    request: Request,
    name: str = Form(...),
    age: int = Form(...),
    symptoms: str = Form(...),
    duration: str = Form(...)
):
    """Process the intake form and display triage results"""
    
    # Validate inputs
    if not name or not symptoms or not duration:
        raise HTTPException(status_code=400, detail="Please fill in all required fields to continue.")
    
    if len(symptoms) < 10:
        raise HTTPException(status_code=400, detail="Please provide more details about your symptoms (at least 10 characters).")
    
    try:
        # Get triage analysis from watsonx
        triage_result = get_triage_analysis(name, age, symptoms, duration)
        
        # Store in session (using a simple session ID based on timestamp)
        session_id = f"{name}_{datetime.now().timestamp()}"
        sessions[session_id] = {
            'patient_data': {
                'name': name,
                'age': age,
                'symptoms': symptoms,
                'duration': duration
            },
            'triage_result': triage_result
        }
        
        # Save to Cloudant database for analytics
        if cloudant_client:
            try:
                assessment_data = {
                    'session_id': session_id,
                    'patient_name': name,
                    'patient_age': age,
                    'symptoms': symptoms,
                    'duration': duration,
                    'urgency_level': triage_result.get('urgency_level', 'unknown'),
                    'care_recommendation': triage_result.get('care_recommendation', ''),
                    'timestamp': datetime.utcnow().isoformat()
                }
                cloudant_client.save_assessment(assessment_data)
                print(f"✅ Assessment saved to Cloudant: {session_id}")
            except Exception as e:
                print(f"⚠️ Warning: Could not save to Cloudant: {str(e)}")
        
        # Prepare data for template
        urgency = triage_result.get('urgency_level', 'unknown').lower()
        urgency_emoji = {
            'low': '',
            'medium': '',
            'high': ''
        }
        
        return templates.TemplateResponse(
            request=request,
            name="triage.html",
            context={
                "session_id": session_id,
                "patient": {
                    'name': name,
                    'age': age,
                    'symptoms': symptoms,
                    'duration': duration
                },
                "urgency": urgency,
                "urgency_emoji": urgency_emoji.get(urgency),
                "care_recommendation": triage_result.get('care_recommendation', 'N/A'),
                "doctor_summary": triage_result.get('doctor_summary', {}),
                "illness_prediction": triage_result.get('illness_prediction'),
                "blood_group_assessment": triage_result.get('blood_group_assessment'),
                "genotype_assessment": triage_result.get('genotype_assessment'),
                "heart_rate_assessment": triage_result.get('heart_rate_assessment'),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing symptoms: {str(e)}")


@app.get("/report/{session_id:path}")
async def download_report(session_id: str):
    """Generate and download PDF report"""
    
    # Decode URL-encoded session_id
    decoded_session_id = unquote(session_id)
    
    # Debug: print available sessions
    print(f"Requested session: {decoded_session_id}")
    print(f"Available sessions: {list(sessions.keys())}")
    
    if decoded_session_id not in sessions:
        raise HTTPException(
            status_code=404, 
            detail=f"Session not found: '{decoded_session_id}'. Available: {list(sessions.keys())}"
        )
    
    session_data = sessions[decoded_session_id]
    patient = session_data['patient_data']
    triage_result = session_data['triage_result']
    
    try:
        # Generate PDF
        pdf_bytes = generate_doctor_summary_pdf(
            patient_name=patient['name'],
            patient_age=patient['age'],
            symptoms=patient['symptoms'],
            duration=patient['duration'],
            triage_data=triage_result
        )
        
        # Create filename
        filename = f"AfriHealth_Report_{patient['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        # Return PDF as streaming response
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"[ERROR] Report generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Unable to generate report at this time. Please try again later.")


@app.get("/analytics", response_class=HTMLResponse)
async def analytics_dashboard(request: Request):
    """Display analytics dashboard"""
    # Get real-time analytics from Cloudant
    if cloudant_client:
        try:
            analytics_data = cloudant_client.get_analytics_data()
            print("✅ Retrieved real-time analytics from Cloudant")
        except Exception as e:
            print(f"⚠️ Error getting analytics: {str(e)}")
            analytics_data = _get_mock_analytics()
    else:
        # Fallback to mock data if Cloudant is not available
        analytics_data = _get_mock_analytics()
    
    return templates.TemplateResponse(
        request=request,
        name="analytics.html",
        context={"analytics": analytics_data}
    )


def _get_mock_analytics():
    """Return mock analytics data as fallback"""
    return {
        "total_assessments": 1247,
        "assessment_change": 23,
        "avg_response_time": 2.3,
        "accuracy_rate": 95,
        "active_users": 342,
        "user_growth": 18,
        "urgency_distribution": {
            "low": 45,
            "medium": 35,
            "high": 20
        },
        "urgency_counts": {
            "low": 561,
            "medium": 437,
            "high": 249
        },
        "daily_trends": [
            {"day": "Mon", "count": 156, "percentage": 70},
            {"day": "Tue", "count": 189, "percentage": 85},
            {"day": "Wed", "count": 223, "percentage": 100},
            {"day": "Thu", "count": 198, "percentage": 89},
            {"day": "Fri", "count": 167, "percentage": 75},
            {"day": "Sat", "count": 134, "percentage": 60},
            {"day": "Sun", "count": 180, "percentage": 81}
        ]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "AfriHealth Medical Triage"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


# ============================================================================
# RUN APPLICATION
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
