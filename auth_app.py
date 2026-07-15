import streamlit as st
import os
import json
import fitz  # PyMuPDF
import re
import subprocess
import tempfile
from templates import template_dict
from pathlib import Path
from supabase import create_client, Client
from dotenv import load_dotenv
from google import genai
from google.genai import types
from templates import template_dict
# --- Load Environment Variables ---
# Force it to look in the exact folder where the script is located
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

# --- Initialize Supabase ---
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# --- Initialize Gemini Client ---
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

# --- Session State Setup ---
if 'user' not in st.session_state:
    st.session_state.user = None

# --- Database Functions ---
def save_master_profile_to_db(user_id: str, profile_json: dict):
    """Saves or updates the user's Master JSON in the database securely."""
    try:
        # We use upsert so it updates the existing row if they upload new resumes
        data = supabase.table("profiles").upsert({
            "user_id": user_id, 
            "master_profile": profile_json
        }).execute()
        return True
    except Exception as e:
        st.error(f"Database error: {e}")
        return False

def get_master_profile_from_db(user_id: str):
    """Fetches the user's saved Master JSON."""
    try:
        response = supabase.table("profiles").select("master_profile").eq("user_id", user_id).execute()
        if response.data:
            return response.data[0]["master_profile"]
        return None
    except Exception as e:
        st.error(f"Error fetching profile: {e}")
        return None

# --- AI Extraction Function ---
def extract_resume_to_json(resume_text: str) -> dict:
    prompt = f"""
    You are an expert data extractor. Parse the following resume text and extract all 
    relevant information into a strict JSON object. Do not hallucinate. Preserve exact 
    technical parameters and metrics.
    
    The JSON output MUST perfectly match this exact structure:
    {{
        "personal_info": {{"name": "", "email": "", "phone": "", "location": "", "links": []}},
        "education": [{{"degree": "", "institution": "", "graduation_year": "", "cgpa_or_grade": ""}}],
        "skills": {{"languages": [], "frameworks_and_tools": [], "soft_skills": []}},
        "work_experience": [{{"role": "", "company": "", "duration": "", "bullet_points": []}}],
        "projects": [{{"title": "", "role_or_context": "", "duration": "", "description": "", "technologies_used": []}}],
        "achievements": [],
        "certifications": []
    }}
    
    Resume Text:
    {resume_text}
    """
    
    response = client.models.generate_content(
        model='gemini-3.1-flash-lite',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json", 
            temperature=0.0
        )
    )
    return json.loads(response.text)

def clean_template_boundaries(latex_template: str, master_profile: dict, include_exp_button: bool) -> str:
    clean_temp = latex_template
    
    if not include_exp_button or not master_profile.get("work_experience"):
        clean_temp = re.sub(r'\[EXP_START\].*?\[EXP_END\]', '', clean_temp, flags=re.DOTALL)
    else:
        clean_temp = re.sub(r'\[EXP_START\]|\[EXP_END\]', '', clean_temp)

    sections_map = {
        "achievements": (r'\[ACH_START\]', r'\[ACH_END\]'),
        "certifications": (r'\[CERT_START\]', r'\[CERT_END\]')
    }
    
    for json_key, (start_tag, end_tag) in sections_map.items():
        if not master_profile.get(json_key): 
            pattern = start_tag + r'.*?' + end_tag
            clean_temp = re.sub(pattern, '', clean_temp, flags=re.DOTALL)
        else:
            clean_temp = re.sub(start_tag + '|' + end_tag, '', clean_temp)
            
    return clean_temp
