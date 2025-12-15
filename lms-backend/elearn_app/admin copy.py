from django.contrib import admin
from django.utils.html import format_html
from django.urls import path
from django.utils.translation import gettext_lazy as _
from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
import csv
import json
from django.contrib.admin import SimpleListFilter
from .models import (
    User, LoginHistory, Category, Course, Module, Content, Video, Document,
    Quiz, Question, QuestionOption, Assignment, TextContent, Enrollment,
    ContentProgress, SecurityPolicy, ContentView, UserDevice, PaymentTransaction,
    Notification
)

# --------------------------------------
# Custom Admin Site with Dashboard
# --------------------------------------
class SecureElearningAdminSite(admin.AdminSite):
    """Enhanced admin site with a custom dashboard for the E-learning platform."""
    site_header = _('🎓 Secure E-learning Platform')
    site_title = _('E-learning Admin Portal')
    index_title = _('Dashboard')
    
    def get_app_list(self, request, app_label=None):
        """Reorder the app list on the admin index page."""
        app_dict = self._build_app_dict(request)
        # Define the desired order of apps/models
        app_order = {
            'auth': 1,
            'elearning': 2, # Assuming your app is named 'elearning'
        }
        model_order = {
            # User Management
            'User': 1, 'LoginHistory': 2, 'UserDevice': 3, 'Notification': 4,
            # Course Management
            'Course': 5, 'Module': 6, 'Content': 7, 'Category': 8,
            # Enrollment & Payments
            'Enrollment': 9, 'ContentProgress': 10, 'PaymentTransaction': 11,
            # Security
            'SecurityPolicy': 12, 'ContentView': 13,
            # Content Types (less frequently accessed directly)
            'Video': 14, 'Document': 15, 'Quiz': 16, 'Question': 17, 'Assignment': 18, 'TextContent': 19,
        }
        
        # Sort apps
        apps = sorted(app_dict.values(), key=lambda x: app_order.get(x['app_label'], 99))
        
        # Sort models within each app
        for app in apps:
            app['models'].sort(key=lambda x: model_order.get(x['object_name'], 99))
        
        return apps

    def index(self, request, extra_context=None):
        """Custom admin dashboard with statistics and quick links."""
        extra_context = extra_context or {}
        
        # Key Statistics
        stats = {
            'total_users': User.objects.count(),
            'instructors': User.objects.filter(role='instructor').count(),
            'students': User.objects.filter(role='student').count(),
            'total_courses': Course.objects.count(),
            'published_courses': Course.objects.filter(status='published').count(),
            'total_enrollments': Enrollment.objects.count(),
            'active_enrollments': Enrollment.objects.filter(status='active').count(),
            'total_revenue': sum(p.amount for p in PaymentTransaction.objects.filter(status='successful')),
            'failed_logins_week': LoginHistory.objects.filter(
                status='failed',
                login_time__gte=timezone.now() - timedelta(days=7)
            ).count(),
        }
        
        # Recent Activity Feeds
        recent_enrollments = Enrollment.objects.select_related('student', 'course').order_by('-enrolled_date')[:5]
        recent_logins = LoginHistory.objects.select_related('user').order_by('-login_time')[:5]
        pending_videos = Video.objects.filter(encoding_status__in=['pending', 'processing']).select_related('content')[:5]

        extra_context.update({
            'stats': stats,
            'recent_enrollments': recent_enrollments,
            'recent_logins': recent_logins,
            'pending_videos': pending_videos,
            'is_dashboard': True,
        })
        
        # Use a custom template for the index page
        self.index_template = 'admin/dashboard.html'
        return super().index(request, extra_context)

admin_site = SecureElearningAdminSite(name='secure_admin')

# To use the custom dashboard, create a template at:
# your_project/templates/admin/dashboard.html
# You can find example dashboard templates online or build your own using the context variables above.

# --------------------------------------
# Admin Mixins
# --------------------------------------
class ReadOnlyAdminMixin:
    """Makes an admin interface read-only. Allows superuser to delete."""
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

class ExportMixin:
    """Enhanced export functionality supporting CSV and JSON."""
    def get_urls(self):
        urls = super().get_urls()
        info = self.model._meta.app_label, self.model._meta.model_name
        custom_urls = [
            path('export-csv/', self.admin_site.admin_view(self.export_csv), name='%s_%s_export_csv' % info),
            path('export-json/', self.admin_site.admin_view(self.export_json), name='%s_%s_export_json' % info),
        ]
        return custom_urls + urls

    def export_csv(self, request):
        model = self.model
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{model.__name__}.csv"'
        writer = csv.writer(response)
        
        fields = [field.name for field in model._meta.fields]
        writer.writerow(fields)
        
        for obj in model.objects.all():
            row = [str(getattr(obj, field)) for field in fields]
            writer.writerow(row)
        
        return response

    def export_json(self, request):
        queryset = self.get_queryset(request)
        data = list(queryset.values()) # Using .values() for efficiency
        
        response = JsonResponse(data, safe=False, json_dumps_params={'indent': 2})
        response['Content-Disposition'] = f'attachment; filename="{self.model.__name__}.json"'
        return response

