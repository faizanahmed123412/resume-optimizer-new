template_1_minimalist = r"""
\documentclass[letterpaper,11pt]{article}
\usepackage{latexsym}
\usepackage[empty]{fullpage}
\usepackage{titlesec}
\usepackage{marvosym}
\usepackage[usenames,dvipsnames]{color}
\usepackage{verbatim}
\usepackage{enumitem}
\usepackage[hidelinks]{hyperref}
\usepackage{fancyhdr}
\usepackage[english]{babel}
\usepackage{tabularx}
\input{glyphtounicode}

\pagestyle{fancy}
\fancyhf{} 
\fancyfoot{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}

\addtolength{\oddsidemargin}{-0.5in}
\addtolength{\evensidemargin}{-0.5in}
\addtolength{\textwidth}{1in}
\addtolength{\topmargin}{-.5in}
\addtolength{\textheight}{1.0in}

\urlstyle{same}
\raggedbottom
\raggedright
\setlength{\tabcolsep}{0in}

\titleformat{\section}{\vspace{-4pt}\scshape\raggedright\large}{}{0em}{}[\color{black}\titlerule \vspace{-5pt}]
\pdfgentounicode=1

\newcommand{\resumeItem}[1]{\item\small{#1 \vspace{-2pt}}}
\newcommand{\resumeSubheading}[4]{
  \vspace{-2pt}\item
    \begin{tabular*}{0.97\textwidth}[t]{l@{\extracolsep{\fill}}r}
      \textbf{#1} & #2 \\
      \textit{\small#3} & \textit{\small #4} \\
    \end{tabular*}\vspace{-7pt}
}
\renewcommand\labelitemii{$\vcenter{\hbox{\tiny$\bullet$}}$}
\newcommand{\resumeSubHeadingListStart}{\begin{itemize}[leftmargin=0.15in, label={}]}
\newcommand{\resumeSubHeadingListEnd}{\end{itemize}}
\newcommand{\resumeItemListStart}{\begin{itemize}}
\newcommand{\resumeItemListEnd}{\end{itemize}\vspace{-5pt}}

\begin{document}
\begin{center}
    \textbf{\Huge \scshape <USER_NAME>} \\ \vspace{1pt}
    \small <USER_PHONE> $|$ \href{mailto:<USER_EMAIL>}{\underline{<USER_EMAIL>}} $|$ <LINKS_BLOCK> $|$ <USER_LOCATION>
\end{center}

\section{Education}
  \resumeSubHeadingListStart
<EDUCATION_BLOCK>
  \resumeSubHeadingListEnd

\section{Technical Skills}
 \begin{itemize}[leftmargin=0.15in, label={}]
    \small{\item{
     <SKILLS_BLOCK>
    }}
 \end{itemize}

[EXP_START]
\section{Experience}
  \resumeSubHeadingListStart
<WORK_EXPERIENCE_BLOCK>
  \resumeSubHeadingListEnd
[EXP_END]

\section{Projects}
    \resumeSubHeadingListStart
<PROJECTS_BLOCK>
    \resumeSubHeadingListEnd

[ACH_START]
\section{Achievements}
  \resumeItemListStart
<ACHIEVEMENTS_BLOCK>
  \resumeItemListEnd
[ACH_END]

[CERT_START]
\section{Certifications}
  \resumeItemListStart
<CERTIFICATIONS_BLOCK>
  \resumeItemListEnd
[CERT_END]

\end{document}
"""

template_2_academic = r"""
\documentclass[11pt,a4paper,sans]{moderncv}
\moderncvstyle{banking}
\moderncvcolor{blue}
\usepackage[utf8]{inputenc}
\usepackage[scale=0.75]{geometry}

\name{<USER_NAME>}{}
\address{<USER_LOCATION>}
\phone[mobile]{<USER_PHONE>}
\email{<USER_EMAIL>}
<LINKS_BLOCK>

\begin{document}
\makecvtitle

\section{Education}
<EDUCATION_BLOCK>

\section{Technical Skills}
\begin{itemize}
<SKILLS_BLOCK>
\end{itemize}

[EXP_START]
\section{Experience}
<WORK_EXPERIENCE_BLOCK>
[EXP_END]

\section{Projects}
<PROJECTS_BLOCK>

[ACH_START]
\section{Achievements}
\begin{itemize}
<ACHIEVEMENTS_BLOCK>
\end{itemize}
[ACH_END]

[CERT_START]
\section{Certifications}
\begin{itemize}
<CERTIFICATIONS_BLOCK>
\end{itemize}
[CERT_END]

\end{document}
"""

