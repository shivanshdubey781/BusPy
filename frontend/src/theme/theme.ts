import { createTheme } from '@mui/material/styles';

export const buspyTheme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1f5f8b'
    },
    secondary: {
      main: '#2f7d62'
    },
    background: {
      default: '#f6f8fb',
      paper: '#ffffff'
    }
  },
  shape: {
    borderRadius: 6
  },
  typography: {
    fontFamily: ['Inter', 'Segoe UI', 'Arial', 'sans-serif'].join(','),
    h4: {
      fontWeight: 700
    },
    h6: {
      fontWeight: 700
    }
  },
  components: {
    MuiButton: {
      defaultProps: {
        disableElevation: true
      }
    }
  }
});
