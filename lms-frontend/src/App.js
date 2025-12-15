import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Box, CssBaseline } from '@mui/material';
import { ThemeContextProvider } from './context/ThemeContext';
import ProtectedRoute from './routes/ProtectedRoute';

import Login from './layouts/Login';
import Header from './layouts/Header';
import Sidenav from './layouts/Sidenav';
import Footer from './layouts/Footer';
import Register from './layouts/Register';

import CourseList from './pages/CourseList';
import CourseDetail from './pages/CourseDetail';
import ModuleDetail from './pages/ModuleDetail/ModuleDetail';
import EnrollmentPage from './pages/EnrollmentPage';

function App() {
  const [drawerOpen, setDrawerOpen] = useState(false);

  const toggleDrawer = () => {
    setDrawerOpen(!drawerOpen);
  };

  return (
    <ThemeContextProvider>
      <CssBaseline />
      <Router>
        <Box
          sx={{
            display: 'flex',
            flexDirection: 'column',
            minHeight: '100vh',
            bgcolor: 'background.default',
          }}
        >
          <Header toggleDrawer={toggleDrawer} />
          <Sidenav open={drawerOpen} onClose={toggleDrawer} />
          <Box
            component="main"
            sx={{
              flexGrow: 1,
              p: { xs: 2, sm: 3 },
              mt: { xs: 7, sm: 8 },
            }}
          >
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route path="/courses" element={<CourseList />} />
              <Route path="/courses/:id" element={<CourseDetail />} />
              <Route path="/courses/:id/enroll" element={<EnrollmentPage />} />
              <Route path="/courses/:id/modules/:moduleId" element={<ModuleDetail />} />
              <Route path="/" element={<Navigate to="/courses" replace />} />
            </Routes>
          </Box>
          <Footer />
        </Box>
      </Router>
    </ThemeContextProvider>
  );
}

export default App;
