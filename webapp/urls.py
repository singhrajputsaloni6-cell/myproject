from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('about/', views.About, name='about'),
    path('tutors/', views.Tutors, name='Tutors'),
    path('blog/', views.blog, name='blog'),
    path('courses/', views.Courses, name='courses'),
    path(
    'enroll/<int:course_id>/',
    views.enroll_course,
    name='enroll-course'
),
    path('contact/', views.contact, name='contact'),
    path('FAQ/', views.FAQ, name='FAQ'),
    path('Contactdata/', views.Contactdata, name='Contactdata'),
    path("deletecontact/<int:id>/", views.DeleteContact, name="deletecontact"),
    path('register/', views.register, name='register'),
    path("Registerdata/", views.RegisterData, name="RegisterData"),
    path('login/', views.login, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    path('my-course/', views.my_course, name='my-course'),
    path('live-classes/', views.live_classes, name='live-classes'),
    path('assignments/', views.assignments, name='assignments'),
    path('wishlist/', views.wishlist, name='wishlist'),
    path('quiz/', views.quiz, name='quiz'),

    # Certificate URLs
path(
    'my-certificates/',
    views.my_certificates,
    name='my-certificates'
),

path(
    'certificate/<int:certificate_id>/',
    views.view_certificate,
    name='view-certificate'
),
path('setting/', views.setting, name='setting'),

# Quiz Management URLs
path('quiz/<int:quiz_id>/start/', views.start_quiz, name='start_quiz'),

path('quiz/attempt/<int:attempt_id>/', views.take_quiz, name='take_quiz'),

path('quiz/attempt/<int:attempt_id>/submit/', views.submit_quiz, name='submit_quiz'),

path('quiz/result/<int:attempt_id>/', views.quiz_result, name='quiz_result'),

path('logout/', views.user_logout, name='logout'),
]