import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link as RouterLink } from 'react-router-dom';
import {
  Box,
  Grid,
  Card,
  CardContent,
  CardActions,
  Typography,
  Button,
  CircularProgress,
  Alert,
  IconButton,
  CardMedia,
} from '@mui/material';
import { School, ErrorOutline } from '@mui/icons-material';
import { getCourses } from '../api';

function CourseList() {
  const {
    data: courses,
    isLoading,
    error,
  } = useQuery({
    queryKey: ['courses'],
    queryFn: getCourses,
  });

  return (
    <Box sx={{ maxWidth: 1200, mx: 'auto', px: 2, bgcolor: 'background.default' }}>
      <Typography variant="h3" align="center" gutterBottom sx={{ fontWeight: 'bold', mb: 4, color: 'text.primary' }}>
        Explore Our Courses
      </Typography>
      {isLoading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
          <CircularProgress sx={{ color: 'accent.main' }} />
        </Box>
      ) : error ? (
        <Alert severity="error" icon={<ErrorOutline />} sx={{ maxWidth: 600, mx: 'auto', mt: 4, bgcolor: 'background.paper' }}>
          Error: {error.message}
        </Alert>
      ) : courses && courses.results && courses.results.length > 0 ? (
        <Grid container spacing={3}>
          {courses.results.map((course) => (
            <Grid item xs={12} sm={6} md={4} key={course.id}>
              <Card
                sx={{
                  height: '100%',
                  display: 'flex',
                  minHeight: 300,
                  flexDirection: 'column',
                  bgcolor: 'background.paper',
                  transition: 'transform 0.3s',
                  '&:hover': { transform: 'scale(1.03)' },
                }}
              >
                {course.cover_image_square && (
                  <CardMedia component="img" height="200" width="300" image={course.cover_image_square} alt={`${course.title} cover`} />
                )}
                <CardContent sx={{ flexGrow: 1 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <IconButton disabled sx={{ mr: 1 }}>
                      <School sx={{ color: 'accent.main' }} />
                    </IconButton>
                    <Typography variant="h6" sx={{ fontWeight: 'bold', color: 'text.primary' }}>
                      {course.title}
                    </Typography>
                  </Box>
                  <Typography variant="body2" sx={{ mb: 1, color: 'text.secondary' }}>
                    Category: {course.category_name || 'N/A'}
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'text.secondary' }}>
                    Instructor: {course.instructor_name || 'Unknown'}
                  </Typography>
                </CardContent>
                <CardActions sx={{ p: 2, pt: 0 }}>
                  <Button
                    component={RouterLink}
                    to={`/courses/${course.id}`}
                    variant="contained"
                    fullWidth
                    sx={{
                      bgcolor: 'primary.main',
                      color: 'primary.contrastText',
                      '&:hover': { bgcolor: 'primary.dark' },
                      textTransform: 'none',
                    }}
                  >
                    View Course
                  </Button>
                </CardActions>
              </Card>
            </Grid>
          ))}
        </Grid>
      ) : (
        <Typography variant="h6" align="center" sx={{ mt: 4, color: 'text.primary' }}>
          No courses available.
        </Typography>
      )}
    </Box>
  );
}

export default CourseList;