template_3_dense = r"""
\documentclass[a4paper,20pt]{article}
\usepackage{latexsym}
\usepackage[empty]{fullpage}
\usepackage{titlesec}
\usepackage{marvosym}
\usepackage[usenames,dvipsnames]{color}
\usepackage{verbatim}
\usepackage{enumitem}
\usepackage[pdftex]{hyperref}
\usepackage{fancyhdr}

\pagestyle{fancy}
\fancyhf{} 
\fancyfoot{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}

\addtolength{\oddsidemargin}{-0.530in}
\addtolength{\evensidemargin}{-0.375in}
\addtolength{\textwidth}{1in}
\addtolength{\topmargin}{-.45in}
\addtolength{\textheight}{1in}

\urlstyle{rm}
\raggedbottom
\raggedright
\setlength{\tabcolsep}{0in}

\titleformat{\section}{\vspace{-10pt}\scshape\raggedright\large}{}{0em}{}[\color{black}\titlerule \vspace{-6pt}]

\newcommand{\resumeItem}[2]{\item\small{\textbf{#1}{: #2 \vspace{-2pt}}}}
\newcommand{\resumeSubheading}[4]{
  \vspace{-1pt}\item
    \begin{tabular*}{0.97\textwidth}{l@{\extracolsep{\fill}}r}
      \textbf{#1} & #2 \\
      \textit{#3} & \textit{#4} \\
    \end{tabular*}\vspace{-5pt}
}
\renewcommand{\labelitemii}{$\circ$}
\newcommand{\resumeSubHeadingListStart}{\begin{itemize}[leftmargin=*]}
\newcommand{\resumeSubHeadingListEnd}{\end{itemize}}
\newcommand{\resumeItemListStart}{\begin{itemize}}
\newcommand{\resumeItemListEnd}{\end{itemize}\vspace{-5pt}}

\begin{document}
\begin{tabular*}{\textwidth}{l@{\extracolsep{\fill}}r}
  \textbf{{\LARGE <USER_NAME>}} & Email: \href{mailto:<USER_EMAIL>}{<USER_EMAIL>}\\
  <LINKS_BLOCK> & Mobile:~~~<USER_PHONE> \\
  Location:~~~<USER_LOCATION> \\
\end{tabular*}

\section{~~Education}
  \resumeSubHeadingListStart
<EDUCATION_BLOCK>
  \resumeSubHeadingListEnd
    
\vspace{-5pt}
\section{Skills Summary}
    \resumeSubHeadingListStart
<SKILLS_BLOCK>
    \resumeSubHeadingListEnd
    
\vspace{-5pt}
[EXP_START]
\section{Experience}
  \resumeSubHeadingListStart
<WORK_EXPERIENCE_BLOCK>
  \resumeSubHeadingListEnd
[EXP_END]

\vspace{-5pt}
\section{Projects}
\resumeSubHeadingListStart
<PROJECTS_BLOCK>
\resumeSubHeadingListEnd

\vspace{-5pt}
[ACH_START]
\section{Honors and Awards}
\begin{description}[font=$\bullet$]
<ACHIEVEMENTS_BLOCK>
\end{description}
[ACH_END]

[CERT_START]
\vspace{-5pt}
\section{Certifications}
\begin{description}[font=$\bullet$]
<CERTIFICATIONS_BLOCK>
\end{description}
[CERT_END]

\end{document}
"""

template_4_sans = r"""
\documentclass[letterpaper,10pt]{article}
\usepackage{latexsym}
\usepackage[empty]{fullpage}
\usepackage{titlesec}
\usepackage{marvosym}
\usepackage[usenames,dvipsnames]{color}
\usepackage{verbatim}
\usepackage{enumitem}
\usepackage[hidelinks]{hyperref}
\usepackage{fancyhdr}
\usepackage[english]{babel}
\usepackage{tabularx}
\input{glyphtounicode}
\usepackage[sfdefault]{roboto}  

\pagestyle{fancy}
\fancyhf{}
\fancyfoot{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}

\addtolength{\oddsidemargin}{-0.5in}
\addtolength{\evensidemargin}{-0.5in}
\addtolength{\textwidth}{1in}
\addtolength{\topmargin}{-0.5in}
\addtolength{\textheight}{1.0in}

\urlstyle{same}
\raggedbottom
\raggedright
\setlength{\tabcolsep}{0in}

\titleformat{\section}{\Large\bfseries\scshape\raggedright}{}{0em}{}[\titlerule]
\pdfgentounicode=1

\newcommand{\resumeItem}[1]{\item\small{#1}}
\newcommand{\resumeSubheading}[4]{
\vspace{-1pt}\item
  \begin{tabular*}{0.97\textwidth}[t]{l@{\extracolsep{\fill}}r}
    \textbf{#1} & #2 \\
    \textit{#3} & \textit{#4} \\
  \end{tabular*}\vspace{-7pt}
}
\renewcommand\labelitemii{$\vcenter{\hbox{\tiny$\bullet$}}$}
\newcommand{\resumeSubHeadingList}{\begin{itemize}[leftmargin=0.15in, label={}]}
\newcommand{\resumeSubHeadingListEnd}{\end{itemize}}

\begin{document}
\begin{center}
  \textbf{\Huge <USER_NAME>} \\
  \vspace{4pt}
  \small <USER_PHONE> $|$ \href{mailto:<USER_EMAIL>}{<USER_EMAIL>} $|$ 
  <LINKS_BLOCK> $|$ <USER_LOCATION>
\end{center}

\section{Education}
\resumeSubHeadingList
<EDUCATION_BLOCK>
\resumeSubHeadingListEnd

\section{Technical Skills}
\resumeSubHeadingList
  \resumeItem{<SKILLS_BLOCK>}
\resumeSubHeadingListEnd

[EXP_START]
\section{Experience}
\resumeSubHeadingList
<WORK_EXPERIENCE_BLOCK>
\resumeSubHeadingListEnd
[EXP_END]

\section{Projects}
\resumeSubHeadingList
<PROJECTS_BLOCK>
\resumeSubHeadingListEnd

[ACH_START]
\section{Achievements}
\resumeSubHeadingList
<ACHIEVEMENTS_BLOCK>
\resumeSubHeadingListEnd
[ACH_END]

[CERT_START]
\section{Certifications}
\resumeSubHeadingList
<CERTIFICATIONS_BLOCK>
\resumeSubHeadingListEnd
[CERT_END]

\end{document}
"""

