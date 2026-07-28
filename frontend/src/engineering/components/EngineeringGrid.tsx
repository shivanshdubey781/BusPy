import { Box, LinearProgress, Paper, TextField, Typography } from '@mui/material';
import { ClientSideRowModelModule, ColDef, CsvExportModule, ModuleRegistry } from 'ag-grid-community';
import { AgGridReact } from 'ag-grid-react';
import { useEffect, useMemo, useRef } from 'react';
import { useEngineeringWorkspace } from '../context/EngineeringWorkspaceContext';

import 'ag-grid-community/styles/ag-grid.css';
import 'ag-grid-community/styles/ag-theme-quartz.css';

ModuleRegistry.registerModules([ClientSideRowModelModule, CsvExportModule]);

const columnDefs: ColDef[] = [
  { field: 'type', headerName: 'Type', sortable: true, filter: true, width: 130 },
  { field: 'name', headerName: 'Name', sortable: true, filter: true, minWidth: 190 },
  { field: 'code', headerName: 'Code', sortable: true, filter: true },
  { field: 'buildingName', headerName: 'Building', sortable: true, filter: true },
  { field: 'departmentName', headerName: 'Department', sortable: true, filter: true },
  { field: 'power', headerName: 'Power', sortable: true, filter: true },
  { field: 'air', headerName: 'Air', sortable: true, filter: true },
  { field: 'water', headerName: 'Water', sortable: true, filter: true },
  { field: 'area', headerName: 'Area', sortable: true, filter: true },
  { field: 'status', headerName: 'Status', sortable: true, filter: true }
];

export function EngineeringGrid() {
  const { dataset, loading, error, quickSearch, setQuickSearch, selectItem, registerGridExporter } = useEngineeringWorkspace();
  const gridRef = useRef<AgGridReact>(null);
  const rowData = useMemo(() => [...dataset.buildings, ...dataset.departments, ...dataset.equipment], [dataset]);

  useEffect(() => {
    registerGridExporter(() => {
      gridRef.current?.api.exportDataAsCsv({ fileName: 'buspy-engineering-workspace.csv' });
    });
    return () => registerGridExporter(undefined);
  }, [registerGridExporter]);

  return (
    <Paper elevation={0} sx={{ p: 2, height: '100%', border: 1, borderColor: 'divider', minHeight: 420 }}>
      <Box sx={{ display: 'flex', gap: 2, alignItems: 'center', justifyContent: 'space-between', mb: 1.5, flexWrap: 'wrap' }}>
        <Typography variant="h6">Engineering Data View</Typography>
        <TextField size="small" label="Quick Search" value={quickSearch} onChange={(event) => setQuickSearch(event.target.value)} inputProps={{ 'aria-label': 'Grid quick search' }} />
      </Box>
      {loading && <LinearProgress aria-label="Loading engineering grid" />}
      {error && <Typography color="error" sx={{ py: 2 }}>{error}</Typography>}
      {!loading && !error && rowData.length === 0 && (
        <Box sx={{ py: 8, textAlign: 'center' }}>
          <Typography variant="h6">No Data</Typography>
          <Typography color="text.secondary">Engineering APIs returned no records.</Typography>
        </Box>
      )}
      <Box className="ag-theme-quartz" sx={{ height: 'calc(100% - 58px)', minHeight: 350, display: rowData.length ? 'block' : 'none' }}>
        <AgGridReact
          ref={gridRef}
          rowData={rowData}
          columnDefs={columnDefs}
          defaultColDef={{ resizable: true, sortable: true, filter: true }}
          pagination
          paginationPageSize={25}
          rowSelection="single"
          quickFilterText={quickSearch}
          suppressClickEdit
          animateRows
          onRowSelected={(event) => {
            if (event.node.isSelected() && event.data) {
              selectItem(event.data.id, event.data.type);
            }
          }}
        />
      </Box>
    </Paper>
  );
}
