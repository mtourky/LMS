import React, { useEffect } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useParams, Link as RouterLink } from 'react-router-dom';
import { getCourse, getModules } from '../api';
import {
  Box,
  Card,
  CardContent,
  Typography,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  CircularProgress,
  Alert,
  Button,
  Avatar,
  Snackbar,
} from '@mui/material';
import { School, Person, Category, Group, ArrowBack, ErrorOutline } from '@mui/icons-material';
import useEnrollment from '../hooks/useEnrollment';
import EnrollmentError from '../components/EnrollmentError';

function CourseDetail() {
  const { id } = useParams();
  const queryClient = useQueryClient();

  // Enrollment hook
  const { enrollmentStatus, handleEnroll, snackbarOpen, setSnackbarOpen } = useEnrollment(id, null);

  // Fetch course data
  const {
    data: course,
    isLoading: courseLoading,
    error: courseError,
  } = useQuery({
    queryKey: ['course', id],
    queryFn: () => getCourse(id),
  });

  // Fetch modules data
  const {
    data: modules,
    isLoading: modulesLoading,
    error: modulesError,
  } = useQuery({
    queryKey: ['modules', id],
    queryFn: () => getModules(id),
    enabled: !!course,
  });

  // Refetch course and modules after successful enrollment
  useEffect(() => {
    if (enrollmentStatus.success) {
      queryClient.invalidateQueries(['course', id]);
      queryClient.invalidateQueries(['modules', id]);
    }
  }, [enrollmentStatus.success, queryClient, id]);

  const handleCloseSnackbar = () => {
    setSnackbarOpen(false);
  };

  const isEnrolled = course?.is_enrolled || enrollmentStatus.success;

  return (
    <Box sx={{ py: 4, bgcolor: 'background.default' }}>
      <Button
        component={RouterLink}
        to="/courses"
        startIcon={<ArrowBack />}
        sx={{
          mb: 2,
          textTransform: 'none',
          color: 'text.primary',
          '&:hover': { bgcolor: 'action.hover' },
        }}
      >
        Back to Courses
      </Button>
      {courseLoading || modulesLoading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
          <CircularProgress sx={{ color: 'accent.main' }} />
        </Box>
      ) : courseError ? (
        courseError.response?.status === 403 && courseError.response?.data?.error_code === '-63' ? (
          <EnrollmentError error={courseError} enrollmentStatus={enrollmentStatus} handleEnroll={handleEnroll} />
        ) : (
          <Alert severity="error" sx={{ maxWidth: 600, mx: 'auto', mt: 4, bgcolor: 'background.paper' }}>
            Error: {courseError.message || 'Something went wrong.'}
          </Alert>
        )
      ) : modulesError ? (
        modulesError.response?.status === 403 && modulesError.response?.data?.error_code === '-63' ? (
          <EnrollmentError error={modulesError} enrollmentStatus={enrollmentStatus} handleEnroll={handleEnroll} />
        ) : (
          <Alert severity="error" sx={{ maxWidth: 600, mx: 'auto', mt: 4, bgcolor: 'background.paper' }}>
            Error loading modules: {modulesError.message || 'Something went wrong.'}
          </Alert>
        )
      ) : course ? (
        <Card sx={{ bgcolor: 'background.paper' }}>
          <CardContent>
            <Typography variant="h4" sx={{ fontWeight: 'bold', color: 'text.primary', mb: 2 }}>
              {course.title}
            </Typography>
            <Typography variant="body1" sx={{ mb: 3, color: 'text.secondary' }}>
              {course.description || 'No description available.'}
            </Typography>
            <Box sx={{ mb: 3 }}>
              {/* ... course info (instructor, category, etc.) remains the same ... */}
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <Person sx={{ mr: 1, color: 'accent.main' }} />
                <Avatar
                  src={course.instructor_profile_picture}
                  alt={course.instructor_name || 'Unknown'}
                  sx={{ width: 40, height: 40, mr: 1 }}
                  onError={(e) => {
                    console.error(`Failed to load profile picture for ${course.instructor_name}: ${course.instructor_profile_picture}`);
                  }}
                />
                <Typography variant="body2" sx={{ color: 'text.primary' }}>
                  <strong>Instructor:</strong> {course.instructor_name || 'Unknown'}
                </Typography>
              </Box>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <Category sx={{ mr: 1, color: 'accent.main' }} />
                <Typography variant="body2" sx={{ color: 'text.primary' }}>
                  <strong>Category:</strong> {course.category_name || 'N/A'}
                </Typography>
              </Box>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <Group sx={{ mr: 1, color: 'success.main' }} />
                <Typography variant="body2" sx={{ color: 'text.primary' }}>
                  <strong>Enrollments:</strong> {course.enrollment_count || 0}
                </Typography>
              </Box>
            </Box>

            {/* --- MODIFICATION START --- */}
            <Box sx={{ mb: 3 }}>
              <Button
                variant="contained"
                color="primary"
                onClick={handleEnroll}
                // The button is disabled if the user is enrolled or enrollment is loading
                disabled={isEnrolled || enrollmentStatus.isLoading}
                sx={{ textTransform: 'none' }}
              >
                {
                  enrollmentStatus.isLoading ? (
                    <CircularProgress size={24} color="inherit" />
                  ) : isEnrolled ? (
                    'Enrolled' // Text when disabled
                  ) : (
                    'Enroll Now'
                  ) // Text when enabled
                }
              </Button>

              {/* Show enrollment error if one occurs */}
              {enrollmentStatus.error && !isEnrolled && (
                <Box sx={{ mt: 2 }}>
                  <Alert severity="error" sx={{ maxWidth: 600 }}>
                    {enrollmentStatus.error}
                  </Alert>
                </Box>
              )}
            </Box>
            {/* --- MODIFICATION END --- */}

            <Divider sx={{ mb: 3, bgcolor: 'secondary.main' }} />
            <Typography variant="h5" sx={{ fontWeight: 'bold', mb: 2, color: 'text.primary' }}>
              Modules
            </Typography>
            {modules && modules.length > 0 ? (
              <List>
                {modules.map((module) => (
                  <ListItem key={module.id} sx={{ py: 1 }}>
                    <ListItemIcon>
                      <School sx={{ color: 'accent.main' }} />
                    </ListItemIcon>
                    <ListItemText
                      primary={
                        <Box
                          component={RouterLink}
                          to={`/courses/${id}/modules/${module.id}`}
                          sx={{
                            textDecoration: 'none',
                            color: 'text.primary',
                            transition: 'color 0.3s',
                            '&:hover': {
                              color: 'success.light',
                            },
                          }}
                        >
                          {module.title}
                        </Box>
                      }
                      secondary={`${module.content_count || 0} content${(module.content_count || 0) !== 1 ? 's' : ''}`}
                      slotProps={{
                        secondaryTypography: {
                          sx: { color: 'text.secondary' },
                        },
                      }}
                    />
                  </ListItem>
                ))}
              </List>
            ) : (
              <Typography variant="body2" sx={{ color: 'text.secondary' }}>
                No modules available.
              </Typography>
            )}
          </CardContent>
        </Card>
      ) : (
        <Typography variant="h6" align="center" sx={{ mt: 4, color: 'text.primary' }}>
          Course not found.
        </Typography>
      )}
      <Snackbar
        open={snackbarOpen}
        autoHideDuration={4000}
        onClose={handleCloseSnackbar}
        message="Successfully enrolled in course!"
        action={
          <Button color="inherit" size="small" onClick={handleCloseSnackbar}>
            Close
          </Button>
        }
      />
    </Box>
  );
}

export default CourseDetail;