def compile_latex_to_pdf(latex_code: str):
    """Compiles LaTeX source code into a PDF using pdflatex via subprocess."""
    with tempfile.TemporaryDirectory() as tempdir:
        tex_path = os.path.join(tempdir, 'resume.tex')
        
        with open(tex_path, 'w', encoding='utf-8') as f:
            f.write(latex_code)
        
        try:
            # Runs pdflatex on the temp file
            subprocess.run(
                ['pdflatex', '-interaction=nonstopmode', 'resume.tex'],
                cwd=tempdir,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            pdf_path = os.path.join(tempdir, 'resume.pdf')
            if os.path.exists(pdf_path):
                with open(pdf_path, 'rb') as f:
                    return f.read()
            return None
            
        except subprocess.CalledProcessError as e:
            st.error("LaTeX Compilation Error. Please ensure MiKTeX or TeX Live is installed on your system.")
            return None
        except FileNotFoundError:
            st.error("Could not find 'pdflatex'. You must install a LaTeX compiler (like MiKTeX) on your Windows machine to generate PDFs.")
            return None
def generate_templated_resume(master_profile: dict, cleaned_template: str) -> str:
    """Uses Gemini to fill the LaTeX template with the JSON data."""
    prompt = f"""
    You are an expert LaTeX formatter. I am providing a Master Profile in JSON format and a LaTeX template.
    Your job is to inject the data from the JSON into the correct placeholders in the template.
    
    RULES:
    1. Replace placeholders like <USER_NAME>, <EDUCATION_BLOCK>, <WORK_EXPERIENCE_BLOCK>, etc., with the exact data from the JSON.
    2. For <LINKS_BLOCK>, format multiple links side-by-side using the template's standard delimiter.
    3. Format lists (like skills, projects, achievements) strictly according to the custom LaTeX item/subheading commands defined in the template's preamble.
    4. Do NOT hallucinate any information. If a JSON field is missing but required by a placeholder, omit it cleanly.
    5. Output ONLY the raw, compilable LaTeX code. Do not wrap it in markdown blockquotes.
    
    MASTER PROFILE:
    {json.dumps(master_profile, indent=2)}
    
    CLEANED LATEX TEMPLATE:
    {cleaned_template}
    """
    
    response = client.models.generate_content(
        model='gemini-3.1-flash-lite', 
        contents=prompt
    )
    
    # Strip any accidental markdown formatting
    clean_latex = response.text.replace("```latex", "").replace("```", "").strip()
    return clean_latex

# --- UI: Authentication Screen ---
def login_screen():
    st.title("🔐 Secure Resume Optimizer")
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        st.subheader("Welcome Back")
        login_email = st.text_input("Email", key="login_email")
        login_password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login"):
            try:
                response = supabase.auth.sign_in_with_password({"email": login_email, "password": login_password})
                st.session_state.user = response.user
                st.session_state.session = response.session
                st.rerun() # Refresh the app to show the main dashboard
            except Exception as e:
                st.error(f"Login failed: {e}")
                
    with tab2:
        st.subheader("Create an Account")
        signup_email = st.text_input("Email", key="signup_email")
        signup_password = st.text_input("Password", type="password", key="signup_password")
        if st.button("Sign Up"):
            try:
                response = supabase.auth.sign_up({"email": signup_email, "password": signup_password})
                st.success("Account created successfully! You can now log in.")
            except Exception as e:
                st.error(f"Signup failed: {e}")

# --- UI: Main Dashboard ---
# --- UI: Main Dashboard ---
def main_dashboard():
    # --- RESTORE DATABASE SECURITY TOKEN ---
    if 'session' in st.session_state and st.session_state.session:
        supabase.auth.set_session(
            st.session_state.session.access_token, 
            st.session_state.session.refresh_token
        )

    st.title("📄 AI Resume Architect")
    st.write(f"Logged in securely as: {st.session_state.user.email}")
    
    if st.button("Log Out"):
        supabase.auth.sign_out()
        st.session_state.user = None
        st.session_state.session = None # Clear the token
        st.rerun()
        
    st.markdown("---")
    
    # 1. Fetch their existing profile if they have one
    user_id = st.session_state.user.id
    saved_profile = get_master_profile_from_db(user_id)
    
    if saved_profile:
        st.success("✅ Master Profile loaded from secure vault.")
        with st.expander("View Saved Profile Data"):
            st.json(saved_profile)
    else:
        st.info("No Master Profile found. Please upload your resumes to build your profile.")

    st.markdown("### 📥 Update Master Profile")
    uploaded_file = st.file_uploader("Upload a PDF Resume to extract data", type=["pdf"])
    
    if uploaded_file is not None:
        if st.button("Extract & Save to Vault"):
            with st.spinner("Reading PDF and extracting data via Gemini..."):
                try:
                    # 1. Read PDF Text
                    pdf_document = fitz.open(stream=uploaded_file.read(), filetype="pdf")
                    resume_text = ""
                    for page in pdf_document:
                        resume_text += page.get_text()
                    
                    # 2. Extract JSON via Gemini
                    extracted_json = extract_resume_to_json(resume_text)
                    
                    # 3. Save to Supabase
                    success = save_master_profile_to_db(user_id, extracted_json)
                    
                    if success:
                        st.success("Data successfully extracted and securely saved!")
                        st.balloons()
                        st.rerun() # Refresh to show the newly saved profile
                except Exception as e:
                    st.error(f"An error occurred during extraction: {e}")
                    
    st.markdown("---")
    st.markdown("### ⚙️ Document Settings")

    # The manual override toggle
    include_exp = st.toggle("Include Work Experience Section", value=False, help="Turn off to allocate more page space to Projects and Education.")

    template_choice = st.selectbox(
        "Choose your Resume Style", 
        list(template_dict.keys())
    )

    if st.button("Generate Resume PDF"):
        if not saved_profile:
            st.error("Please upload a resume to build your Master Profile first.")
        else:
            with st.spinner("Compiling LaTeX via AI..."):
                try:
                    raw_template = template_dict[template_choice]
                    
                    # 1. Clean the boundaries
                    cleaned_template = clean_template_boundaries(raw_template, saved_profile, include_exp)
                    
                    # 2. Fill the template via Gemini
                    final_latex = generate_templated_resume(saved_profile, cleaned_template)
                    
                    st.success("LaTeX code successfully mapped!")
                    
                    # 3. Convert directly to PDF
                    with st.spinner("Compiling PDF..."):
                        pdf_file = compile_latex_to_pdf(final_latex)
                        
                    if pdf_file:
                        col1, col2 = st.columns(2)
                        with col1:
                            st.download_button(
                                label="Download PDF Resume",
                                data=pdf_file,
                                file_name="Optimized_Resume.pdf",
                                mime="application/pdf"
                            )
                        with col2:
                            st.download_button(
                                label="Download .tex Source Code",
                                data=final_latex,
                                file_name="Optimized_Resume.tex",
                                mime="text/plain"
                            )
                    else:
                        st.warning("PDF Compilation skipped. You can download the source file instead.")
                        st.download_button(
                            label="Download .tex Source Code",
                            data=final_latex,
                            file_name="Optimized_Resume.tex",
                            mime="text/plain"
                        )
                        
                    with st.expander("View Raw LaTeX Code"):
                        st.code(final_latex, language="latex")
                        
                except Exception as e:
                    st.error(f"Generation failed: {e}")
if st.session_state.user is None:
    login_screen()
else:
    main_dashboard()