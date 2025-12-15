import React from 'react';
import TextContentRenderer from './TextContentRenderer';
import QuizContentRenderer from './QuizContentRenderer'; // Import the new component
import { Box, Typography, Paper, Button } from '@mui/material';
import { PlayArrow, Description, Quiz } from '@mui/icons-material';

const ContentRenderer = ({ content, handleGetToken }) => {
  const renderContent = () => {
    switch (content.content_type) {
      case 'text':
        return <TextContentRenderer content={content} title={content.title} description={content.description} />;

      case 'video':
        return (
          <Paper elevation={1} sx={{ p: 3, mb: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <PlayArrow sx={{ mr: 1, color: 'primary.main' }} />
              <Typography variant="h6">{content.title}</Typography>
            </Box>
            {content.description && (
              <Typography variant="body2" color="text.secondary" gutterBottom>
                {content.description}
              </Typography>
            )}
            <Button variant="contained" startIcon={<PlayArrow />} onClick={() => handleGetToken(content.id)} sx={{ mt: 2 }}>
              Watch Video
            </Button>
          </Paper>
        );

      case 'document':
        return (
          <Paper elevation={1} sx={{ p: 3, mb: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <Description sx={{ mr: 1, color: 'primary.main' }} />
              <Typography variant="h6">{content.title}</Typography>
            </Box>
            {content.description && (
              <Typography variant="body2" color="text.secondary" gutterBottom>
                {content.description}
              </Typography>
            )}
            <Button variant="contained" startIcon={<Description />} onClick={() => handleGetToken(content.id)} sx={{ mt: 2 }}>
              View Document
            </Button>
          </Paper>
        );

      case 'quiz':
        return (
          <QuizContentRenderer content={content} title={content.title} description={content.description} handleGetToken={handleGetToken} />
        );

      default:
        return (
          <Paper elevation={1} sx={{ p: 3, mb: 2 }}>
            <Typography variant="h6" gutterBottom>
              {content.title}
            </Typography>
            <Typography color="text.secondary">Content type not supported: {content.content_type}</Typography>
          </Paper>
        );
    }
  };

  return renderContent();
};

export default ContentRenderer;
