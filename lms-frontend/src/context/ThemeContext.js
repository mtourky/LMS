import React, { createContext, useState, useMemo } from 'react';
import { createTheme, ThemeProvider } from '@mui/material';

export const ThemeContext = createContext();

export function ThemeContextProvider({ children }) {
  // Initialize mode from localStorage or default to 'light'
  const [mode, setMode] = useState(localStorage.getItem('themeMode') || 'light');

  // Toggle mode and save to localStorage
  const toggleThemeMode = () => {
    setMode((prevMode) => {
      const newMode = prevMode === 'light' ? 'dark' : 'light';
      localStorage.setItem('themeMode', newMode);
      return newMode;
    });
  };

  // Define the theme with light and dark mode palettes
  const theme = useMemo(
    () =>
      createTheme({
        palette: {
          mode, // 'light' or 'dark'
          primary: {
            main: '#1F2937',
            light: '#4B5563',
            dark: '#111827',
            contrastText: '#FFFFFF',
          },
          secondary: {
            main: '#6B7280',
            light: '#9CA3AF',
            dark: '#4B5563',
            contrastText: '#FFFFFF',
          },
          accent: {
            main: '#10B981',
            light: '#34D399',
            dark: '#059669',
            contrastText: '#FFFFFF',
          },
          error: {
            main: '#EF4444',
            light: '#F87171',
            dark: '#B91C1C',
            contrastText: '#FFFFFF',
          },
          success: {
            main: '#22C55E',
            light: '#4ADE80',
            dark: '#16A34A',
            contrastText: '#FFFFFF',
          },
          info: {
            main: '#3B82F6',
            light: '#60A5FA',
            dark: '#2563EB',
            contrastText: '#FFFFFF',
          },
          warning: {
            main: '#F59E0B',
            light: '#FBBF24',
            dark: '#D97706',
            contrastText: '#FFFFFF',
          },
          background: {
            default: mode === 'light' ? '#F9FAFB' : '#111827',
            paper: mode === 'light' ? '#FFFFFF' : '#1F2937',
            dark: '#1F2937',
          },
          text: {
            primary: mode === 'light' ? '#111827' : '#E5E7EB',
            secondary: mode === 'light' ? '#6B7280' : '#9CA3AF',
            disabled: mode === 'light' ? '#9CA3AF' : '#6B7280',
          },
        },
        typography: {
          fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
          h1: { fontSize: '2.5rem', fontWeight: 700, lineHeight: 1.2 },
          h2: { fontSize: '2rem', fontWeight: 700, lineHeight: 1.3 },
          h3: { fontSize: '1.75rem', fontWeight: 700, lineHeight: 1.4 },
          h4: { fontSize: '1.5rem', fontWeight: 700, lineHeight: 1.5 },
          h5: { fontSize: '1.25rem', fontWeight: 700, lineHeight: 1.6 },
          h6: { fontSize: '1rem', fontWeight: 700, lineHeight: 1.7 },
          body1: { fontSize: '1rem', fontWeight: 400, lineHeight: 1.5 },
          body2: { fontSize: '0.875rem', fontWeight: 400, lineHeight: 1.6 },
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
                  backgroundColor: mode === 'light' ? '#374151' : '#4B5563',
                },
              },
            },
          },
          MuiCard: {
            styleOverrides: {
              root: {
                borderRadius: 12,
                boxShadow: mode === 'light' ? '0 4px 12px rgba(0,0,0,0.1)' : '0 4px 12px rgba(0,0,0,0.3)',
              },
            },
          },
          MuiAppBar: {
            styleOverrides: {
              root: {
                backgroundColor: mode === 'light' ? '#FFFFFF' : '#1F2937',
                color: mode === 'light' ? '#111827' : '#FFFFFF',
                boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
              },
            },
          },
          MuiDrawer: {
            styleOverrides: {
              paper: {
                backgroundColor: mode === 'light' ? '#FFFFFF' : '#1F2937',
                color: mode === 'light' ? '#111827' : '#FFFFFF',
              },
            },
          },
        },
      }),
    [mode]
  );

  return (
    <ThemeContext.Provider value={{ mode, toggleThemeMode }}>
      <ThemeProvider theme={theme}>
        {children}
      </ThemeProvider>
    </ThemeContext.Provider>
  );
}