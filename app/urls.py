from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name='home'),
    path('register_student/', views.register_student, name='register_student'),
    path('check_email/', views.check_email, name='check_email'),
    path('check_mobile/', views.check_mobile, name='check_mobile'),
    path('check_hallticket/', views.check_hallticket, name='check_hallticket'),
    path('student_login/', views.student_login, name='student_login'),
    path('student_dashboard/', views.student_dashboard, name='student_dashboard'),
    path('mark_done/<int:post_id>/', views.mark_done, name='mark_done'),
    path('student_logout/', views.student_logout, name='student_logout'),
    path('upload_profile_image/', views.upload_profile_image, name='upload_profile_image'),
    path('mark_shared/<int:post_id>/', views.mark_shared, name='mark_shared'),
    path("my-posts/", views.my_posts, name="my_posts"),
    path('delete-post/<int:post_id>/', views.delete_post, name='delete_post'),
    path('register_college/', views.register_college, name='register_college'),

]
