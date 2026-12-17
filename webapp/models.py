from django.db import models
from django.conf import settings

class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=100)
    Number = models.CharField(max_length=12)
    subject = models.CharField(max_length=200)
    message = models.TextField()



class Register(models.Model):
    name = models.CharField(max_length=100)
    username = models.CharField(max_length=100)
    email = models.EmailField()
    password = models.CharField(max_length=100)

    def __str__(self):
        return self.username

class Course(models.Model):
    title = models.CharField(max_length=200)
    instructor = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(
    upload_to='course_images/',
    blank=True,
    null=True
)
    progress = models.IntegerField(default=0)

    def __str__(self):
        return self.title


# ==========================================
# STUDENT COURSE ENROLLMENT
# ==========================================

class Enrollment(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="enrollments"
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="enrollments"
    )

    progress = models.PositiveIntegerField(default=0)

    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "course"],
                name="unique_student_course"
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.course.title}"


    
# ==========================================
# LEARNNEST QUIZ MANAGEMENT SYSTEM
# ==========================================

from django.conf import settings
from django.utils import timezone


class Quiz(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="quizzes"
    )

    title = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    total_questions = models.PositiveIntegerField(default=5)

    passing_percentage = models.PositiveIntegerField(default=40)

    duration_minutes = models.PositiveIntegerField(default=10)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Question(models.Model):

    OPTION_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name="questions"
    )

    question_text = models.TextField()

    option_a = models.CharField(max_length=300)
    option_b = models.CharField(max_length=300)
    option_c = models.CharField(max_length=300)
    option_d = models.CharField(max_length=300)

    correct_option = models.CharField(
        max_length=1,
        choices=OPTION_CHOICES
    )

    marks = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.question_text[:60]


class QuizAttempt(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quiz_attempts"
    )

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name="attempts"
    )

    started_at = models.DateTimeField(default=timezone.now)

    submitted_at = models.DateTimeField(null=True, blank=True)

    score = models.PositiveIntegerField(default=0)

    total_marks = models.PositiveIntegerField(default=0)

    percentage = models.FloatField(default=0)

    correct_answers = models.PositiveIntegerField(default=0)

    wrong_answers = models.PositiveIntegerField(default=0)

    is_passed = models.BooleanField(default=False)

    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title}"


class StudentAnswer(models.Model):

    OPTION_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]

    attempt = models.ForeignKey(
        QuizAttempt,
        on_delete=models.CASCADE,
        related_name="answers"
    )

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="student_answers"
    )

    selected_option = models.CharField(
        max_length=1,
        choices=OPTION_CHOICES
    )

    is_correct = models.BooleanField(default=False)

    marks_awarded = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['attempt', 'question'],
                name='unique_question_per_attempt'
            )
        ]

    def __str__(self):
        return f"{self.attempt.user.username} - Answer"


class Certificate(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="certificates"
    )

    attempt = models.OneToOneField(
        QuizAttempt,
        on_delete=models.CASCADE,
        related_name="certificate"
    )

    certificate_number = models.CharField(
        max_length=50,
        unique=True
    )

    issued_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.certificate_number


    