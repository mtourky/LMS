from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.http import HttpResponse
from nested_admin import NestedStackedInline, NestedTabularInline, NestedModelAdmin
from django.contrib.admin import SimpleListFilter
import csv
from .models import (
    User, LoginHistory, Category, Course, Module, Content, Video, Document,
    Quiz, Question, QuestionOption, Assignment, TextContent, Enrollment,
    ContentProgress, SecurityPolicy, ContentView, UserDevice, PaymentTransaction,
    Notification
)

# --------------------------------------
# Custom Admin Site
# --------------------------------------
class SecureElearningAdminSite(admin.AdminSite):
    """Custom admin site for the E-learning platform"""
    site_header = _('E-learning Platform Admin')
    site_title = _('E-learning Admin Portal')
    index_title = _('Welcome to Secure E-learning Administration')

admin_site = SecureElearningAdminSite(name='secure_admin')

# --------------------------------------
# Admin Mixins
# --------------------------------------
class ReadOnlyMixin:
    """Mixin to make admin interface read-only"""
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

class ExportMixin:
    """Mixin to enable CSV export functionality"""
    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('export/', self.admin_site.admin_view(self.export_view), name='export_data'),
        ]
        return custom_urls + urls

    def export_view(self, request):
        model = self.model
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{model.__name__}.csv"'
        writer = csv.writer(response)
        
        # Write headers
        fields = [field.name for field in model._meta.fields]
        writer.writerow(fields)
        
        # Write data
        for obj in model.objects.all():
            writer.writerow([str(getattr(obj, field)) for field in fields])
        
        return response
    export_view.short_description = _("Export data to CSV")
    
class ModuleByCourseFilter(SimpleListFilter):
    """
    A dependent filter for Modules that only shows options
    once a Course has been selected in the admin filter.
    """
    # Human-readable title which will be displayed in the
    # right admin sidebar just above the filter options.
    title = 'module'

    # Parameter for the filter that will be used in the URL query.
    parameter_name = 'module_id'

    def lookups(self, request, model_admin):
        """
        Returns a list of tuples. The first element in each
        tuple is the coded value for the option that will
        appear in the URL query. The second element is the
        human-readable name for the option that will appear
        in the right sidebar.
        """
        # Check if the 'module__course__id__exact' filter is active
        course_id = request.GET.get('module__course__id__exact')
        if course_id:
            # If a course is selected, show its modules
            modules = model_admin.model.objects.filter(
                module__course_id=course_id
            ).values_list('module__id', 'module__title').distinct().order_by('module__title')
            return list(modules)
        # If no course is selected, return an empty list so the filter doesn't appear
        return []

    def queryset(self, request, queryset):
        """
        Returns the filtered queryset based on the value
        provided in the query string and retrievable via
        `self.value()`.
        """
        # `self.value()` will be the module ID if a module is selected
        if self.value():
            return queryset.filter(module_id=self.value())
        return queryset

# --------------------------------------
# Inline Classes
# --------------------------------------

class ModuleInline(admin.TabularInline):
    model = Module
    extra = 0
    fields = ('title', 'description', 'order')
    ordering = ('order',)

class VideoInline(admin.StackedInline):
    model = Video
    extra = 0
    fields = ('file', 'external_url', 'hls_url', 'dash_url', 'thumbnail', 'transcript', 'encoding_status')

class DocumentInline(admin.StackedInline):
    model = Document
    extra = 0
    fields = ('file', 'file_type', 'encrypted_version')

class QuizInline(admin.StackedInline):
    model = Quiz
    extra = 0
    fields = ('passing_score', 'time_limit', 'max_attempts')

class AssignmentInline(admin.StackedInline):
    model = Assignment
    extra = 0
    fields = ('instructions', 'due_date', 'max_score')

class TextContentInline(admin.StackedInline):
    model = TextContent
    extra = 0
    fields = ('html_content',)
    

class QuestionOptionInline(NestedTabularInline):
    model = QuestionOption
    extra = 1
    fields = ('option_text', 'is_correct', 'order')

    
class QuestionInline(NestedStackedInline):
    model = Question
    extra = 1
    fields = ('question_text', 'question_type', 'points', 'order')
    ordering = ('order',)
    inlines = [QuestionOptionInline]

# --------------------------------------
# User Management Admin
# --------------------------------------
@admin.register(User, site=admin_site)
class UserAdmin(admin.ModelAdmin):
    """Admin interface for managing users"""
    list_display = ('username', 'email', 'role', 'is_verified', 'mfa_enabled', 'is_active')
    list_filter = ('role', 'is_verified', 'mfa_enabled', 'is_active')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal Info'), {'fields': ('first_name', 'last_name', 'email', 'profile_picture', 'phone_number', 'bio')}),
        (_('Permissions'), {'fields': ('role', 'is_verified', 'mfa_enabled', 'is_active', 'is_staff', 'is_superuser')}),
        (_('Important Dates'), {'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')}),
    )
    readonly_fields = ('last_login', 'date_joined', 'created_at', 'updated_at')
    actions = ['reset_mfa', 'deactivate_users']

    def reset_mfa(self, request, queryset):
        queryset.update(mfa_enabled=False, mfa_secret=None)
    reset_mfa.short_description = _("Reset MFA for selected users")

    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)
    deactivate_users.short_description = _("Deactivate selected users")

