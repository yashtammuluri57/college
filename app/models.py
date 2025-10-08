from django.db import models
from django.contrib.auth.models import User



# Function to define upload path for profile images
def student_profile_image_path(instance, filename):
    # Upload to: media/profile_pics/user_<id>/<filename>
    return f'profile_pics/user_{instance.user.id}/{filename}'

class College(models.Model):
    college_name = models.CharField(max_length=150)
    college_code = models.CharField(max_length=20, unique=True)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, unique=True)
    approved = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.college_code} - {self.college_name}"


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    mobile = models.CharField(max_length=15)
    department = models.CharField(max_length=50)
    group = models.CharField(max_length=20)
    year = models.IntegerField()
    hallticket = models.CharField(max_length=50, unique=True)
    is_approved = models.BooleanField(default=False)

    # Profile image
    profile_image = models.ImageField(
        upload_to=student_profile_image_path,
        default='default_profile.png',  # Make sure default_profile.png exists in your MEDIA folder
        blank=True
    )
    college = models.ForeignKey(College, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"{self.user.username} Profile"


# Choices for post type
POST_TYPE_CHOICES = (
    ('image', 'Image'),
    ('video', 'Video'),
    ('audio', 'Audio'),
)


class Post(models.Model):
    # If uploaded by admin
    admin = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'is_superuser': True},
        related_name='admin_posts',
        null=True, blank=True
    )

    # If uploaded by student
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='student_posts',
        null=True, blank=True   # ✅ No default (fixes migration issue)
    )

    title = models.CharField(max_length=200)
    post_type = models.CharField(max_length=10, choices=POST_TYPE_CHOICES)
    content = models.FileField(upload_to='posts/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class PostReaction(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'is_staff': False}
    )
    response = models.TextField(blank=True)  # ✅ optional response
    reacted_at = models.DateTimeField(auto_now_add=True)
    shared = models.BooleanField(default=False)

    class Meta:
        unique_together = ('post', 'student')

    def __str__(self):
        return f"{self.student.username} → {self.post.title}"

