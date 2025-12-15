import React from 'react';
import { Box, Typography } from '@mui/material';
import ContentRenderer from './ContentRenderer';

const ContentList = ({ contents, handleGetToken }) => {
  if (!contents || contents.length === 0) {
    return (
      <Box sx={{ textAlign: 'center', py: 4 }}>
        <Typography variant="body1" color="text.secondary">
          No content available for this module.
        </Typography>
      </Box>
    );
  }

  // Sort contents by order
  const sortedContents = [...contents].sort((a, b) => a.order - b.order);

  return (
    <Box>
      {sortedContents.map((content, index) => (
        <ContentRenderer key={content.id} content={content} handleGetToken={handleGetToken} />
      ))}
    </Box>
  );
};

export default ContentList;
