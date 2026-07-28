import DashboardIcon from '@mui/icons-material/Dashboard';
import EngineeringIcon from '@mui/icons-material/PrecisionManufacturing';
import UtilityIcon from '@mui/icons-material/ElectricalServices';
import AssetsIcon from '@mui/icons-material/Inventory2';
import ReportsIcon from '@mui/icons-material/Assessment';
import AdminIcon from '@mui/icons-material/AdminPanelSettings';
import MenuIcon from '@mui/icons-material/Menu';
import { AppBar, Box, Drawer, IconButton, List, ListItemButton, ListItemIcon, ListItemText, Toolbar, Typography } from '@mui/material';
import { NavLink, Outlet } from 'react-router-dom';

const drawerWidth = 264;
const items = [
  { label: 'Dashboard', path: '/', icon: <DashboardIcon /> },
  { label: 'Engineering', path: '/engineering', icon: <EngineeringIcon /> },
  { label: 'Utilities', path: '/utilities', icon: <UtilityIcon /> },
  { label: 'Assets', path: '/assets', icon: <AssetsIcon /> },
  { label: 'Reports', path: '/reports', icon: <ReportsIcon /> },
  { label: 'Administration', path: '/administration', icon: <AdminIcon /> }
];

export function PortalLayout() {
  const drawer = (
    <Box>
      <Toolbar>
        <Typography variant="h6">BusPy Portal</Typography>
      </Toolbar>
      <List>
        {items.map((item) => (
          <ListItemButton key={item.path} component={NavLink} to={item.path}>
            <ListItemIcon>{item.icon}</ListItemIcon>
            <ListItemText primary={item.label} />
          </ListItemButton>
        ))}
      </List>
    </Box>
  );

  return (
    <Box sx={{ display: 'flex', minHeight: '100%' }}>
      <AppBar position="fixed" sx={{ zIndex: (theme) => theme.zIndex.drawer + 1 }}>
        <Toolbar>
          <IconButton color="inherit" edge="start" sx={{ mr: 2 }}>
            <MenuIcon />
          </IconButton>
          <Typography variant="h6" noWrap>
            BusPy Enterprise Portal
          </Typography>
        </Toolbar>
      </AppBar>
      <Drawer variant="permanent" sx={{ width: drawerWidth, flexShrink: 0, '& .MuiDrawer-paper': { width: drawerWidth, boxSizing: 'border-box' } }}>
        {drawer}
      </Drawer>
      <Box component="main" sx={{ flexGrow: 1, p: 3 }}>
        <Toolbar />
        <Outlet />
      </Box>
    </Box>
  );
}