template_5_lato = r"""
\documentclass[letterpaper,11pt]{article}
\usepackage{fontawesome5}
\usepackage{latexsym}
\usepackage[empty]{fullpage}
\usepackage{titlesec}
\usepackage{marvosym}
\usepackage[usenames,dvipsnames]{color}
\usepackage{verbatim}
\usepackage{enumitem}
\usepackage[hidelinks]{hyperref}
\usepackage{fancyhdr}
\usepackage[english]{babel}
\usepackage{tabularx}
\input{glyphtounicode}
\usepackage[default]{lato}

\pagestyle{fancy}
\fancyhf{} 
\fancyfoot{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}

\addtolength{\oddsidemargin}{-0.5in}
\addtolength{\evensidemargin}{-0.5in}
\addtolength{\textwidth}{1in}
\addtolength{\topmargin}{-0.5in}
\addtolength{\textheight}{1.0in}
\urlstyle{same}
\raggedbottom
\raggedright
\setlength{\tabcolsep}{0in}

\titleformat{\section}{\vspace{-4pt}\scshape\raggedright\large}{}{0em}{}[\color{black}\titlerule\vspace{-5pt}]
\pdfgentounicode=1

\newcommand{\resumeItem}[1]{\item\small{{#1 \vspace{-2pt}}}}
\newcommand{\resumeSubheading}[4]{
  \vspace{-2pt}\item
    \begin{tabular*}{0.97\textwidth}[t]{l@{\extracolsep{\fill}}r}
      \textbf{#1} & #2 \\
      \textit{\small#3} & \textit{\small #4} \\
    \end{tabular*}\vspace{-7pt}
}
\newcommand{\resumeSubHeadingListStart}{\begin{itemize}[leftmargin=0.15in, label={}]}
\newcommand{\resumeSubHeadingListEnd}{\end{itemize}}
\newcommand{\resumeItemListStart}{\begin{itemize}}
\newcommand{\resumeItemListEnd}{\end{itemize}\vspace{-5pt}}

\begin{document}
\begin{center}
    \textbf{\Huge \scshape <USER_NAME>} \\ \vspace{5pt}
    \small <USER_PHONE> $|$ \href{mailto:<USER_EMAIL>}{\underline{<USER_EMAIL>}} $|$ 
    <LINKS_BLOCK> $|$ <USER_LOCATION>
\end{center}

\section{Education}
  \resumeSubHeadingListStart
<EDUCATION_BLOCK>
  \resumeSubHeadingListEnd

\section{Technical Skills}
 \begin{itemize}[leftmargin=0.15in, label={}]
    \small{\item{
     <SKILLS_BLOCK>
    }}
 \end{itemize}

[EXP_START]
\section{Experience}
  \resumeSubHeadingListStart
<WORK_EXPERIENCE_BLOCK>
  \resumeSubHeadingListEnd
[EXP_END]

\section{Projects}
    \resumeSubHeadingListStart
<PROJECTS_BLOCK>
    \resumeSubHeadingListEnd

[ACH_START]
\section{Achievements}
  \resumeItemListStart
<ACHIEVEMENTS_BLOCK>
  \resumeItemListEnd
[ACH_END]

[CERT_START]
\section{Certifications}
  \resumeItemListStart
<CERTIFICATIONS_BLOCK>
  \resumeItemListEnd
[CERT_END]

\end{document}
"""

template_dict = {
    "Tech Minimalist (Classic)": template_1_minimalist,
    "Academic CV (Northeastern)": template_2_academic,
    "Dense Engineering (xprilion)": template_3_dense,
    "Modern Sans-Serif (Roboto)": template_4_sans,
    "Modular Elegant (Lato)": template_5_lato
}