import DownloadIcon from '@mui/icons-material/Download';
import ExpandLessIcon from '@mui/icons-material/ExpandLess';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import RefreshIcon from '@mui/icons-material/Refresh';
import SearchIcon from '@mui/icons-material/Search';
import { Box, Breadcrumbs, Button, Grid, InputAdornment, Paper, TextField, Tooltip, Typography } from '@mui/material';
import { DetailsPanel } from '../engineering/components/DetailsPanel';
import { EngineeringTree } from '../engineering/components/EngineeringTree';
import { FactoryLayoutViewer } from '../engineering/components/FactoryLayoutViewer';
import { EngineeringWorkspaceProvider, useEngineeringWorkspace } from '../engineering/context/EngineeringWorkspaceContext';

function EngineeringToolbar() {
  const { globalSearch, setGlobalSearch, setQuickSearch, refresh, selectedItem, collapseTree, expandTree, exportGrid } = useEngineeringWorkspace();

  return (
    <Paper elevation={0} sx={{ p: 2, mb: 2, border: 1, borderColor: 'divider' }}>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5, flexWrap: 'wrap' }}>
        <TextField
          size="small"
          label="Global Search"
          value={globalSearch}
          onChange={(event) => {
            setGlobalSearch(event.target.value);
            setQuickSearch(event.target.value);
          }}
          InputProps={{ startAdornment: <InputAdornment position="start"><SearchIcon fontSize="small" /></InputAdornment> }}
          sx={{ minWidth: { xs: '100%', sm: 280 } }}
        />
        <Tooltip title="Refresh engineering data">
          <Button startIcon={<RefreshIcon />} variant="outlined" onClick={refresh}>Refresh</Button>
        </Tooltip>
        <Tooltip title="Export ready">
          <Button startIcon={<DownloadIcon />} variant="outlined" onClick={exportGrid}>Export</Button>
        </Tooltip>
        <Tooltip title="Collapse engineering tree">
          <Button startIcon={<ExpandLessIcon />} variant="text" onClick={collapseTree}>Collapse Tree</Button>
        </Tooltip>
        <Tooltip title="Expand engineering tree">
          <Button startIcon={<ExpandMoreIcon />} variant="text" onClick={expandTree}>Expand Tree</Button>
        </Tooltip>
      </Box>
      <Breadcrumbs aria-label="Engineering breadcrumb" sx={{ mt: 1.5 }}>
        <Typography color="text.secondary">Home</Typography>
        <Typography color="text.secondary">Engineering</Typography>
        {selectedItem?.buildingName && <Typography color="text.secondary">{selectedItem.buildingName}</Typography>}
        {selectedItem?.departmentName && <Typography color="text.secondary">{selectedItem.departmentName}</Typography>}
        {selectedItem && <Typography color="text.primary">{selectedItem.type === 'equipment' ? 'Equipment' : selectedItem.name}</Typography>}
      </Breadcrumbs>
    </Paper>
  );
}

function EngineeringWorkspace() {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>Engineering Workspace</Typography>
      <EngineeringToolbar />
      <Grid container spacing={2} sx={{ alignItems: 'stretch' }}>
        <Grid item xs={12} lg={3}>
          <Box sx={{ height: { xs: 420, lg: 'calc(100vh - 238px)' } }}><EngineeringTree /></Box>
        </Grid>
        <Grid item xs={12} lg={6}>
          <Box sx={{ height: { xs: 560, lg: 'calc(100vh - 238px)' } }}><FactoryLayoutViewer /></Box>
        </Grid>
        <Grid item xs={12} lg={3}>
          <Box sx={{ height: { xs: 'auto', lg: 'calc(100vh - 238px)' } }}>
            <DetailsPanel />
          </Box>
        </Grid>
      </Grid>
    </Box>
  );
}

export function EngineeringPage() {
  return (
    <EngineeringWorkspaceProvider>
      <EngineeringWorkspace />
    </EngineeringWorkspaceProvider>
  );
}