# --------------------------------------
# Inline Classes
# --------------------------------------
class ModuleInline(admin.StackedInline):
    model = Module
    extra = 0
    fields = ('title', 'description', 'order')
    ordering = ('order',)
    classes = ('collapse',)
    verbose_name_plural = 'Modules for this Course'

class QuestionOptionInline(admin.TabularInline):
    model = QuestionOption
    extra = 1
    fields = ('option_text', 'is_correct', 'order')
    ordering = ('order',)
    
class QuestionInline(admin.StackedInline):
    model = Question
    extra = 0
    fields = ('question_text', 'question_type', 'points', 'order')
    inlines = [QuestionOptionInline]
    ordering = ('order',)
    classes = ('collapse',)

# --------------------------------------
# User Management Admin
# --------------------------------------
@admin.register(User, site=admin_site)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role_badge', 'is_verified', 'mfa_status', 'is_active', 'enrollment_count')
    list_filter = ('role', 'is_verified', 'mfa_enabled', 'is_active', 'groups')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal Info'), {'fields': ('first_name', 'last_name', 'email', 'profile_picture', 'phone_number', 'bio')}),
        (_('Permissions'), {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        (_('Security'), {'fields': ('is_verified', 'mfa_enabled')}),
        (_('Important Dates'), {'fields': ('last_login', 'date_joined'), 'classes': ('collapse',)}),
    )
    readonly_fields = ('last_login', 'date_joined')
    actions = ['reset_mfa', 'verify_users', 'deactivate_users', 'activate_users']
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(enroll_count=Count('enrollments'))

    def enrollment_count(self, obj):
        return obj.enroll_count
    enrollment_count.short_description = _('Enrollments')
    enrollment_count.admin_order_field = 'enroll_count'
    
    def role_badge(self, obj):
        colors = {'admin': 'red', 'instructor': 'blue', 'student': 'green'}
        return format_html(f'<span style="color: {colors.get(obj.role, "gray")}; font-weight: bold;">{obj.get_role_display()}</span>')
    role_badge.short_description = _('Role')

    def mfa_status(self, obj):
        icon = '✅' if obj.mfa_enabled else '❌'
        color = 'green' if obj.mfa_enabled else 'red'
        return format_html(f'<span style="color: {color};">{icon} Enabled</span>')
    mfa_status.short_description = _('MFA')
    mfa_status.boolean = True

    @admin.action(description=_('Reset MFA for selected users'))
    def reset_mfa(self, request, queryset):
        count = queryset.update(mfa_enabled=False, mfa_secret=None)
        self.message_user(request, f'MFA was reset for {count} users.', messages.SUCCESS)

    @admin.action(description=_('Mark selected users as verified'))
    def verify_users(self, request, queryset):
        count = queryset.update(is_verified=True)
        self.message_user(request, f'{count} users were marked as verified.', messages.SUCCESS)
        
    @admin.action(description=_('Deactivate selected users'))
    def deactivate_users(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} users were deactivated.', messages.SUCCESS)
        
    @admin.action(description=_('Activate selected users'))
    def activate_users(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} users were activated.', messages.SUCCESS)

@admin.register(LoginHistory, site=admin_site)
class LoginHistoryAdmin(ReadOnlyAdminMixin, ExportMixin, admin.ModelAdmin):
    list_display = ('user', 'ip_address', 'status_badge', 'login_time', 'user_agent_short')
    list_filter = ('status', 'login_time')
    search_fields = ('user__username', 'ip_address')
    date_hierarchy = 'login_time'
    list_per_page = 50
    
    def status_badge(self, obj):
        colors = {'success': 'green', 'failed': 'orange', 'locked': 'red'}
        return format_html(f'<strong style="color: {colors.get(obj.status, "gray")};">{obj.get_status_display()}</strong>')
    status_badge.short_description = _('Status')
    
    def user_agent_short(self, obj):
        return obj.user_agent[:75] + '...' if len(obj.user_agent) > 75 else obj.user_agent
    user_agent_short.short_description = _('User Agent')
    
# --------------------------------------
# Course Management Admin
# --------------------------------------
@admin.register(Category, site=admin_site)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'course_count')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(course_count=Count('courses'))
    
    def course_count(self, obj):
        return obj.course_count
    course_count.short_description = _('No. of Courses')
    course_count.admin_order_field = 'course_count'

