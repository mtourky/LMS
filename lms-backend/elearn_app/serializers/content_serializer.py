from rest_framework import serializers
from ..models import Content, Module, Enrollment, ContentProgress, TextContent, Quiz
from .quiz_serializer import QuizSerializer  # Import QuizSerializer
import markdown

class ContentSerializer(serializers.ModelSerializer):
    content_details = serializers.SerializerMethodField()
    module_title = serializers.SerializerMethodField()
    progress = serializers.SerializerMethodField()

    class Meta:
        model = Content
        fields = [
            'id', 'module', 'module_title', 'title', 'content_type',
            'order', 'description', 'duration', 'is_downloadable',
            'is_preview', 'drm_enabled', 'watermark_enabled',
            'created_at', 'updated_at', 'content_details', 'progress'
        ]
    
    def get_module_title(self, obj):
        return obj.module.title
    
    def get_content_details(self, obj):
        if obj.content_type == 'text':
            try:
                text_content_obj = obj.text_content
                raw_content = text_content_obj.html_content
                
                if not raw_content:
                    return {'html_content': '', 'word_count': 0, 'estimated_reading_time': 0}

                html = markdown.markdown(
                    raw_content, 
                    extensions=['fenced_code', 'codehilite', 'nl2br']
                )
                return {
                    'html_content': html,
                    'word_count': len(raw_content.split()),
                    'estimated_reading_time': max(1, len(raw_content.split()) // 200)
                }
            except TextContent.DoesNotExist:
                return {'html_content': None, 'word_count': 0, 'estimated_reading_time': 0}
            except Exception:
                pass
        
        elif obj.content_type == 'quiz':
            try:
                quiz = Quiz.objects.get(content=obj)
                serializer = QuizSerializer(quiz, context=self.context)
                return serializer.data
            except Quiz.DoesNotExist:
                return {}
            except Exception:
                pass
                
        return {}
    
    def get_progress(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                enrollment = Enrollment.objects.get(
                    student=request.user,
                    course=obj.module.course
                )
                try:
                    progress = ContentProgress.objects.get(
                        enrollment=enrollment,
                        content=obj
                    )
                    return {
                        'percentage': progress.progress_percentage,
                        'is_completed': progress.is_completed,
                        'last_position': progress.last_position,
                        'last_accessed': progress.last_accessed,
                    }
                except Exception:
                    pass
            except Exception:
                pass
        return None