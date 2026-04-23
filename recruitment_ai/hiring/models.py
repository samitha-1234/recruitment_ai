from django.db import models

GENDER_CHOICES = [
    ("unspecified", "Unspecified"),
    ("female", "Female"),
    ("male", "Male"),
    ("nonbinary", "Non-binary / Other"),
]


class Job(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=False, null=False)
    required_skills = models.TextField(blank=True)
    min_experience_years = models.PositiveIntegerField(default=0)
    education_requirements = models.CharField(max_length=200, blank=True)
    responsibilities = models.TextField(blank=True)
    industry = models.CharField(max_length=120, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    # 🔹 NEW FIELD: Recruiter can adjust this anytime
    threshold = models.FloatField(default=0.7, help_text="Minimum similarity score required to shortlist")

    def __str__(self):
        return self.title



class Candidate(models.Model):
    # Basic Info
    full_name = models.CharField(max_length=200, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=32, blank=True, null=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, default="unspecified")

    # Resume Upload + Extracted Text
    resume = models.FileField(upload_to="resumes/", blank=True, null=True)
    resume_text = models.TextField(blank=True, null=True)

    # Extracted Information
    skills = models.TextField(blank=True)
    experience_years = models.FloatField(default=0.0)
    experience = models.TextField(blank=True, null=True)  # raw extracted experience section
    education = models.CharField(max_length=200, blank=True)
    certifications = models.TextField(blank=True)
    achievements = models.TextField(blank=True)

    # Optional
    salary_expectation = models.FloatField(null=True, blank=True)
    cover_letter = models.TextField(blank=True)

    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name or f"Candidate #{self.pk}"


class MatchResult(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    similarity = models.FloatField(default=0.0)  # cosine similarity (0..1)
    prob_fit = models.FloatField(default=0.0)  # placeholder for DL probability
    shortlisted = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("job", "candidate")
        ordering = ["-similarity"]
