import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { enrollCourse } from '../api';

export const useEnrollment = (courseId, moduleId) => {
  const navigate = useNavigate();
  const [enrollmentStatus, setEnrollmentStatus] = useState({
    isLoading: false,
    success: false,
    error: null,
  });
  const [snackbarOpen, setSnackbarOpen] = useState(false);

  const enrollMutation = useMutation({
    mutationFn: () => enrollCourse(courseId),
    onMutate: () => {
      setEnrollmentStatus({ isLoading: true, success: false, error: null });
    },
    onSuccess: () => {
      setEnrollmentStatus({ isLoading: false, success: true, error: null });
      setSnackbarOpen(true);
    },
    onError: (error) => {
      let errorMessage = 'Failed to enroll. Please try again.';
      const status = error.response?.status;
      const detail = error.response?.data?.detail || error.message || 'Something went wrong';

      if (status === 401) {
        errorMessage = 'Please log in to enroll in this course.';
        navigate('/login', { state: { from: `/courses/${courseId}/modules/${moduleId || ''}` } });
      } else if (status === 400 && detail.toLowerCase().includes('already enrolled')) {
        errorMessage = 'You are already enrolled in this course.';
      } else if (status === 400 && detail.toLowerCase().includes('enrollment limit')) {
        errorMessage = 'This course has reached its enrollment limit.';
      } else if (status === 402) {
        errorMessage = `Payment of $${error.response.data.price || 'unknown'} is required to enroll.`;
        navigate(`/courses/${courseId}/payment`);
      } else if (status === 429) {
        errorMessage = 'Too many requests. Please try again later.';
      } else {
        errorMessage = detail;
      }

      setEnrollmentStatus({ isLoading: false, success: false, error: errorMessage });
    },
  });

  const handleEnroll = () => {
    if (!localStorage.getItem('access_token')) {
      navigate('/login', { state: { from: `/courses/${courseId}/modules/${moduleId || ''}` } });
      return;
    }
    enrollMutation.mutate();
  };

  return {
    enrollmentStatus,
    snackbarOpen,
    setSnackbarOpen,
    handleEnroll,
    enrollMutation,
  };
};

export default useEnrollment;
