
#📄 AI Resume Architect

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://resume-optimizer-new-gzhi2ukzc4kvcfaboewah9.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Gemini API](https://img.shields.io/badge/AI-Google%20Gemini-orange.svg)](https://deepmind.google/technologies/gemini/)
[![Supabase](https://img.shields.io/badge/Database-Supabase-green.svg)](https://supabase.com/)

**AI Resume Architect** is a full-stack, AI-powered document generation platform designed to help candidates instantly tailor their resumes and cover letters to specific job descriptions. By parsing existing resumes into a secure database vault, the application utilizes Google's Gemini LLM to intelligently map user experiences into beautifully compiled, ATS-friendly LaTeX documents.

---

## 🚀 Live Demo
**Try the application here:** [AI Resume Architect - Live on Streamlit](https://resume-optimizer-new-gzhi2ukzc4kvcfaboewah9.streamlit.app/)

---

## ✨ Key Features
* **Intelligent Data Extraction:** Upload standard PDF resumes and leverage PyMuPDF combined with Gemini AI to accurately extract and structure your skills, education, and project experiences (including embedded hyperlinks) into a strict JSON schema.
* **Secure Cloud Vault:** User authentication and profile data are securely handled and stored using **Supabase** (PostgreSQL). Your Master Profile is safely saved and can be dynamically updated or wiped clean at any time.
* **Smart Job Tailoring:** Paste a target Job Description to automatically reorder your skills arrays and highlight relevant keywords in your project bullet points.
* **Dynamic Cover Letters:** Instantly draft highly persuasive, 3-paragraph cover letters perfectly aligned with both your Master Profile and the target job requirements.
* **Automated LaTeX Compilation:** The app dynamically injects JSON data into professional LaTeX templates and uses a background Linux compiler (`pdflatex`) to generate sleek, downloadable PDF documents instantly. 

---

## 🛠️ Tech Stack
* **Frontend/UI:** [Streamlit](https://streamlit.io/)
* **AI/LLM:** [Google GenAI (Gemini 3.1 Flash-Lite) ](https://ai.google.dev/)
* **Backend & Auth:** [Supabase](https://supabase.com/)
* **PDF Processing:** [PyMuPDF (fitz)](https://pymupdf.readthedocs.io/en/latest/)
* **Document Rendering:** LaTeX (`texlive-latex-base`)

---

## 💻 Local Installation & Setup

If you wish to run this application locally on your machine, follow these steps:

### 1. Clone the repository
```bash
git clone [https://github.com/your-username/resume-optimizer.git](https://github.com/your-username/resume-optimizer.git)
cd resume-optimizer

```

### 2. Install Python Dependencies

Ensure you have Python 3.9+ installed, then run:

```bash
pip install -r requirements.txt

```

### 3. Install a LaTeX Compiler (Required for local PDF generation)

* **Windows:** Install [MiKTeX](https://miktex.org/download)
* **Mac:** Install [MacTeX](https://www.tug.org/mactex/)
* **Linux:** `sudo apt-get install texlive-latex-base texlive-latex-extra texlive-fonts-recommended`

### 4. Set up Environment Variables

Create a `.env` file in the root directory of the project and add your API keys:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
GEMINI_API_KEY=your_google_gemini_api_key

```



### 5. Run the Application

```bash
streamlit run auth_app.py

```

## ☁️ Cloud Deployment Notes

This app is optimized for deployment on **Streamlit Community Cloud**.

* Python libraries are managed via `requirements.txt`.
* The LaTeX compiler is managed by providing a `packages.txt` file containing `texlive-latex-base`, `texlive-latex-extra`, `texlive-fonts-recommended`, and `texlive-fonts-extra` to install the required Linux rendering packages automatically.



## 📝 License
This project is open-source and available under the [Apache License 2.0](LICENSE).
