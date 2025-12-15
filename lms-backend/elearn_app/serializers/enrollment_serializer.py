from rest_framework import serializers
from ..models import Enrollment

class EnrollmentSerializer(serializers.ModelSerializer):
    course_title = serializers.SerializerMethodField()
    student_name = serializers.SerializerMethodField()

    class Meta:
        model = Enrollment
        fields = [
            'id', 'student', 'student_name', 'course', 'course_title',
            'enrolled_date', 'expiry_date', 'status', 'progress',
            'last_accessed'
        ]
    
    def get_course_title(self, obj):
        return obj.course.title
    
    def get_student_name(self, obj):
        return f"{obj.student.first_name} {obj.student.last_name}"
