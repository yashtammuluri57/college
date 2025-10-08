from django.contrib import admin
from django.urls import path
from django.shortcuts import render, get_object_or_404
from django.utils.html import format_html
from django.contrib.auth.models import User

from .models import StudentProfile, Post, PostReaction, College


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'hallticket', 'mobile', 'is_approved')
    list_filter = ('is_approved', 'department', 'year')
    actions = ['approve_students', 'delete_profile_and_user']  # Added new action

    # Existing action to approve students
    def approve_students(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, f"{queryset.count()} student(s) approved successfully!")
    approve_students.short_description = "Approve selected students"

    # New action: Delete profile and associated user
    def delete_profile_and_user(self, request, queryset):
        count = queryset.count()
        for profile in queryset:
            profile.user.delete()  # Deletes both User and cascades StudentProfile
        self.message_user(request, f"{count} student(s) and their user accounts have been deleted successfully.")
    delete_profile_and_user.short_description = "Delete selected profiles and their users"


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'post_type', 'admin', 'created_at', 'view_reactions_link']

    # Add custom URL for viewing reactions
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:post_id>/reactions/', self.admin_site.admin_view(self.reactions_view), name='post_reactions'),
        ]
        return custom_urls + urls

    # Button in list_display
    def view_reactions_link(self, obj):
        return format_html(
            '<a class="button" href="{}">View Reactions</a>',
            f"{obj.id}/reactions/"
        )
    view_reactions_link.short_description = 'Reactions'

    # Custom view
    def reactions_view(self, request, post_id):
        post = get_object_or_404(Post, id=post_id)
        reacted_students = User.objects.filter(postreaction__post=post)
        non_reacted_students = User.objects.filter(studentprofile__isnull=False).exclude(id__in=reacted_students)

        context = {
            'post': post,
            'reacted_students': reacted_students,
            'non_reacted_students': non_reacted_students,
            'opts': self.model._meta,
        }
        return render(request, 'admin/post_reactions.html', context)


@admin.register(PostReaction)
class PostReactionAdmin(admin.ModelAdmin):
    list_display = ['post', 'student', 'reacted_at']
    list_filter = ('post', 'student')


@admin.register(College)
class CollegeAdmin(admin.ModelAdmin):
    list_display = ('college_name', 'college_code', 'city', 'state', 'email', 'approved')
    list_filter = ('approved', 'state')
    search_fields = ('college_name', 'college_code', 'email', 'city')
    list_editable = ('approved',)