@admin.register(LoginHistory, site=admin_site)
class LoginHistoryAdmin(ReadOnlyMixin, admin.ModelAdmin):
    """Admin interface for viewing login history"""
    list_display = ('user', 'ip_address', 'status', 'login_time')
    list_filter = ('status', 'login_time')
    search_fields = ('user__username', 'ip_address')
    readonly_fields = ('user', 'ip_address', 'user_agent', 'device_info', 'login_time', 'status')

@admin.register(UserDevice, site=admin_site)
class UserDeviceAdmin(ReadOnlyMixin, admin.ModelAdmin):
    """Admin interface for tracking user devices"""
    list_display = ('user', 'device_name', 'device_type', 'is_trusted', 'last_active')
    list_filter = ('device_type', 'is_trusted')
    search_fields = ('user__username', 'device_uuid')
    readonly_fields = ('user', 'device_uuid', 'device_name', 'device_type', 'os_info', 'browser_info', 'last_active', 'created_at')

@admin.register(Notification, site=admin_site)
class NotificationAdmin(admin.ModelAdmin):
    """Admin interface for managing user notifications"""
    list_display = ('title', 'user', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('title', 'message', 'user__username')
    readonly_fields = ('created_at',)

# --------------------------------------
# Course Management Admin
# --------------------------------------
@admin.register(Category, site=admin_site)
class CategoryAdmin(admin.ModelAdmin):
    """Admin interface for managing course categories"""
    list_display = ('name', 'slug', 'parent')
    list_filter = ('parent',)
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Course, site=admin_site)
class CourseAdmin(admin.ModelAdmin):
    """Admin interface for managing courses"""
    list_display = ('title', 'instructor', 'category', 'status', 'price', 'access_level', 'enrollment_count')
    list_filter = ('status', 'access_level', 'content_security_level', 'instructor', 'category')
    search_fields = ('title', 'description', 'instructor__username')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (_('Basic Info'), {'fields': ('title', 'slug', 'description', 'cover_image', 'instructor')}),
        (_('Course Details'), {'fields': ('category', 'status', 'price', 'enrollment_limit')}),
        (_('Access & Security'), {'fields': ('access_level', 'content_security_level', 'is_featured')}),
        (_('Timestamps'), {'fields': ('created_at', 'updated_at')}),
    )
    inlines = [ModuleInline]
    prepopulated_fields = {'slug': ('title',)}

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('enrollments')

    def enrollment_count(self, obj):
        return obj.enrollments.count()
    enrollment_count.short_description = _('Enrollments')

@admin.register(Module, site=admin_site)
class ModuleAdmin(admin.ModelAdmin):
    """Admin interface for managing course modules"""
    list_display = ('title', 'course', 'order', 'content_count')
    list_filter = ('course',)
    search_fields = ('title', 'description')
    ordering = ('course', 'order')
    
    def content_count(self, obj):
        return obj.contents.count()
    content_count.short_description = _('Content Count')

# --------------------------------------
# Content Management Admin
# --------------------------------------
@admin.register(Content, site=admin_site)
class ContentAdmin(admin.ModelAdmin):
    """Admin interface for managing course content"""
    list_display = ('title', 'module', 'content_type', 'is_downloadable', 'drm_status')
    list_filter = ('module__course', ModuleByCourseFilter, 'content_type')
    search_fields = ('title', 'description')
    raw_id_fields = ('module',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (_('Content Details'), {'fields': ('module', 'title', 'description', 'order', 'content_type', 'duration')}),
        (_('Security Settings'), {'fields': ('is_preview', 'is_downloadable', 'drm_enabled', 'watermark_enabled')}),
        (_('Timestamps'), {'fields': ('created_at', 'updated_at')}),
    )
    inlines = [VideoInline, DocumentInline, QuizInline, AssignmentInline, TextContentInline]

    def drm_status(self, obj):
        return format_html('<span style="color: {};">{}</span>',
                          'green' if obj.drm_enabled else 'red',
                          'Enabled' if obj.drm_enabled else 'Disabled')
    drm_status.short_description = _('DRM')

@admin.register(Video, site=admin_site)
class VideoAdmin(admin.ModelAdmin):
    """Admin interface for managing video content"""
    list_display = ('content', 'encoding_status', 'content_duration', 'has_thumbnail')
    list_filter = ('encoding_status',)
    search_fields = ('content__title',)
    readonly_fields = ('thumbnail_preview',)

    def thumbnail_preview(self, obj):
        if obj.thumbnail:
            return format_html('<img src="{}" width="150" />', obj.thumbnail.url)
        return _("No thumbnail")
    
    def has_thumbnail(self, obj):
        return bool(obj.thumbnail)
    has_thumbnail.boolean = True

    def content_duration(self, obj):
        return obj.content.duration
    content_duration.short_description = _('Duration')

