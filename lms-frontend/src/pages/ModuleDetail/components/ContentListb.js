// components/ContentList.js
import React from 'react';
import { List, ListItem, ListItemIcon, ListItemText, Button, Typography } from '@mui/material';
import { School, PlayArrow } from '@mui/icons-material';
import parse from 'html-react-parser';

const ContentList = ({ contents, handleGetToken }) => {
  const renderContentDetails = (content) => {
    if (content.content_details && content.content_details.html_content) {
      return <div>{parse(content.content_details.html_content)}</div>;
    }
    return content.description || 'No description';
  };

  return contents && contents.length > 0 ? (
    <List>
      {contents.map((content) => (
        <ListItem key={content.id} sx={{ py: 0.5 }}>
          <ListItemIcon>
            <School sx={{ color: 'accent.main' }} />
          </ListItemIcon>
          <ListItemText
            primary={content.title}
            secondary={
              content.progress
                ? `Progress: ${content.progress.percentage}% (${content.progress.is_completed ? 'Completed' : 'In Progress'})`
                : renderContentDetails(content)
            }
            primaryTypographyProps={{ sx: { color: 'text.primary' } }}
            secondaryTypographyProps={{ sx: { color: 'text.secondary' } }}
          />
          {content.content_type === 'video' && (
            <Button variant="contained" startIcon={<PlayArrow />} onClick={() => handleGetToken(content.id)} sx={{ ml: 2 }}>
              Play
            </Button>
          )}
        </ListItem>
      ))}
    </List>
  ) : (
    <Typography variant="body2" sx={{ color: 'text.secondary' }}>
      No contents available.
    </Typography>
  );
};

export default ContentList;