@admin.register(Course, site=admin_site)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'status_badge', 'price', 'is_featured', 'enrollment_count')
    list_filter = ('status', 'is_featured', 'access_level', 'category')
    search_fields = ('title', 'description', 'instructor__username')
    prepopulated_fields = {'slug': ('title',)}
    raw_id_fields = ('instructor',)
    list_editable = ('is_featured',)
    inlines = [ModuleInline]
    actions = ['publish_courses', 'archive_courses']

    fieldsets = (
        (_('Course Information'), {'fields': ('title', 'slug', 'instructor', 'category', 'description', 'cover_image')}),
        (_('Settings'), {'fields': ('status', 'price', 'is_featured', 'enrollment_limit')}),
        (_('Access & Security'), {'fields': ('access_level', 'content_security_level')}),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('instructor').annotate(enroll_count=Count('enrollments'))

    def enrollment_count(self, obj):
        return obj.enroll_count
    enrollment_count.short_description = _('Enrollments')
    enrollment_count.admin_order_field = 'enroll_count'
    
    def status_badge(self, obj):
        colors = {'draft': 'orange', 'published': 'green', 'archived': 'red'}
        return format_html(f'<span style="padding: 3px 8px; background-color: {colors.get(obj.status, "gray")}; color: white; border-radius: 5px;">{obj.get_status_display()}</span>')
    status_badge.short_description = _('Status')
    
    @admin.action(description=_('Publish selected courses'))
    def publish_courses(self, request, queryset):
        count = queryset.update(status='published')
        self.message_user(request, f'{count} courses published.', messages.SUCCESS)
        
    @admin.action(description=_('Archive selected courses'))
    def archive_courses(self, request, queryset):
        count = queryset.update(status='archived')
        self.message_user(request, f'{count} courses archived.', messages.WARNING)

# --------------------------------------
# Content Management Admin
# --------------------------------------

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
    
@admin.register(Content, site=admin_site)

class ContentAdmin(admin.ModelAdmin):
    list_display = ('title', 'module_with_course', 'content_type_badge', 'security_status', 'order')
    list_filter = ('module__course', ModuleByCourseFilter, 'content_type')
    search_fields = ('title', 'module__title', 'module__course__title')
    raw_id_fields = ('module',)
    list_per_page = 25

    def module_with_course(self, obj):
        return f"{obj.module.course.title} -> {obj.module.title}"
    module_with_course.short_description = _('Module')

    def content_type_badge(self, obj):
        icons = {'video': '🎥', 'document': '📄', 'quiz': '❓', 'assignment': '📝', 'text': '✍️'}
        return f"{icons.get(obj.content_type, '🔗')} {obj.get_content_type_display()}"
    content_type_badge.short_description = _('Type')

    def security_status(self, obj):
        drm = '🔐' if obj.drm_enabled else ''
        watermark = '💧' if obj.watermark_enabled else ''
        return f"{drm} {watermark}".strip()
    security_status.short_description = _('Security')
    
@admin.register(Quiz, site=admin_site)
class QuizAdmin(admin.ModelAdmin):
    inlines = [QuestionInline]
    list_display = ('content_title', 'passing_score', 'time_limit')
    search_fields = ('content__title',)
    
    def content_title(self, obj):
        return obj.content.title
    content_title.short_description = _('Quiz Title')

# --------------------------------------
# Enrollment and Progress Admin
# --------------------------------------
@admin.register(Enrollment, site=admin_site)
class EnrollmentAdmin(ExportMixin, admin.ModelAdmin):
    list_display = ('student', 'course', 'status', 'progress_bar', 'enrolled_date', 'last_accessed')
    list_filter = ('status', 'course', 'enrolled_date')
    search_fields = ('student__username', 'course__title')
    raw_id_fields = ('student', 'course')
    date_hierarchy = 'enrolled_date'
    actions = ['mark_as_completed']
    
    def progress_bar(self, obj):
        color = 'green' if obj.progress > 70 else 'orange' if obj.progress > 30 else 'red'
        return format_html(
            f'<div style="width: 100%; background: #eee; border-radius: 5px; text-align: center; position: relative;">'
            f'<div style="width: {obj.progress}%; background: {color}; height: 20px; border-radius: 5px;"></div>'
            f'<span style="position: absolute; top: 0; left: 0; right: 0; color: #333; font-weight: bold; line-height: 20px;">{obj.progress}%</span>'
            f'</div>'
        )
    progress_bar.short_description = _('Progress')
    
    @admin.action(description=_('Mark selected as Completed (Progress 100%)'))
    def mark_as_completed(self, request, queryset):
        count = queryset.update(status='completed', progress=100)
        self.message_user(request, f'{count} enrollments marked as completed.', messages.SUCCESS)

# --------------------------------------
# Security & Analytics Admin
# --------------------------------------
@admin.register(SecurityPolicy, site=admin_site)
class SecurityPolicyAdmin(admin.ModelAdmin):
    list_display = ('name', 'scope', 'max_devices_per_user', 'restrictions_summary', 'drm_level')
    list_filter = ('is_global', 'drm_level', 'geo_restriction_enabled')
    filter_horizontal = ('courses',)
    
    fieldsets = (
        (_('Policy Scope'), {'fields': ('name', 'description', 'is_global', 'courses')}),
        (_('Access Limits'), {'fields': ('max_devices_per_user', 'max_views_per_content', 'access_token_expiry')}),
        (_('Restrictions'), {'fields': ('geo_restriction_enabled', 'allowed_countries', 'ip_restriction_enabled', 'allowed_ips')}),
        (_('Content Protection'), {'fields': ('prevent_screen_capture', 'prevent_right_click', 'prevent_dev_tools', 'watermark_text', 'drm_level')}),
    )

    def scope(self, obj):
        if obj.is_global:
            return format_html('<strong style="color:red;">🌐 GLOBAL</strong>')
        return f"Applied to {obj.courses.count()} courses"
    scope.short_description = _('Scope')

    def restrictions_summary(self, obj):
        summary = []
        if obj.geo_restriction_enabled: summary.append('Geo')
        if obj.ip_restriction_enabled: summary.append('IP')
        if obj.prevent_screen_capture: summary.append('Screen Capture')
        return ', '.join(summary) if summary else 'None'
    restrictions_summary.short_description = _('Active Restrictions')
    
@admin.register(ContentView, site=admin_site)
class ContentViewAdmin(ReadOnlyAdminMixin, ExportMixin, admin.ModelAdmin):
    list_display = ('student', 'content', 'ip_address', 'view_time', 'view_duration_formatted')
    list_filter = ('view_time', 'content__module__course')
    search_fields = ('student__username', 'content__title', 'ip_address')
    date_hierarchy = 'view_time'

    def view_duration_formatted(self, obj):
        return timedelta(seconds=obj.view_duration)
    view_duration_formatted.short_description = _('View Duration')

@admin.register(UserDevice, site=admin_site)
class UserDeviceAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = ('user', 'device_name', 'device_type', 'is_trusted', 'last_active')
    list_filter = ('device_type', 'is_trusted')
    search_fields = ('user__username', 'device_name')

# --------------------------------------
# Payment & Notification Admin
# --------------------------------------
@admin.register(PaymentTransaction, site=admin_site)
class PaymentTransactionAdmin(ReadOnlyAdminMixin, ExportMixin, admin.ModelAdmin):
    list_display = ('student', 'course', 'amount', 'status_badge', 'payment_method', 'transaction_date')
    list_filter = ('status', 'payment_method', 'transaction_date')
    search_fields = ('student__username', 'course__title', 'transaction_id')
    
    def status_badge(self, obj):
        colors = {'successful': 'green', 'pending': 'orange', 'failed': 'red', 'refunded': 'purple'}
        return format_html(f'<strong style="color: {colors.get(obj.status, "gray")};">{obj.get_status_display()}</strong>')
    status_badge.short_description = _('Status')

@admin.register(Notification, site=admin_site)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read')
    search_fields = ('user__username', 'title', 'message')
    raw_id_fields = ('user',)
    actions = ['mark_as_read', 'mark_as_unread']

    @admin.action(description=_('Mark selected as read'))
    def mark_as_read(self, request, queryset):
        count = queryset.update(is_read=True)
        self.message_user(request, f'{count} notifications marked as read.', messages.SUCCESS)
        
    @admin.action(description=_('Mark selected as unread'))
    def mark_as_unread(self, request, queryset):
        count = queryset.update(is_read=False)
        self.message_user(request, f'{count} notifications marked as unread.', messages.SUCCESS)

# Register remaining simple models for completeness
admin_site.register(Module)
admin_site.register(Question)
admin_site.register(QuestionOption)
admin_site.register(Assignment)
admin_site.register(TextContent)
admin_site.register(Video)
admin_site.register(Document)
admin_site.register(ContentProgress)