@admin.register(Document, site=admin_site)
class DocumentAdmin(admin.ModelAdmin):
    """Admin interface for managing document content"""
    list_display = ('content', 'file_type', 'encrypted')
    list_filter = ('file_type',)
    search_fields = ('content__title',)

    def encrypted(self, obj):
        return bool(obj.encrypted_version)
    encrypted.boolean = True

@admin.register(Quiz, site=admin_site)
class QuizAdmin(NestedModelAdmin):
    """Admin interface for managing quizzes"""
    list_display = ('content', 'passing_score', 'time_limit', 'max_attempts')
    search_fields = ('content__title',)
    inlines = [QuestionInline]

# @admin.register(Question, site=admin_site)
# class QuestionAdmin(admin.ModelAdmin):
#     """Admin interface for managing quiz questions"""
#     list_display = ('quiz', 'question_text', 'question_type', 'points')
#     list_filter = ('question_type',)
#     search_fields = ('question_text',)
#     inlines = [QuestionOptionInline]

@admin.register(Assignment, site=admin_site)
class AssignmentAdmin(admin.ModelAdmin):
    """Admin interface for managing assignments"""
    list_display = ('content', 'due_date', 'max_score')
    search_fields = ('content__title',)

@admin.register(TextContent, site=admin_site)
class TextContentAdmin(admin.ModelAdmin):
    """Admin interface for managing text content"""
    list_display = ('content',)
    search_fields = ('content__title', 'html_content')

# --------------------------------------
# Enrollment and Progress Admin
# --------------------------------------
@admin.register(Enrollment, site=admin_site)
class EnrollmentAdmin(admin.ModelAdmin):
    """Admin interface for managing student enrollments"""
    list_display = ('student', 'course', 'status', 'progress_bar', 'enrolled_date')
    list_filter = ('status', 'course', 'student')
    search_fields = ('student__username', 'course__title')
    raw_id_fields = ('student', 'course')
    readonly_fields = ('enrolled_date', 'progress', 'last_accessed')
    actions = ['mark_as_completed', 'extend_access']

    def progress_bar(self, obj):
        return format_html(
            '<div style="width: 100%; background: #f1f1f1; border-radius: 5px;">'
            '<div style="width: {}%; background: #4CAF50; height: 20px; border-radius: 5px; text-align: center; color: white;">'
            '{}%</div></div>',
            obj.progress, obj.progress
        )
    progress_bar.short_description = _('Progress')

    def mark_as_completed(self, request, queryset):
        queryset.update(progress=100, status='completed')
    mark_as_completed.short_description = _('Mark selected enrollments as completed')

    def extend_access(self, request, queryset):
        # Implement access extension logic here
        pass
    extend_access.short_description = _('Extend access period')

@admin.register(ContentProgress, site=admin_site)
class ContentProgressAdmin(admin.ModelAdmin):
    """Admin interface for tracking content progress"""
    list_display = ('enrollment', 'content', 'progress_percentage', 'is_completed', 'last_accessed')
    list_filter = ('is_completed',)
    search_fields = ('enrollment__student__username', 'content__title')
    readonly_fields = ('created_at', 'updated_at')

# --------------------------------------
# Security Admin
# --------------------------------------
@admin.register(SecurityPolicy, site=admin_site)
class SecurityPolicyAdmin(admin.ModelAdmin):
    """Admin interface for managing security policies"""
    list_display = ('name', 'is_global', 'max_devices_per_user', 'max_views_per_content', 'geo_restriction_enabled')
    list_filter = ('is_global',)
    fieldsets = (
        (_('Basic Policy Info'), {'fields': ('name', 'description', 'is_global', 'courses')}),
        (_('Device & View Limits'), {'fields': ('max_devices_per_user', 'max_views_per_content', 'access_token_expiry')}),
        (_('Restrictions'), {'fields': ('geo_restriction_enabled', 'allowed_countries', 'ip_restriction_enabled', 'allowed_ips')}),
        (_('Content Protection'), {'fields': ('prevent_screen_capture', 'prevent_right_click', 'prevent_dev_tools', 'watermark_text', 'drm_level')}),
    )

@admin.register(ContentView, site=admin_site)
class ContentViewAdmin(ReadOnlyMixin, ExportMixin, admin.ModelAdmin):
    """Admin interface for tracking content views"""
    list_display = ('student', 'content', 'ip_address', 'view_time', 'view_duration')
    list_filter = ('view_time',)
    search_fields = ('student__username', 'content__title')

# --------------------------------------
# Payment Admin
# --------------------------------------
@admin.register(PaymentTransaction, site=admin_site)
class PaymentTransactionAdmin(ReadOnlyMixin, admin.ModelAdmin):
    """Admin interface for viewing payment transactions"""
    list_display = ('student', 'course', 'amount', 'status', 'transaction_date')
    list_filter = ('status', 'transaction_date')
    search_fields = ('student__username', 'course__title', 'transaction_id')
    readonly_fields = ('id', 'student', 'course', 'amount', 'transaction_date', 'status', 'payment_method', 'transaction_id')