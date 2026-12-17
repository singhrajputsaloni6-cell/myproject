from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.utils import timezone
from django.views.decorators.http import require_POST
import uuid
from .models import (
    Contact,
    Register,
    Course,
    Enrollment,
    Quiz,
    Question,
    QuizAttempt,
    StudentAnswer,
    Certificate
)


def index(request):
    return render(request, 'index.html')


def About(request):
    return render(request, 'About.html')


def Tutors(request):
    return render(request, 'Tutors.html')


def blog(request):
    return render(request, 'Blog.html')


def Courses(request):

    courses = Course.objects.all().order_by('id')

    return render(
        request,
        'Courses.html',
        {
            'courses': courses
        }
    )

@login_required(login_url="login")
@require_POST
def enroll_course(request, course_id):

    course = get_object_or_404(Course, id=course_id)

    enrollment, created = Enrollment.objects.get_or_create(
        user=request.user,
        course=course
    )

    if created:
        messages.success(
            request,
            f"You have successfully enrolled in {course.title}!"
        )
    else:
        messages.info(
            request,
            "You are already enrolled in this course."
        )

    return redirect("my-course")



def contact(request):
    if request.method == "POST":

        name = request.POST.get("name")
        email = request.POST.get("email")
        Number = request.POST.get("Number")
        subject = request.POST.get("subject")
        message = request.POST.get("message")

        Contact.objects.create(
            name=name,
            email=email,
            Number=Number,
            subject=subject,
            message=message
        )

    return render(request, 'Contact.html')

#data show 
def Contactdata(request):

    students=Contact.objects.all() 

    return render(request,"Contactdata.html",{
        "students":students
    })


# Delete Contact
def DeleteContact(request, id):
    data = Contact.objects.get(id=id)
    data.delete()
    return redirect("contactdata")

def FAQ(request):
    return render(request, 'FAQ.html')


"""def register(request):
    if request.method == "POST":
        name = request.POST.get("name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        Register.objects.create(
            name=name,
            username=username,
            email=email,
            password=password
        )
        return redirect("RegisterData")

    return render(request, "register.html")"""
