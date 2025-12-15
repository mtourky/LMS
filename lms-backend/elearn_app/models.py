from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
import uuid
from imagekit.models import ImageSpecField
from imagekit.processors import ResizeToFit, ResizeToFill
import bleach
from django.core.exceptions import ValidationError

class User(AbstractUser):
    """Extended user model with additional security and profile fields"""
    ROLE_CHOICES = (
        ('admin', 'Administrator'),
        ('instructor', 'Instructor'),
        ('student', 'Student'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    profile_picture_thumbnail = ImageSpecField(
        source='profile_picture',
        processors=[ResizeToFill(200, 200)],
        format='JPEG',
        options={'quality': 80}
    )
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    mfa_enabled = models.BooleanField(default=False)
    mfa_secret = models.CharField(max_length=100, blank=True, null=True)
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='elearn_users',
        blank=True,
        help_text=_('The groups this user belongs to.'),
        verbose_name=_('groups'),
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='elearn_users',
        blank=True,
        help_text=_('Specific permissions for this user.'),
        verbose_name=_('user permissions'),
    )
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class LoginHistory(models.Model):
    """Track login attempts for security analysis"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='login_history')
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    device_info = models.TextField(blank=True, null=True)
    login_time = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=(
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('locked', 'Account Locked'),
    ))
    
    class Meta:
        verbose_name_plural = "Login Histories"


class Category(models.Model):
    """Course categories for organization"""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, null=True)
    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE, null=True, blank=True, related_name='children'
    )
    
    class Meta:
        verbose_name_plural = "Categories"
    
    def __str__(self):
        return self.name


class Course(models.Model):
    """Main course model containing metadata"""
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    instructor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='courses')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='courses')
    cover_image = models.ImageField(upload_to='course_covers/', null=True, blank=True)
    cover_image_square = ImageSpecField(
        source='cover_image',
        processors=[ResizeToFill(300, 200)], 
        format='JPEG',
        options={'quality': 80}
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_featured = models.BooleanField(default=False)
    enrollment_limit = models.PositiveIntegerField(null=True, blank=True)
    
    # Security settings
    access_level = models.CharField(max_length=20, choices=(
        ('public', 'Public'),
        ('registered', 'Registered Users'),
        ('paid', 'Paid Users'),
        ('invite', 'Invitation Only'),
    ), default='registered')
    
    content_security_level = models.CharField(max_length=20, choices=(
        ('basic', 'Basic Protection'),
        ('medium', 'Medium Protection'),
        ('high', 'High Protection'),
    ), default='medium')
    
    def __str__(self):
        return self.title


class Module(models.Model):
    """Course modules/chapters"""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return f"{self.course.title} - {self.title}"


class Content(models.Model):
    """Course content items (videos, documents, etc.)"""
    CONTENT_TYPE_CHOICES = (
        ('video', 'Video'),
        ('document', 'Document'),
        ('quiz', 'Quiz'),
        ('assignment', 'Assignment'),
        ('text', 'Text Content'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='contents')
    title = models.CharField(max_length=200)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Common content fields
    description = models.TextField(blank=True, null=True)
    duration = models.PositiveIntegerField(help_text="Duration in seconds", null=True, blank=True)
    is_downloadable = models.BooleanField(default=False)
    is_preview = models.BooleanField(default=False)
    
    # Security settings
    drm_enabled = models.BooleanField(default=True)
    watermark_enabled = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return f"{self.module.title} - {self.title}"


class Video(models.Model):
    """Video content details"""
    content = models.OneToOneField(Content, on_delete=models.CASCADE, related_name='video')
    file = models.FileField(upload_to='course_videos/', null=True, blank=True)
    external_url = models.URLField(null=True, blank=True)
    hls_url = models.URLField(null=True, blank=True, help_text="HLS streaming URL")
    dash_url = models.URLField(null=True, blank=True, help_text="DASH streaming URL")
    thumbnail = models.ImageField(upload_to='video_thumbnails/', null=True, blank=True)
    thumbnail_resized = ImageSpecField(
        source='thumbnail',
        processors=[ResizeToFit(400, 300)],  
        format='JPEG',
        options={'quality': 80}
    )
    transcript = models.TextField(blank=True, null=True)
    encoding_status = models.CharField(max_length=20, choices=(
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ), default='pending')
    
    def __str__(self):
        return f"Video: {self.content.title}"


class Document(models.Model):
    """Document content details"""
    content = models.OneToOneField(Content, on_delete=models.CASCADE, related_name='document')
    file = models.FileField(upload_to='course_documents/')
    file_type = models.CharField(max_length=20, choices=(
        ('pdf', 'PDF'),
        ('ppt', 'PowerPoint'),
        ('doc', 'Word Document'),
        ('excel', 'Excel Spreadsheet'),
        ('other', 'Other'),
    ))
    encrypted_version = models.FileField(upload_to='encrypted_documents/', null=True, blank=True)
    
    def __str__(self):
        return f"Document: {self.content.title}"


class Quiz(models.Model):
    """Quiz content details"""
    content = models.OneToOneField(Content, on_delete=models.CASCADE, related_name='quiz')
    passing_score = models.PositiveIntegerField(default=70)
    time_limit = models.PositiveIntegerField(help_text="Time limit in minutes", null=True, blank=True)
    max_attempts = models.PositiveIntegerField(default=3)
    
    def __str__(self):
        return f"Quiz: {self.content.title}"


class Question(models.Model):
    """Quiz questions"""
    QUESTION_TYPE_CHOICES = (
        ('multiple_choice', 'Multiple Choice'),
        ('true_false', 'True/False'),
        ('short_answer', 'Short Answer'),
        ('essay', 'Essay'),
    )
    
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPE_CHOICES)
    points = models.PositiveIntegerField(default=1)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return f"{self.quiz.content.title} - Q{self.order}"


class QuestionOption(models.Model):
    """Answer options for multiple choice questions"""
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    option_text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['order']


class Assignment(models.Model):
    """Assignment content details"""
    content = models.OneToOneField(Content, on_delete=models.CASCADE, related_name='assignment')
    instructions = models.TextField()
    due_date = models.DateTimeField(null=True, blank=True)
    max_score = models.PositiveIntegerField(default=100)
    
    def __str__(self):
        return f"Assignment: {self.content.title}"


class TextContent(models.Model):
    """Rich text content with HTML sanitization"""
    content = models.OneToOneField(Content, on_delete=models.CASCADE, related_name='text_content')
    html_content = models.TextField()
    raw_markdown = models.TextField(blank=True, null=True)  # Optional: store original markdown
    
    # Allowed HTML tags and attributes for security
    ALLOWED_TAGS = [
        'p', 'br', 'strong', 'em', 'u', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        'ul', 'ol', 'li', 'blockquote', 'pre', 'code', 'a', 'img', 'table',
        'thead', 'tbody', 'tr', 'th', 'td', 'div', 'span', 'hr'
    ]
    
    ALLOWED_ATTRIBUTES = {
        'a': ['href', 'title', 'target'],
        'img': ['src', 'alt', 'title', 'width', 'height'],
        'div': ['class'],
        'span': ['class'],
        'code': ['class'],
        'pre': ['class']
    }

    def clean(self):
        """Sanitize HTML content before saving"""
        if self.html_content:
            self.html_content = bleach.clean(
                self.html_content,
                tags=self.ALLOWED_TAGS,
                attributes=self.ALLOWED_ATTRIBUTES,
                strip=True
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Text: {self.content.title}"


class Enrollment(models.Model):
    """Student enrollments in courses"""
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('dropped', 'Dropped'),
        ('expired', 'Expired'),
    )
    
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_date = models.DateTimeField(auto_now_add=True)
    expiry_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    progress = models.PositiveIntegerField(default=0, help_text="Progress percentage")
    last_accessed = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['student', 'course']
    
    def __str__(self):
        return f"{self.student.username} enrolled in {self.course.title}"


class ContentProgress(models.Model):
    """Tracking student progress through content"""
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='content_progress')
    content = models.ForeignKey(Content, on_delete=models.CASCADE, related_name='student_progress')
    is_completed = models.BooleanField(default=False)
    progress_percentage = models.PositiveIntegerField(default=0)
    last_position = models.PositiveIntegerField(default=0, help_text="Last position in video (seconds)")
    last_accessed = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['enrollment', 'content']


class ContentView(models.Model):
    """Track content viewing sessions for security analysis"""
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='content_views')
    content = models.ForeignKey(Content, on_delete=models.CASCADE, related_name='views')
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    device_info = models.TextField(blank=True, null=True)
    view_time = models.DateTimeField(auto_now_add=True)
    view_duration = models.PositiveIntegerField(default=0, help_text="Duration viewed in seconds")
    content_access_token = models.CharField(max_length=255, blank=True, null=True)
    
    def __str__(self):
        return f"{self.student.username} viewed {self.content.title}"


class SecurityPolicy(models.Model):
    """Global and course-specific security policies"""
    name = models.CharField(max_length=100)
    description = models.TextField()
    is_global = models.BooleanField(default=False)
    courses = models.ManyToManyField(Course, related_name='security_policies', blank=True)

    # Security settings
    max_devices_per_user = models.PositiveIntegerField(default=2)
    max_views_per_content = models.PositiveIntegerField(null=True, blank=True)
    access_token_expiry = models.PositiveIntegerField(default=60, help_text="Token expiry in minutes")
    geo_restriction_enabled = models.BooleanField(default=False)
    allowed_countries = models.TextField(blank=True, null=True, help_text="Comma separated country codes")
    ip_restriction_enabled = models.BooleanField(default=False)
    allowed_ips = models.TextField(blank=True, null=True, help_text="Comma separated IP addresses/ranges")
    
    # Content protection settings
    prevent_screen_capture = models.BooleanField(default=True)
    prevent_right_click = models.BooleanField(default=True)
    prevent_dev_tools = models.BooleanField(default=True)
    watermark_text = models.CharField(max_length=255, blank=True, null=True)
    drm_level = models.CharField(max_length=20, choices=(
        ('none', 'No DRM'),
        ('basic', 'Basic DRM'),
        ('advanced', 'Advanced DRM'),
    ), default='basic')
    
    class Meta:
        verbose_name_plural = "Security Policies"
    
    def __str__(self):
        return self.name


class PaymentTransaction(models.Model):
    """Payment records for course enrollments"""
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('successful', 'Successful'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    payment_method = models.CharField(max_length=50)
    transaction_id = models.CharField(max_length=255, blank=True, null=True)
    
    def __str__(self):
        return f"Payment: {self.student.username} for {self.course.title}"


class UserDevice(models.Model):
    """Track registered user devices for security"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='devices')
    device_uuid = models.UUIDField(default=uuid.uuid4)
    device_name = models.CharField(max_length=100)
    device_type = models.CharField(max_length=20, choices=(
        ('desktop', 'Desktop'),
        ('laptop', 'Laptop'),
        ('tablet', 'Tablet'),
        ('mobile', 'Mobile'),
        ('other', 'Other'),
    ))
    os_info = models.CharField(max_length=100, blank=True, null=True)
    browser_info = models.CharField(max_length=100, blank=True, null=True)
    is_trusted = models.BooleanField(default=False)
    last_active = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'device_uuid']
    
    def __str__(self):
        return f"{self.user.username}'s {self.device_name}"


class Notification(models.Model):
    """User notifications"""
    TYPE_CHOICES = (
        ('system', 'System Notification'),
        ('course', 'Course Notification'),
        ('security', 'Security Alert'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.title} for {self.user.username}"