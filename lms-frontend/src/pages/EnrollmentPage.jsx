import React, { useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useParams, useNavigate } from 'react-router-dom';
import { Box, Typography, Button, CircularProgress, Paper, Divider, Skeleton, Snackbar } from '@mui/material';
import { ArrowBack, CheckCircle } from '@mui/icons-material';
import { getCourse } from '../api';
import useEnrollment from '../hooks/useEnrollment';
import EnrollmentError from '../components/EnrollmentError';
function EnrollmentPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  // Fetch course info
  const {
    data: course,
    isLoading: isCourseLoading,
    error: courseError,
  } = useQuery({
    queryKey: ['course', id],
    queryFn: () => getCourse(id),
    retry: (failureCount, error) => {
      if (error.response?.status === 404 || error.response?.status === 429) return false;
      return failureCount < 3;
    },
    enabled: !!localStorage.getItem('access_token'),
  });

  // Use the centralized enrollment logic
  const { enrollmentStatus, snackbarOpen, setSnackbarOpen, handleEnroll } = useEnrollment(id, null);

  useEffect(() => {
    if (!localStorage.getItem('access_token')) {
      navigate('/login', { state: { from: `/courses/${id}/enroll` } });
    }
  }, [navigate, id]);

  return (
    <Box sx={{ py: 4, bgcolor: 'background.default', minHeight: '100vh' }}>
      <Button
        onClick={() => navigate(-1)}
        startIcon={<ArrowBack />}
        sx={{ mb: 3, textTransform: 'none', color: 'text.primary', '&:hover': { bgcolor: 'action.hover' } }}
        aria-label="Back to previous page"
      >
        Back
      </Button>

      <Paper elevation={3} sx={{ maxWidth: 600, mx: 'auto', p: 3, bgcolor: 'background.paper' }}>
        {isCourseLoading ? (
          <Box sx={{ maxWidth: 600, mx: 'auto' }}>
            <Skeleton variant="text" width="60%" height={40} sx={{ mb: 2 }} />
            <Skeleton variant="text" width="80%" height={20} sx={{ mb: 2 }} />
            <Skeleton variant="rectangular" height={100} />
          </Box>
        ) : courseError ? (
          <EnrollmentError error={courseError} enrollmentStatus={enrollmentStatus} handleEnroll={handleEnroll} />
        ) : course ? (
          <>
            <Typography variant="h5" sx={{ fontWeight: 'bold', color: 'text.primary', mb: 2 }}>
              Enroll in {course.title}
            </Typography>
            <Typography variant="body1" sx={{ color: 'text.secondary', mb: 3 }}>
              {course.description || 'Join this course to start learning today!'}
            </Typography>
            {course.access_level === 'paid' && (
              <Typography variant="body2" sx={{ color: 'text.secondary', mb: 3 }}>
                Price: ${course.price}
                {course.enrollment_limit && ` | Limited to ${course.enrollment_limit} students`}
              </Typography>
            )}
            <Divider sx={{ mb: 3, bgcolor: 'secondary.main' }} />

            {enrollmentStatus.success ? (
              <Box sx={{ textAlign: 'center' }}>
                <CheckCircle sx={{ fontSize: 40, color: 'success.main', mb: 2 }} />
                <Typography variant="h6" sx={{ color: 'text.primary', mb: 2 }}>
                  Successfully Enrolled!
                </Typography>
                <Typography variant="body1" sx={{ color: 'text.secondary', mb: 3 }}>
                  You will be redirected to the course page shortly.
                </Typography>
                <Button
                  variant="contained"
                  color="primary"
                  onClick={() => navigate(`/courses/${id}`)}
                  sx={{ textTransform: 'none' }}
                  aria-label="Go to course"
                >
                  Go to Course Now
                </Button>
              </Box>
            ) : (
              <>
                {enrollmentStatus.error && (
                  <EnrollmentError error={enrollmentStatus.error} enrollmentStatus={enrollmentStatus} handleEnroll={handleEnroll} />
                )}
                <Button
                  variant="contained"
                  color="primary"
                  onClick={handleEnroll}
                  disabled={enrollmentStatus.isLoading}
                  sx={{ textTransform: 'none' }}
                >
                  {enrollmentStatus.isLoading ? <CircularProgress size={20} /> : 'Enroll Now'}
                </Button>
              </>
            )}
          </>
        ) : null}
      </Paper>

      <Snackbar open={snackbarOpen} onClose={() => setSnackbarOpen(false)} autoHideDuration={3000} message="Successfully Enrolled!" />
    </Box>
  );
}

export default EnrollmentPage;
