import React from 'react';
import { Box, Typography, Button, Alert, Paper, CircularProgress } from '@mui/material';
import { Lock, CheckCircle } from '@mui/icons-material';

const EnrollmentError = ({ error, enrollmentStatus, handleEnroll }) => {
  // Handle string errors or errors without response
  if (
    !error ||
    (typeof error !== 'string' && (!error.response || error.response.status !== 403 || error.response.data?.error_code !== '-63'))
  ) {
    return (
      <Alert severity="error" sx={{ maxWidth: 600, mx: 'auto', mt: 4, bgcolor: 'background.paper' }}>
        Error: {typeof error === 'string' ? error : error?.message || 'Something went wrong.'}
      </Alert>
    );
  }

  return (
    <Paper elevation={3} sx={{ maxWidth: 600, mx: 'auto', mt: 4, p: 3, textAlign: 'center', bgcolor: 'background.paper' }}>
      <Lock sx={{ fontSize: 40, color: 'error.main', mb: 2 }} />
      <Typography variant="h6" sx={{ color: 'text.primary', mb: 2 }}>
        Enrollment Required
      </Typography>
      <Typography variant="body1" sx={{ color: 'text.secondary', mb: 3 }}>
        You must enroll in this course to access its content.
      </Typography>
      {enrollmentStatus.isLoading ? (
        <CircularProgress size={24} sx={{ color: 'primary.main' }} />
      ) : enrollmentStatus.success ? (
        <Box sx={{ textAlign: 'center' }}>
          <CheckCircle sx={{ color: 'success.main', fontSize: 40, mb: 1 }} />
          <Typography variant="body1" sx={{ color: 'success.main' }}>
            Successfully enrolled! Loading content...
          </Typography>
        </Box>
      ) : (
        <Button
          variant="contained"
          color="primary"
          onClick={handleEnroll}
          sx={{ textTransform: 'none' }}
          disabled={enrollmentStatus.isLoading}
        >
          Enroll Now
        </Button>
      )}
      {enrollmentStatus.error && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {typeof enrollmentStatus.error === 'string' ? enrollmentStatus.error : enrollmentStatus.error?.message || 'Something went wrong.'}
        </Alert>
      )}
    </Paper>
  );
};

export default EnrollmentError;
