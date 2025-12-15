import { createTheme } from '@mui/material';

const theme = createTheme({
  palette: {
    primary: {
      main: '#1F2937', // Dark gray for buttons, headers
      light: '#4B5563', // Lighter shade for hover states
      dark: '#111827', // Darker shade for active states
      contrastText: '#FFFFFF', // White text for contrast
    },
    secondary: {
      main: '#6B7280', // Mid-gray for secondary elements
      light: '#9CA3AF', // Lighter gray for subtle accents
      dark: '#4B5563', // Darker gray for depth
      contrastText: '#FFFFFF', // White text for readability
    },
    accent: {
      main: '#10B981', // Vibrant teal for highlights (e.g., progress bars, links)
      light: '#34D399',
      dark: '#059669',
      contrastText: '#FFFFFF',
    },
    error: {
      main: '#EF4444', // Red for error alerts
      light: '#F87171',
      dark: '#B91C1C',
      contrastText: '#FFFFFF',
    },
    success: {
      main: '#22C55E', // Green for success messages
      light: '#4ADE80',
      dark: '#16A34A',
      contrastText: '#FFFFFF',
    },
    info: {
      main: '#3B82F6', // Blue for info alerts
      light: '#60A5FA',
      dark: '#2563EB',
      contrastText: '#FFFFFF',
    },
    warning: {
      main: '#F59E0B', // Yellow for warnings
      light: '#FBBF24',
      dark: '#D97706',
      contrastText: '#FFFFFF',
    },
    background: {
      default: '#F9FAFB', // Light gray for card backgrounds
      paper: '#FFFFFF', // White for cards and papers
      dark: '#1F2937', // Dark gray for footer, header
    },
    text: {
      primary: '#111827', // Dark gray for main text
      secondary: '#6B7280', // Mid-gray for secondary text
      disabled: '#9CA3AF', // Light gray for disabled text
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
    h1: {
      fontSize: '2.5rem',
      fontWeight: 700,
      lineHeight: 1.2,
    },
    h2: {
      fontSize: '2rem',
      fontWeight: 700,
      lineHeight: 1.3,
    },
    h3: {
      fontSize: '1.75rem',
      fontWeight: 700,
      lineHeight: 1.4,
    },
    h4: {
      fontSize: '1.5rem',
      fontWeight: 700,
      lineHeight: 1.5,
    },
    h5: {
      fontSize: '1.25rem',
      fontWeight: 700,
      lineHeight: 1.6,
    },
    h6: {
      fontSize: '1rem',
      fontWeight: 700,
      lineHeight: 1.7,
    },
    body1: {
      fontSize: '1rem',
      fontWeight: 400,
      lineHeight: 1.5,
    },
    body2: {
      fontSize: '0.875rem',
      fontWeight: 400,
      lineHeight: 1.6,
    },
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          textTransform: 'none',
          padding: '8px 16px',
        },
        containedPrimary: {
          '&:hover': {
            backgroundColor: '#374151',
          },
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 12,
          boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
        },
      },
    },
    MuiAppBar: {
      styleOverrides: {
        root: {
          borderRadius: 0,
          boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
        },
      },
    },
    MuiDrawer: {
      styleOverrides: {
        paper: {
          borderRadius: 0,
        },
      },
    },
  },
});

export default theme;
