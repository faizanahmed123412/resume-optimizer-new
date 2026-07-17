import streamlit as st
import os
import json
import fitz  # PyMuPDF
import re
import subprocess
import tempfile
from pathlib import Path
from supabase import create_client, Client
from dotenv import load_dotenv
from google import genai
from google.genai import types
from templates import template_dict

# --- Load Environment Variables ---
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
    """Saves or updates the user's Master JSON safely avoiding unique constraint errors."""
    try:
        # Check if user already exists
        existing = supabase.table("profiles").select("user_id").eq("user_id", user_id).execute()
        
        if existing.data:
            # Update existing profile
            supabase.table("profiles").update({"master_profile": profile_json}).eq("user_id", user_id).execute()
        else:
            # Insert new profile
            supabase.table("profiles").insert({"user_id": user_id, "master_profile": profile_json}).execute()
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
def delete_master_profile_from_db(user_id: str):
    """Clears the user's master profile by wiping the data (bypassing DELETE restrictions)."""
    try:
        # We use UPDATE instead of DELETE because Supabase blocks hard deletions by default
        supabase.table("profiles").update({"master_profile": {}}).eq("user_id", user_id).execute()
        return True
    except Exception as e:
        st.error(f"Error clearing profile: {e}")
        return False
def update_master_profile(resume_text: str, existing_profile: dict = None) -> dict:
    """Extracts data from a new resume and intelligently merges it with the existing profile."""
    
    if existing_profile:
        system_instruction = f"""
        You are an expert data aggregator. I am providing an EXISTING Master Profile (in JSON) and NEW Resume Text.
        Update the Master Profile by merging in any NEW skills, projects, education, or work experience found in the Resume Text.
        
        CRITICAL RULES:
        1. Do NOT delete existing data. Only add to it.
        2. Prevent duplicate entries. If a project or job is already in the JSON, do not add it again (but you may combine descriptions if the new text has better details).
        3. Merge new skills into the existing arrays without repeating them.
        
        EXISTING MASTER PROFILE:
        {json.dumps(existing_profile, indent=2)}
        """
    else:
        system_instruction = "You are an expert data extractor. Parse the following resume text and extract all relevant information."

    prompt = f"""
    {system_instruction}
    
    The output MUST be a strict JSON object matching this exact structure perfectly:
    {{
        "personal_info": {{"name": "", "email": "", "phone": "", "location": "", "links": [{{"name": "", "url": ""}}]}},
        "education": [{{"degree": "", "institution": "", "graduation_year": "", "cgpa_or_grade": ""}}],
        "skills": {{"languages": [], "frameworks_and_tools": [], "soft_skills": []}},
        "work_experience": [{{"role": "", "company": "", "duration": "", "bullet_points": []}}],
        "projects": [{{"title": "", "role_or_context": "", "duration": "", "description": "", "technologies_used": []}}],
        "achievements": [],
        "certifications": []
    }}
    
    NEW RESUME TEXT TO PROCESS:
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

def generate_templated_resume(master_profile: dict, cleaned_template: str, job_description: str = "") -> str:
    tailoring_instructions = ""
    if job_description.strip():
        tailoring_instructions = f"""
        CRITICAL TAILORING INSTRUCTIONS:
        A target Job Description has been provided below. You must subtly optimize the JSON data before injecting it:
        - Reorder the 'Skills' lists so that technologies mentioned in the Job Description appear first.
        - Emphasize keywords in the project descriptions that align with the Job Description requirements.
        - Maintain absolute factual accuracy. Do NOT invent skills or experiences the user does not have.
        
        JOB DESCRIPTION:
        {job_description}
        """

    prompt = f"""
    You are an expert LaTeX formatter. I am providing a Master Profile in JSON format and a LaTeX template.
    Your job is to inject the data from the JSON into the correct placeholders in the template.
    
    RULES:
    1. Replace placeholders like <USER_NAME>, <EDUCATION_BLOCK>, etc., with the exact data from the JSON.
    2. For <LINKS_BLOCK>, iterate through the links array. Format each link exactly like this: \href{{{{url}}}}{{{{name}}}}. Separate multiple links with a vertical bar.
    3. Format lists strictly according to the custom LaTeX item commands defined in the template.
    4. Do NOT hallucinate any information. Omit missing fields cleanly.
    5. Output ONLY the raw, compilable LaTeX code. Do not wrap it in markdown blockquotes.
    
    {tailoring_instructions}
    
    MASTER PROFILE:
    {json.dumps(master_profile, indent=2)}
    
    CLEANED LATEX TEMPLATE:
    {cleaned_template}
    """
    response = client.models.generate_content(model='gemini-3.1-flash-lite', contents=prompt)
    return response.text.replace("```latex", "").replace("```", "").strip()

def generate_cover_letter(master_profile: dict, job_description: str) -> str:
    cover_letter_template = r"""