def register(request):
    if request.method == "POST":
        name = request.POST.get("name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        # Check username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return render(request, "register.html")

        # Create Django User
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        # Store full name
        user.first_name = name
        user.save()

        messages.success(request, "Registration successful! Please login.")
        return redirect("login")

    return render(request, "register.html")

#data show register

def RegisterData(request):
    data = Register.objects.all()
    return render(request, "RegisterData.html",{
        "data":data
    })

def login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            auth_login(request, user)
            return redirect("dashboard")

        messages.error(request, "Invalid username or password.")

    return render(request, "Login.html")
   


@login_required(login_url="login")
def dashboard(request):
    return render(request, "student/dashboard.html")
   

@login_required(login_url="login")
def my_course(request):

    enrollments = Enrollment.objects.filter(
        user=request.user
    ).select_related("course").order_by("-enrolled_at")

    return render(
        request,
        "student/my-course.html",
        {
            "enrollments": enrollments
        }
    )
 

# Quiz Page

# ==========================================
# LEARNNEST QUIZ MANAGEMENT SYSTEM
# ==========================================


# 1. Show Available Quizzes
@login_required(login_url="login")
def quiz(request):

    quizzes = Quiz.objects.filter(
        is_active=True
    ).select_related("course")

    return render(
        request,
        "student/quiz-list.html",
        {"quizzes": quizzes}
    )


# 2. Start Quiz
@login_required(login_url="login")
def start_quiz(request, quiz_id):

    selected_quiz = get_object_or_404(
        Quiz,
        id=quiz_id,
        is_active=True
    )

    if not selected_quiz.questions.exists():
        return render(
            request,
            "student/quiz-list.html",
            {
                "quizzes": Quiz.objects.filter(is_active=True),
                "error": "This quiz has no questions yet."
            }
        )

    attempt = QuizAttempt.objects.create(
        user=request.user,
        quiz=selected_quiz,
        total_marks=sum(
            question.marks
            for question in selected_quiz.questions.all()
        )
    )
   
    return redirect("take_quiz", attempt_id=attempt.id)


# 3. Display Quiz Questions
@login_required(login_url="login")
def take_quiz(request, attempt_id):

    attempt = get_object_or_404(
        QuizAttempt,
        id=attempt_id,
        user=request.user
    )

    if attempt.is_completed:
        return redirect("quiz_result", attempt_id=attempt.id)

    questions = attempt.quiz.questions.all()

    return render(
        request,
        "student/quiz.html",
        {
            "attempt": attempt,
            "quiz": attempt.quiz,
            "questions": questions
        }
    )


# 4. Submit Quiz and Calculate Result
@login_required(login_url="login")
@require_POST
def submit_quiz(request, attempt_id):

    with transaction.atomic():

        attempt = get_object_or_404(
            QuizAttempt.objects.select_for_update(),
            id=attempt_id,
            user=request.user
        )

        # Prevent duplicate submission
        if attempt.is_completed:
            return redirect(
                "quiz_result",
                attempt_id=attempt.id
            )

        questions = attempt.quiz.questions.all()

        score = 0
        correct = 0
        wrong = 0

        for question in questions:

            selected_option = request.POST.get(
                f"question_{question.id}"
            )

            # Save selected answer
            if selected_option in ["A", "B", "C", "D"]:

                is_correct = (
                    selected_option == question.correct_option
                )

                marks_awarded = (
                    question.marks if is_correct else 0
                )

                StudentAnswer.objects.create(
                    attempt=attempt,
                    question=question,
                    selected_option=selected_option,
                    is_correct=is_correct,
                    marks_awarded=marks_awarded
                )

                if is_correct:
                    score += question.marks
                    correct += 1
                else:
                    wrong += 1

            else:
                # Unanswered questions count as incorrect
                wrong += 1

        total_marks = sum(
            question.marks for question in questions
        )

        percentage = (
            (score / total_marks) * 100
            if total_marks > 0 else 0
        )

        attempt.score = score
        attempt.total_marks = total_marks
        attempt.percentage = round(percentage, 2)
        attempt.correct_answers = correct
        attempt.wrong_answers = wrong

        attempt.is_passed = (
            percentage >= attempt.quiz.passing_percentage
            and total_marks > 0
        )

        attempt.is_completed = True
        attempt.submitted_at = timezone.now()

        attempt.save()
        # Automatically generate certificate for passed students
    if attempt.is_passed:
      Certificate.objects.get_or_create(
        attempt=attempt,
        defaults={
            "user": attempt.user,
            "certificate_number": f"LN-{uuid.uuid4().hex[:12].upper()}"
        }
    )

    return redirect(
        "quiz_result",
        attempt_id=attempt.id
    )


# 5. Show Student Quiz Result
@login_required(login_url="login")
def quiz_result(request, attempt_id):

    attempt = get_object_or_404(
        QuizAttempt,
        id=attempt_id,
        user=request.user,
        is_completed=True
    )

    answers = attempt.answers.select_related(
        "question"
    ).all()

    return render(
        request,
        "student/quiz-result.html",
        {
            "attempt": attempt,
            "answers": answers
        }
    )
# ==========================================
# LEARNNEST CERTIFICATE VIEWS
# ==========================================

@login_required(login_url="login")
def my_certificates(request):

    certificates = Certificate.objects.filter(
        user=request.user
    ).select_related(
        "attempt__quiz__course"
    ).order_by("-issued_at")

    return render(
        request,
        "student/my-certificates.html",
        {
            "certificates": certificates
        }
    )


@login_required(login_url="login")
def view_certificate(request, certificate_id):

    certificate = get_object_or_404(
        Certificate.objects.select_related(
            "user",
            "attempt__quiz__course"
        ),
        id=certificate_id,
        user=request.user
    )

    return render(
        request,
        "student/certificate.html",
        {
            "certificate": certificate
        }
    )

@login_required(login_url="login")
def profile(request):
    return render(request, "student/profile.html")

@login_required(login_url="login")
def live_classes(request):
    return render(request, "student/live-classes.html")

@login_required(login_url="login")
def assignments(request):
    return render(request, "student/assignments.html")

@login_required(login_url="login")
def wishlist(request):
    return render(request, "student/wishlist.html")

@login_required(login_url="login")
def setting(request):
    return render(request, "student/setting.html")

def user_logout(request):
    logout(request)
    return redirect("login")