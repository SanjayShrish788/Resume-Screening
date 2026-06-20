"""
A broad gazetteer of technical skills used to NLP-extract required skills
out of a free-text job description, so a company can paste a job posting
instead of hand-typing a comma-separated skill list. Matching itself is
the same phrase-detection logic used everywhere else (resume_parser.extract_skills).
"""

SKILL_VOCABULARY = [
    # Languages
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Rust", "Ruby", "PHP",
    "Swift", "Kotlin", "Scala", "R", "MATLAB", "SQL", "HTML", "CSS", "Bash",
    # Frameworks / libraries
    "React", "Angular", "Vue", "Django", "Flask", "FastAPI", "Spring", "Spring Boot",
    "Node.js", "Express", "Next.js", "TensorFlow", "PyTorch", "Keras", "Scikit-learn",
    "Pandas", "NumPy", "jQuery", "Bootstrap", "Tailwind",
    # Data / ML / AI
    "Machine Learning", "Deep Learning", "NLP", "Computer Vision", "Data Analysis",
    "Data Science", "Data Engineering", "MLOps", "Statistics", "Data Visualization",
    "Reinforcement Learning", "Generative AI", "LLM",
    # Databases
    "MySQL", "PostgreSQL", "MongoDB", "Redis", "Oracle", "SQLite", "Cassandra",
    "Elasticsearch", "DynamoDB", "Firebase",
    # Cloud / DevOps
    "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Jenkins", "Terraform", "Ansible",
    "CI/CD", "Linux", "Git", "GitHub Actions", "Networking", "Nginx",
    # Security
    "Cybersecurity", "Ethical Hacking", "Penetration Testing",
    # Other tools / concepts
    "REST API", "GraphQL", "Microservices", "Agile", "Scrum", "Spark", "Hadoop",
    "Airflow", "Kafka", "ETL", "Tableau", "Power BI", "Excel", "Jira",
    # Design
    "Figma", "Sketch", "Adobe XD", "Wireframing", "Prototyping", "User Research",
]