\documentclass[11pt, letterpaper]{letter}
\usepackage[margin=1in]{geometry}
\usepackage{hyperref}

\signature{<USER_NAME>}
\address{<USER_LOCATION> \\ \href{mailto:<USER_EMAIL>}{<USER_EMAIL>} \\ <USER_PHONE>}

\begin{document}
\begin{letter}{Hiring Team \\ <COMPANY_NAME> \\ <COMPANY_LOCATION>}

\opening{Dear Hiring Manager,}

<BODY_PARAGRAPHS>

\closing{Sincerely,}

\end{letter}
\end{document}
"""

    prompt = f"""
    You are an expert career strategist. Write a highly persuasive, 3-paragraph cover letter based on the provided Master Profile and Job Description.
    
    RULES:
    1. Align my strongest projects and skills with the job description. Do not hallucinate experiences I do not have.
    2. Fill in the LaTeX template provided. Replace <USER_NAME>, <USER_LOCATION>, <USER_EMAIL>, and <USER_PHONE> using the Master Profile.
    3. Infer <COMPANY_NAME> and <COMPANY_LOCATION> from the Job Description. If they cannot be found, use "Hiring Company" and "City".
    4. <BODY_PARAGRAPHS> should be pure LaTeX text. Use standard paragraph breaks (blank lines) between the three paragraphs.
    5. Output ONLY the raw, compilable LaTeX code. Do not wrap in markdown blocks.
    
    LATEX TEMPLATE:
    {cover_letter_template}
    
    MASTER PROFILE:
    {json.dumps(master_profile, indent=2)}
    
    JOB DESCRIPTION:
    {job_description}
    """
    response = client.models.generate_content(model='gemini-3.1-flash-lite', contents=prompt)
    return response.text.replace("```latex", "").replace("```", "").strip()

def compile_latex_to_pdf(latex_code: str):
    with tempfile.TemporaryDirectory() as tempdir:
        tex_path = os.path.join(tempdir, 'resume.tex')
        with open(tex_path, 'w', encoding='utf-8') as f:
            f.write(latex_code)
        
        try:
            subprocess.run(
                ['pdflatex', '-interaction=nonstopmode', 'resume.tex'],
                cwd=tempdir, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            pdf_path = os.path.join(tempdir, 'resume.pdf')
            if os.path.exists(pdf_path):
                with open(pdf_path, 'rb') as f:
                    return f.read()
            return None
        except FileNotFoundError:
            st.info("☁️ Local PDF compiler not found. Download the .tex source below. (PDF generation will activate automatically once deployed to Streamlit Cloud).")
            return None
        except subprocess.CalledProcessError:
            st.error("LaTeX Compilation Error. The generated code had a syntax issue.")
            return None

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
                st.rerun()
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
def main_dashboard():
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
        st.session_state.session = None
        st.rerun()
        
    st.markdown("---")
    
    user_id = st.session_state.user.id
    saved_profile = get_master_profile_from_db(user_id)
    
    if saved_profile:
        st.success("✅ Master Profile loaded from secure vault.")
        with st.expander("View Saved Profile Data"):
            st.json(saved_profile)
        # Delete button    
        if st.button("🗑️ Delete Master Profile", type="primary"):
            if delete_master_profile_from_db(user_id):
                st.success("Profile deleted! You can now start fresh.")
                st.rerun() # Instantly refreshes the page to show the empty state    
    else:
        st.info("No Master Profile found. Please upload your resumes to build your profile.")

    st.markdown("### 📥 Update Master Profile")
    uploaded_file = st.file_uploader("Upload a PDF Resume to extract data", type=["pdf"])
    
    if uploaded_file is not None:
        if st.button("Extract & Save to Vault"):
            with st.spinner("Reading PDF and extracting data via Gemini..."):
                try:
                    pdf_document = fitz.open(stream=uploaded_file.read(), filetype="pdf")
                    resume_text = ""
                    for page in pdf_document:
                        resume_text += page.get_text()
                        for link in page.get_links():
                            if 'uri' in link:
                                resume_text += f"\nEmbedded URL Found: {link['uri']}"
                    
                    # 2. Merge new PDF text with the existing saved_profile via Gemini
                    updated_json = update_master_profile(resume_text, saved_profile)
                    
                    # 3. Save the newly merged profile back to Supabase
                    success = save_master_profile_to_db(user_id, updated_json)
                    
                    if success:
                        st.success("Data successfully extracted and securely saved!")
                        st.balloons()
                        st.rerun()
                except Exception as e:
                    st.error(f"An error occurred during extraction: {e}")
                    
    st.markdown("---")
    st.markdown("### 🎯 Tailor to a Job (Optional)")
    job_description = st.text_area("Paste the target Job Description here", height=150, help="Required for Cover Letters. Also used by the AI to reorder your Resume skills and highlight relevant keywords.")
    
    st.markdown("### ⚙️ Document Settings")
    include_exp = st.toggle("Include Work Experience Section", value=False, help="Turn off to allocate more page space to Projects and Education.")
    template_choice = st.selectbox("Choose your Resume Style", list(template_dict.keys()))

    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Generate Resume PDF", use_container_width=True):
            if not saved_profile:
                st.error("Please upload a resume to build your Master Profile first.")
            else:
                with st.spinner("Compiling Resume via AI..."):
                    try:
                        raw_template = template_dict[template_choice]
                        cleaned_template = clean_template_boundaries(raw_template, saved_profile, include_exp)
                        final_latex = generate_templated_resume(saved_profile, cleaned_template, job_description)
                        st.success("Resume mapped successfully!")
                        
                        pdf_file = compile_latex_to_pdf(final_latex)
                        if pdf_file:
                            st.download_button("Download PDF Resume", data=pdf_file, file_name="Optimized_Resume.pdf", mime="application/pdf", use_container_width=True)
                        else:
                            st.download_button("Download .tex Source", data=final_latex, file_name="Optimized_Resume.tex", mime="text/plain", use_container_width=True)
                            
                        with st.expander("View Raw Resume Code"):
                            st.code(final_latex, language="latex")
                    except Exception as e:
                        st.error(f"Generation failed: {e}")

    with col2:
        if st.button("Generate Cover Letter", use_container_width=True):
            if not saved_profile:
                st.error("Please upload a resume first.")
            elif not job_description.strip():
                st.warning("⚠️ You must paste a Job Description above to generate a Cover Letter!")
            else:
                with st.spinner("Drafting Cover Letter..."):
                    try:
                        final_letter_latex = generate_cover_letter(saved_profile, job_description)
                        st.success("Cover Letter drafted!")
                        
                        pdf_letter = compile_latex_to_pdf(final_letter_latex)
                        if pdf_letter:
                            st.download_button("Download Letter PDF", data=pdf_letter, file_name="Cover_Letter.pdf", mime="application/pdf", use_container_width=True)
                        else:
                            st.download_button("Download Letter .tex", data=final_letter_latex, file_name="Cover_Letter.tex", mime="text/plain", use_container_width=True)
                            
                        with st.expander("View Raw Letter Code"):
                            st.code(final_letter_latex, language="latex")
                    except Exception as e:
                        st.error(f"Generation failed: {e}")

# --- App Routing ---
if st.session_state.user is None:
    login_screen()
else:
    main_dashboard()
