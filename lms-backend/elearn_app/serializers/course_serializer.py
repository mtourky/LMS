from rest_framework import serializers
from django.utils.text import slugify
from ..models import Course, Enrollment
from django.conf import settings
from .module_serializer import ModuleSerializer

class SafeImageField(serializers.Field):
    """Custom field to safely serialize ImageSpecField URLs with absolute paths"""
    def to_representation(self, value):
        if not value:
            return None
        try:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(value.url)
            return f"{settings.DEFAULT_HOST}{value.url}"
        except Exception as e:
            print(f"Error accessing image URL: {e}")
            return None
        
class CourseSerializer(serializers.ModelSerializer):
    instructor_name = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()
    enrollment_count = serializers.SerializerMethodField()
    student_progress = serializers.SerializerMethodField()
    cover_image_square = SafeImageField(read_only=True)
    instructor_profile_picture = serializers.SerializerMethodField()
    is_enrolled = serializers.SerializerMethodField()
    # modules = ModuleSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'slug', 'description', 'instructor', 'instructor_name',
            'category', 'category_name', 'cover_image_square', 'status', 'price',
            'created_at', 'updated_at', 'is_featured', 'enrollment_limit',
            'access_level', 'content_security_level', 'enrollment_count',
            'student_progress','instructor_profile_picture','is_enrolled', 
            # ,'modules'
        ]
        extra_kwargs = {
            'slug': {'read_only': True},
            'instructor': {'read_only': True}
        }
    
    def get_instructor_name(self, obj):
        return f"{obj.instructor.first_name} {obj.instructor.last_name}"
    
    def get_category_name(self, obj):
        if obj.category:
            return obj.category.name
        return None
    
    def get_enrollment_count(self, obj):
        return obj.enrollments.count()
    
    def get_student_progress(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                enrollment = Enrollment.objects.get(
                    student=request.user,
                    course=obj
                )
                return enrollment.progress
            except Enrollment.DoesNotExist:
                pass
        return None
    
    def get_instructor_profile_picture(self, obj):
        if obj.instructor and obj.instructor.profile_picture_thumbnail:
            try:
                request = self.context.get('request')
                if request:
                    return request.build_absolute_uri(obj.instructor.profile_picture_thumbnail.url)
                return f"{settings.DEFAULT_HOST}{obj.instructor.profile_picture_thumbnail.url}"
            except Exception as e:
                print(f"Error accessing instructor profile picture URL: {e}")
                return None
        return None
    
    def create(self, validated_data):
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            validated_data['instructor'] = request.user
        validated_data['slug'] = slugify(validated_data['title'])
        return super().create(validated_data)
    
    
    def get_is_enrolled(self, obj):
        """
        Checks if the user making the request is enrolled in the course.
        `obj` is the course instance being serialized.
        """
        # The request object is available in the context because
        # DRF's ViewSets automatically provide it.
        request = self.context.get('request')

        # If there is no request or the user is not authenticated, they can't be enrolled.
        if not request or not request.user.is_authenticated:
            return False

        # Use .exists() for an efficient database check (returns True/False)
        return Enrollment.objects.filter(course=obj, student=request.user).exists()
