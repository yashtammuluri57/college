from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from .models import StudentProfile, Post, PostReaction,College
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST


# ---------- Home ----------
def home(request):
    return render(request, 'app/home.html')


# ---------- Student Registration ----------
def register_student(request):
    if request.method == "POST":
        # Get form data
        first_name = request.POST.get('first_name').strip()
        last_name = request.POST.get('last_name').strip()
        email = request.POST.get('email').strip().lower()
        mobile = request.POST.get('mobile').strip()
        department = request.POST.get('department').strip()
        group = request.POST.get('group').strip()
        year = request.POST.get('year').strip()
        hallticket = request.POST.get('hallticket').strip().lower()
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        college_code = request.POST.get('college_code').strip()

        # Password validation
        if password1 != password2:
            messages.error(request, "Passwords do not match!")
            return redirect("register_student")

        # Check for existing users
        if User.objects.filter(username=hallticket).exists():
            messages.error(request, "Hallticket already registered!")
            return redirect("register_student")
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered!")
            return redirect("register_student")
        if StudentProfile.objects.filter(mobile=mobile).exists():
            messages.error(request, "Mobile number already registered!")
            return redirect("register_student")

        # Check if college exists
        try:
            college = College.objects.get(college_code=college_code)
        except College.DoesNotExist:
            messages.error(request, "Selected college does not exist!")
            return redirect("register_student")

        # Create the User
        user = User.objects.create_user(
            username=hallticket,
            email=email,
            first_name=first_name,
            last_name=last_name,
            password=password1
        )
        user.is_active = True
        user.save()

        # Create the StudentProfile
        StudentProfile.objects.create(
            user=user,
            mobile=mobile,
            department=department,
            group=group,
            year=year,
            hallticket=hallticket,
            college=college,  # Assign the College instance
            is_approved=False
        )

        messages.success(request, "Student registered successfully! Pending admin approval.")
        return redirect("student_login")

    # GET request → fetch all approved colleges for dropdown
    colleges = College.objects.filter(approved=True)
    return render(request, "app/register_student.html", {'colleges': colleges})


# ---------- AJAX Checks ----------
def check_email(request):
    email = request.GET.get("email").strip().lower()
    available = not User.objects.filter(email=email).exists()
    return JsonResponse({"available": available})


def check_hallticket(request):
    hallticket = request.GET.get("hallticket").strip().lower()
    available = not User.objects.filter(username=hallticket).exists()
    return JsonResponse({"available": available})


def check_mobile(request):
    mobile = request.GET.get("mobile").strip()
    available = not StudentProfile.objects.filter(mobile=mobile).exists()
    return JsonResponse({"available": available})


# ---------- Student Login ----------
def student_login(request):
    if request.method == 'POST':
        hallticket = request.POST.get('username', '').strip().lower()
        password = request.POST.get('password')

        if not hallticket:
            messages.error(request, "Please enter hallticket")
            return render(request, 'app/student_login.html')

        user = authenticate(username=hallticket, password=password)
        if user:
            profile = StudentProfile.objects.get(user=user)
            if profile.is_approved:
                login(request, user)
                return redirect('student_dashboard')
            else:
                messages.error(request, "Your account is pending admin approval!")
        else:
            messages.error(request, "Invalid credentials")
    return render(request, 'app/student_login.html')


# ---------- Student Dashboard ----------
@login_required
def student_dashboard(request):
    # Show only posts uploaded by Admins, not by students
    all_posts = Post.objects.filter(admin__isnull=False).order_by('-created_at')
    reacted_post_ids = PostReaction.objects.filter(student=request.user).values_list('post_id', flat=True)
    reactions_dict = {reaction.post_id: reaction.response for reaction in PostReaction.objects.filter(student=request.user)}

    context = {
        'all_posts': all_posts,
        'reacted_post_ids': reacted_post_ids,
        'reactions_dict': reactions_dict
    }
    return render(request, 'app/student_dashboard.html', context)


# ---------- Mark Post Done ----------
@login_required
def mark_done(request, post_id):
    if request.method == "POST":
        post = get_object_or_404(Post, id=post_id)
        try:
            reaction = PostReaction.objects.get(post=post, student=request.user)
            if not getattr(reaction, 'shared', False):
                messages.error(request, "Please share this post before marking as done.")
                return redirect('student_dashboard')
        except PostReaction.DoesNotExist:
            messages.error(request, "You need to share the post first!")
            return redirect('student_dashboard')

        reaction.response = "Completed"
        reaction.save()
    return redirect('student_dashboard')


# ---------- Mark Post as Shared (AJAX) ----------
@login_required
@require_POST
def mark_shared(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    reaction, created = PostReaction.objects.get_or_create(
        post=post,
        student=request.user,
        defaults={'response': 'Pending'}
    )
    reaction.shared = True
    reaction.save()
    return JsonResponse({"status": "success", "post_id": post.id})


# ---------- Student Logout ----------
@login_required
def student_logout(request):
    logout(request)
    messages.success(request, "You have successfully logged out.")
    return redirect('home')


# ---------- Upload Profile Image ----------
@login_required
def upload_profile_image(request):
    if request.method == "POST" and request.FILES.get("profile_image"):
        profile = StudentProfile.objects.get(user=request.user)
        profile.profile_image = request.FILES["profile_image"]
        profile.save()
    return redirect("student_dashboard")


# ---------- My Posts (Student Uploads) ----------
@login_required
def my_posts(request):
    if request.method == "POST":
        title = request.POST.get("title")
        post_type = request.POST.get("post_type")
        content = request.FILES.get("content")

        if title and post_type and content:
            Post.objects.create(
                title=title,
                post_type=post_type,
                content=content,
                created_by=request.user
            )
            messages.success(request, "Your post has been uploaded successfully!")
            return redirect("my_posts")
        else:
            messages.error(request, "Please fill in all fields.")

    posts = Post.objects.filter(created_by=request.user).order_by("-created_at")

    # ✅ Get the logged-in student's profile
    try:
        profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        profile = None  

    return render(request, "app/my_posts.html", {
        "posts": posts,
        "profile": profile
    })

@login_required
@require_POST
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, created_by=request.user)
    post.delete()
    return JsonResponse({"status": "success", "post_id": post_id})

def register_college(request):
    if request.method == 'POST':
        college_name = request.POST.get('college_name')
        college_code = request.POST.get('college_code')
        address = request.POST.get('address')
        city = request.POST.get('city')
        state = request.POST.get('state')
        email = request.POST.get('email')
        phone = request.POST.get('phone')

        # Check for duplicates
        if College.objects.filter(college_code=college_code).exists():
            messages.error(request, 'College code already exists!')
        elif College.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered!')
        elif College.objects.filter(phone=phone).exists():
            messages.error(request, 'Phone number already registered!')
        else:
            College.objects.create(
                college_name=college_name,
                college_code=college_code,
                address=address,
                city=city,
                state=state,
                email=email,
                phone=phone,
                approved=False  # important: starts as not approved
            )
            messages.success(request, 'College registered successfully! Awaiting admin approval.')
            return redirect('register_college')

    return render(request, 'app/register_college.html')
