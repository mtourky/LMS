import React from 'react';
import { Box, Typography, Link } from '@mui/material';

function Footer() {
  return (
    <Box
      sx={{
        py: 3,
        bgcolor: 'background.default',
        color: 'text.primary',
        textAlign: 'center',
        mt: 'auto',
      }}
    >
      <Typography variant="body2">© {new Date().getFullYear()} Elearning Platform All rights reserved.</Typography>
      {/* <Box sx={{ mt: 1 }}>
        <Link href="#" color="inherit" sx={{ mx: 1, textDecoration: 'none', '&:hover': { textDecoration: 'underline' } }}>
          About
        </Link>
        <Link href="#" color="inherit" sx={{ mx: 1, textDecoration: 'none', '&:hover': { textDecoration: 'underline' } }}>
          Contact
        </Link>
        <Link href="#" color="inherit" sx={{ mx: 1, textDecoration: 'none', '&:hover': { textDecoration: 'underline' } }}>
          Privacy Policy
        </Link>
      </Box> */}
    </Box>
  );
}

export default Footer;
