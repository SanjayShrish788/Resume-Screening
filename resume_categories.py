"""
Characteristic skill sets for each resume category. This is the only
labeled signal the category classifier has — there's no real labeled
resume corpus here, so resume_classifier.py samples synthetic skill
combinations from these lists to train a TF-IDF text classifier that
predicts which category a candidate's *detected* skills best match.
"""

CATEGORY_SKILLS = {
    "AI Researcher": ["NLP", "Python", "PyTorch", "TensorFlow", "Deep Learning", "Reinforcement Learning"],
    "Data Scientist": ["Python", "Machine Learning", "Deep Learning", "SQL", "Data Analysis",
                        "Pandas", "NumPy", "Statistics", "Data Visualization"],
    "Machine Learning Engineer": ["Python", "Machine Learning", "Deep Learning", "TensorFlow",
                                   "PyTorch", "SQL", "Docker", "Kubernetes", "AWS", "MLOps"],
    "Data Engineer": ["Python", "SQL", "Spark", "Airflow", "Kafka", "AWS", "Docker", "ETL", "Hadoop"],
    "DevOps Engineer": ["Linux", "Docker", "Kubernetes", "AWS", "Jenkins", "Terraform",
                         "Python", "Networking", "CI/CD", "Ansible"],
    "Cybersecurity Analyst": ["Cybersecurity", "Ethical Hacking", "Linux", "Networking", "Penetration Testing"],
    "Software Engineer": ["C++", "Java", "React", "SQL", "Git", "REST API", "Microservices"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "React", "Node.js", "REST API", "MongoDB", "Express"],
    "UI/UX Designer": ["Figma", "Sketch", "Adobe XD", "Wireframing", "Prototyping", "User Research"],
}
