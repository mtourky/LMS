import React, { useContext, useState } from 'react';
import {
  AppBar,
  Toolbar,
  Typography,
  Button,
  IconButton,
  Menu,
  MenuItem,
  Box,
  useScrollTrigger,
  Slide,
  useMediaQuery,
  useTheme,
} from '@mui/material';
import {
  Menu as MenuIcon,
  AccountCircle,
  Brightness4,
  Brightness7,
  Home,
  School,
  Person,
  Login as LoginIcon,
  HowToReg as RegisterIcon,
  Logout as LogoutIcon,
} from '@mui/icons-material';
import { Link as RouterLink, useNavigate } from 'react-router-dom';
import { ThemeContext } from '../context/ThemeContext';

function Header({ toggleDrawer }) {
  const { mode, toggleThemeMode } = useContext(ThemeContext);
  const navigate = useNavigate();
  const [anchorEl, setAnchorEl] = React.useState(null);
  const isAuthenticated = !!localStorage.getItem('access_token');

  const handleMenu = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleClose = () => {
    setAnchorEl(null);
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    handleClose();
    navigate('/login');
  };

  return (
    <AppBar position="fixed">
      <Toolbar>
        <IconButton color="inherit" edge="start" onClick={toggleDrawer} sx={{ mr: 2, display: { sm: 'none' } }}>
          <MenuIcon />
        </IconButton>
        <Typography variant="h6" component={RouterLink} to="/" sx={{ flexGrow: 1, color: 'inherit', textDecoration: 'none' }}>
            Elearning Platform
        </Typography>
        <Box sx={{ display: { xs: 'none', sm: 'block' } }}>
          <Button color="inherit" component={RouterLink} to="/" sx={{ textTransform: 'none' }}>
            Home
          </Button>
          <Button color="inherit" component={RouterLink} to="/courses" sx={{ textTransform: 'none' }}>
            Courses
          </Button>
          {/* {isAuthenticated && (
            <Button
              color="inherit"
              component={RouterLink}
              to="/profile"
              sx={{ textTransform: 'none', fontWeight: 600 }}
              startIcon={<Person />}
            >
              Profile
            </Button>
          )} */}
        </Box>

        {isAuthenticated ? (
          <>
            <IconButton color="inherit" onClick={handleMenu} sx={{ ml: 1 }}>
              <AccountCircle />
            </IconButton>
            <Menu anchorEl={anchorEl} open={Boolean(anchorEl)} onClose={handleClose}>
              {/* <MenuItem component={RouterLink} to="/profile" onClick={handleClose}>
                Profile
              </MenuItem> */}
              <MenuItem onClick={handleLogout}>Logout</MenuItem>
            </Menu>
          </>
        ) : (
          <>
            <Button
              color="inherit"
              variant="outlined"
              component={RouterLink}
              to="/login"
              sx={{ textTransform: 'none', fontWeight: 600 }}
              startIcon={<LoginIcon />}
            >
              Login
            </Button>
            <Button
              color="inherit"
              variant="outlined"
              component={RouterLink}
              to="/register"
              sx={{
                ml: 1,
                textTransform: 'none',
                fontWeight: 600,
              }}
              startIcon={<RegisterIcon />}
            >
              Register
            </Button>
          </>
        )}
        <IconButton color="inherit" onClick={toggleThemeMode} sx={{ ml: 1 }}>
          {mode === 'light' ? <Brightness4 /> : <Brightness7 />}
        </IconButton>
      </Toolbar>
    </AppBar>
  );
}

export default Header;
