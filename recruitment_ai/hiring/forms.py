from django import forms
from .models import Job, Candidate

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "title",
            "description",
            "required_skills",
            "min_experience_years",
            "education_requirements",
            "responsibilities",
            "industry",
            "threshold",
        ]

class CandidateResumeForm(forms.ModelForm):
    class Meta:
        model = Candidate
        fields = ["full_name", "email", "resume"]
