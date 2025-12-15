# your_app/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views
router = DefaultRouter()
router.register(r'users', views.UserViewSet)
router.register(r'courses', views.CourseViewSet, basename='course')
router.register(r'modules', views.ModuleViewSet, basename='module')
router.register(r'contents', views.ContentViewSet, basename='content')
router.register(r'enrollments', views.EnrollmentViewSet, basename='enrollment')

urlpatterns = [

    path('api/', include(router.urls)),

    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
  
    # Authentication
    path('api/auth/', include('rest_framework.urls')),
    
    # Content Streaming
    path('api/videos/<uuid:content_id>/', views.VideoStreamView.as_view(), name='video-stream'),
    path('api/documents/<uuid:content_id>/', views.DocumentAccessView.as_view(), name='document-access'),
    
    # Quizzes
    path('api/quizzes/<uuid:quiz_id>/', views.QuizAttemptView.as_view(), name='quiz-attempt'),
    
    # Progress Tracking
    path('api/progress/<uuid:content_id>/', views.ContentProgressView.as_view(), name='content-progress'),
]
