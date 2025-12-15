// components/BackButton.js
import React from 'react';
import { Button } from '@mui/material';
import { ArrowBack } from '@mui/icons-material';
import { Link as RouterLink } from 'react-router-dom';

const BackButton = ({ to, label = 'Back', sx = {} }) => (
  <Button
    component={RouterLink}
    to={to}
    startIcon={<ArrowBack />}
    sx={{
      mb: 2,
      textTransform: 'none',
      color: 'text.primary',
      '&:hover': { bgcolor: 'action.hover' },
      ...sx,
    }}
  >
    {label}
  </Button>
);

export default BackButton;
