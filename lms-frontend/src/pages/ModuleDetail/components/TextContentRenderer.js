import React from 'react';
import { Box, Typography, Paper } from '@mui/material';
import { styled } from '@mui/material/styles';

// Styled component for HTML content with proper styling
const StyledContent = styled(Box)(({ theme }) => ({
  fontSize: '1rem',
  lineHeight: 1.7,
  color: theme.palette.text.primary,

  '& p': {
    marginBottom: theme.spacing(2),
    lineHeight: 1.7,
    color: theme.palette.text.primary,
    whiteSpace: 'pre-wrap', // Preserve whitespace and line breaks
  },

  '& h1, & h2, & h3, & h4, & h5, & h6': {
    marginTop: theme.spacing(3),
    marginBottom: theme.spacing(2),
    fontWeight: 'bold',
    color: theme.palette.text.primary,
    lineHeight: 1.3,
  },
  '& h1': { fontSize: '2rem' },
  '& h2': { fontSize: '1.75rem' },
  '& h3': { fontSize: '1.5rem' },
  '& h4': { fontSize: '1.25rem' },
  '& h5': { fontSize: '1.1rem' },
  '& h6': { fontSize: '1rem' },

  '& ul, & ol': {
    marginBottom: theme.spacing(2),
    paddingLeft: theme.spacing(3),
  },
  '& li': {
    marginBottom: theme.spacing(0.5),
    lineHeight: 1.6,
  },

  '& blockquote': {
    margin: theme.spacing(2, 0),
    padding: theme.spacing(2),
    borderLeft: `4px solid ${theme.palette.primary.main}`,
    backgroundColor: theme.palette.mode === 'dark' ? theme.palette.grey[800] : theme.palette.grey[50],
    fontStyle: 'italic',
    borderRadius: theme.shape.borderRadius,
  },

  // Code blocks
  '& pre': {
    backgroundColor: theme.palette.mode === 'dark' ? '#2d3748' : '#f7fafc',
    border: `1px solid ${theme.palette.divider}`,
    padding: theme.spacing(2),
    borderRadius: theme.shape.borderRadius,
    overflow: 'auto',
    marginBottom: theme.spacing(2),
    fontFamily: '"Fira Code", Monaco, Consolas, "Courier New", monospace',
    fontSize: '0.875rem',
    lineHeight: 1.5,
    position: 'relative',

    '&::before': {
      content: '""',
      position: 'absolute',
      top: 0,
      right: 0,
      padding: theme.spacing(0.5, 1),
      backgroundColor: theme.palette.primary.main,
      color: theme.palette.primary.contrastText,
      fontSize: '0.75rem',
      borderBottomLeftRadius: theme.shape.borderRadius,
    },
  },

  // Inline code
  '& code': {
    backgroundColor: theme.palette.mode === 'dark' ? theme.palette.grey[800] : theme.palette.grey[100],
    padding: theme.spacing(0.25, 0.5),
    borderRadius: 4,
    fontFamily: '"Fira Code", Monaco, Consolas, "Courier New", monospace',
    fontSize: '0.875em',
    fontWeight: 500,
    border: `1px solid ${theme.palette.divider}`,
  },

  // Code inside pre blocks should not have background
  '& pre code': {
    backgroundColor: 'transparent',
    padding: 0,
    border: 'none',
    fontSize: 'inherit',
  },

  '& a': {
    color: theme.palette.primary.main,
    textDecoration: 'none',
    '&:hover': {
      textDecoration: 'underline',
    },
  },

  '& img': {
    maxWidth: '100%',
    height: 'auto',
    borderRadius: theme.shape.borderRadius,
    marginBottom: theme.spacing(2),
    boxShadow: theme.shadows[2],
  },

  '& table': {
    width: '100%',
    borderCollapse: 'collapse',
    marginBottom: theme.spacing(2),
    border: `1px solid ${theme.palette.divider}`,
    borderRadius: theme.shape.borderRadius,
    overflow: 'hidden',
  },
  '& th, & td': {
    border: `1px solid ${theme.palette.divider}`,
    padding: theme.spacing(1.5),
    textAlign: 'left',
  },
  '& th': {
    backgroundColor: theme.palette.mode === 'dark' ? theme.palette.grey[800] : theme.palette.grey[100],
    fontWeight: 'bold',
  },

  '& hr': {
    border: 'none',
    height: 2,
    backgroundColor: theme.palette.divider,
    margin: theme.spacing(3, 0),
    borderRadius: 1,
  },

  // Better spacing for content
  '& > *:first-child': {
    marginTop: 0,
  },
  '& > *:last-child': {
    marginBottom: 0,
  },
}));

const TextContentRenderer = ({ content, title, description }) => {
  const { html_content, word_count, estimated_reading_time } = content.content_details || {};

  if (!html_content) {
    return (
      <Paper elevation={1} sx={{ p: 3, mb: 2 }}>
        <Typography variant="h6" gutterBottom>
          {title}
        </Typography>
        <Typography color="text.secondary">No content available.</Typography>
      </Paper>
    );
  }

  return (
    <Paper elevation={1} sx={{ mb: 2 }}>
      {/* Header with metadata */}
      <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
        <Typography variant="h6" gutterBottom>
          {title}
        </Typography>
        {description && (
          <Typography variant="body2" color="text.secondary" gutterBottom>
            {description}
          </Typography>
        )}
        <Box sx={{ display: 'flex', gap: 2, mt: 1 }}>
          {word_count > 0 && (
            <Typography variant="caption" color="text.secondary">
              {word_count} words
            </Typography>
          )}
          {estimated_reading_time > 0 && (
            <Typography variant="caption" color="text.secondary">
              ~{estimated_reading_time} min read
            </Typography>
          )}
        </Box>
      </Box>

      {/* Main content */}
      <StyledContent sx={{ p: 3 }} dangerouslySetInnerHTML={{ __html: html_content }} />
    </Paper>
  );
};

export default TextContentRenderer;
