// components/ModuleDetail.js
import React from 'react';
import { useParams } from 'react-router-dom';
import { Box, Typography, Divider, CircularProgress, Snackbar, Button } from '@mui/material';
import { getContentToken } from '../../api';
import { useEnrollment } from '../../hooks/useEnrollment';
import BackButton from '../../components/BackButton';
import { useModuleData } from './hooks/useModuleData';

import EnrollmentError from '../../components/EnrollmentError';
import ContentList from './components/ContentList';

const ModuleDetail = () => {
  const { id, moduleId } = useParams();
  const { module, isModuleLoading, moduleError, contents, isContentsLoading, contentsError, queryClient } = useModuleData(moduleId);
  const { enrollmentStatus, snackbarOpen, setSnackbarOpen, handleEnroll, enrollMutation } = useEnrollment(id, moduleId);

  const handleGetToken = async (contentId) => {
    try {
      const response = await getContentToken(contentId);
      console.log('Token:', response.token);
      // Handle token (e.g., open video player)
    } catch (err) {
      console.error('Error fetching token:', err);
    }
  };

  const handleCloseSnackbar = () => {
    setSnackbarOpen(false);
  };

  // Handle enrollment success to refetch data
  if (enrollmentStatus.success) {
    setTimeout(() => {
      queryClient.refetchQueries(['module', moduleId]);
      queryClient.refetchQueries(['moduleContents', moduleId]);
    }, 1000);
  }

  return (
    <Box sx={{ py: 4, bgcolor: 'background.default' }}>
      <BackButton to={`/courses/${id}`} label="Back to Course" />

      {isModuleLoading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
          <CircularProgress sx={{ color: 'accent.main' }} />
        </Box>
      ) : moduleError ? (
        <EnrollmentError error={moduleError} enrollmentStatus={enrollmentStatus} handleEnroll={handleEnroll} />
      ) : module ? (
        <Box sx={{ bgcolor: 'background.paper', p: 2 }}>
          <Typography variant="h5" sx={{ fontWeight: 'bold', color: 'text.primary', mb: 2 }}>
            {module.title}
          </Typography>
          <Typography variant="body2" sx={{ color: 'text.secondary', mb: 2 }}>
            {module.description || 'No description available.'}
          </Typography>
          <Divider sx={{ mb: 2, bgcolor: 'secondary.main' }} />
          <Typography variant="h6" sx={{ fontWeight: 'bold', mb: 2, color: 'text.primary' }}>
            Contents ({contents?.length || 0})
          </Typography>
          {isContentsLoading ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', mt: 2 }}>
              <CircularProgress sx={{ color: 'accent.main' }} />
            </Box>
          ) : contentsError ? (
            <EnrollmentError error={contentsError} enrollmentStatus={enrollmentStatus} handleEnroll={handleEnroll} />
          ) : (
            <ContentList contents={contents} handleGetToken={handleGetToken} />
          )}
        </Box>
      ) : (
        <Typography variant="h6" align="center" sx={{ mt: 4, color: 'text.primary' }}>
          Module not found.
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
};

export default ModuleDetail;
