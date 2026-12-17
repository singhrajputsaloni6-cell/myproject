from django.contrib import admin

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


# Contact Admin
admin.site.register(Contact)

# Registration Admin
admin.site.register(Register)

# Course Admin
admin.site.register(Course)


# Question Inline
class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1


# Quiz Admin
@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'course',
        'total_questions',
        'passing_percentage',
        'duration_minutes',
        'is_active'
    )

    list_filter = ('is_active', 'course')

    search_fields = ('title',)

    inlines = [QuestionInline]


# Student Answer Admin
@admin.register(StudentAnswer)
class StudentAnswerAdmin(admin.ModelAdmin):

    list_display = (
        'attempt',
        'question',
        'selected_option',
        'is_correct',
        'marks_awarded'
    )

    list_filter = ('is_correct',)

    search_fields = (
        'attempt__user__username',
        'question__question_text'
    )


# Quiz Attempt Admin
@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'quiz',
        'score',
        'total_marks',
        'percentage',
        'correct_answers',
        'wrong_answers',
        'is_passed',
        'is_completed'
    )

    list_filter = ('is_passed', 'is_completed', 'quiz')

    search_fields = (
        'user__username',
        'user__first_name',
        'quiz__title'
    )

    readonly_fields = (
        'user',
        'quiz',
        'started_at',
        'submitted_at',
        'score',
        'total_marks',
        'percentage',
        'correct_answers',
        'wrong_answers',
        'is_passed',
        'is_completed'
    )


# Certificate Admin
@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):

    list_display = (
        'certificate_number',
        'user',
        'attempt',
        'issued_at'
    )

    search_fields = (
        'certificate_number',
        'user__username',
        'user__first_name'
    )

    readonly_fields = (
        'user',
        'attempt',
        'certificate_number',
        'issued_at'
    )
# Enrollment Admin
@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'course',
        'progress',
        'enrolled_at'
    )

    list_filter = ('course',)

    search_fields = (
        'user__username',
        'course__title'
    )

    list_editable = ('progress',)
