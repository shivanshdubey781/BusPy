import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import CloseIcon from '@mui/icons-material/Close';
import ContentCopyIcon from '@mui/icons-material/ContentCopy';
import DownloadIcon from '@mui/icons-material/Download';
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf';
import SearchIcon from '@mui/icons-material/Search';
import TableChartIcon from '@mui/icons-material/TableChart';
import VisibilityIcon from '@mui/icons-material/Visibility';
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  IconButton,
  InputAdornment,
  Paper,
  Stack,
  TextField,
  Tooltip,
  Typography,
  useTheme
} from '@mui/material';
import { ColDef, RowClickedEvent } from 'ag-grid-community';
import 'ag-grid-community/styles/ag-grid.css';
import 'ag-grid-community/styles/ag-theme-quartz.css';
import { AgGridReact } from 'ag-grid-react';
import { useCallback, useMemo, useState } from 'react';
import { useReportsData } from '../hooks/useReportsData';
import { ReportContentResponse, ReportItem, reportService } from '../services/reportService';

function downloadFile(content: string, fileName: string) {
  const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = fileName;
  anchor.click();
  URL.revokeObjectURL(url);
}

export function ReportsPage() {
  const theme = useTheme();
  const { reports, isLoading, error } = useReportsData();
  const [filterText, setFilterText] = useState('');
  const [activeReport, setActiveReport] = useState<ReportContentResponse | null>(null);
  const [loadingReport, setLoadingReport] = useState(false);
  const [reportError, setReportError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const openReport = useCallback(async (filePath: string) => {
    setLoadingReport(true);
    setReportError(null);
    try {
      const data = await reportService.getReportContent(filePath);
      setActiveReport(data);
    } catch (err: unknown) {
      setReportError(err instanceof Error ? err.message : 'Failed to open report content');
    } finally {
      setLoadingReport(false);
    }
  }, []);

  const handleRowClick = useCallback(
    (event: RowClickedEvent<ReportItem>) => {
      if (event.data?.name) {
        openReport(event.data.name);
      }
    },
    [openReport]
  );

  const columnDefs = useMemo<ColDef<ReportItem>[]>(
    () => [
      {
        field: 'name',
        headerName: 'Report File Name',
        flex: 2,
        filter: true,
        sortable: true
      },
      {
        field: 'category',
        headerName: 'Category',
        flex: 1,
        filter: true,
        sortable: true,
        cellRenderer: (params: { value: string }) => <Chip size="small" label={params.value ?? 'Analytics Deliverable'} variant="outlined" />
      },
      {
        headerName: 'Formats Available',
        width: 200,
        cellRenderer: () => (
          <Stack direction="row" spacing={0.5} alignItems="center" sx={{ height: '100%' }}>
            <Chip size="small" label="PDF" color="error" variant="outlined" />
            <Chip size="small" label="CSV" color="success" variant="outlined" />
            <Chip size="small" label="JSON/MD" color="info" variant="outlined" />
          </Stack>
        )
      },
      {
        field: 'status',
        headerName: 'Status',
        width: 120,
        cellRenderer: (params: { value: string }) => <Chip size="small" label={params.value ?? 'available'} color="success" />
      },
      {
        headerName: 'Action / Download',
        width: 240,
        sortable: false,
        filter: false,
        cellRenderer: (params: { data?: ReportItem }) => {
          if (!params.data?.name) return null;
          const path = params.data.name;
          return (
            <Stack direction="row" spacing={1} alignItems="center" sx={{ height: '100%' }}>
              <Button
                size="small"
                variant="outlined"
                startIcon={<VisibilityIcon fontSize="small" />}
                onClick={(e) => {
                  e.stopPropagation();
                  openReport(path);
                }}
              >
                Open
              </Button>
              <Tooltip title="Download PDF Report">
                <IconButton
                  size="small"
                  color="error"
                  onClick={(e) => {
                    e.stopPropagation();
                    reportService.downloadPdf(path, path);
                  }}
                >
                  <PictureAsPdfIcon fontSize="small" />
                </IconButton>
              </Tooltip>
              <Tooltip title="Download CSV Spreadsheet">
                <IconButton
                  size="small"
                  color="success"
                  onClick={(e) => {
                    e.stopPropagation();
                    reportService.downloadCsv(path, path);
                  }}
                >
                  <TableChartIcon fontSize="small" />
                </IconButton>
              </Tooltip>
            </Stack>
          );
        }
      }
    ],
    [openReport]
  );

  const copyContent = useCallback(() => {
    if (activeReport?.content) {
      navigator.clipboard.writeText(activeReport.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  }, [activeReport]);

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 360 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error.message}</Alert>;
  }

  return (
    <Box sx={{ pb: 4 }}>
      <Paper elevation={0} sx={{ p: 3, mb: 3, border: 1, borderColor: 'divider', borderRadius: 2 }}>
        <Stack direction={{ xs: 'column', md: 'row' }} justifyContent="space-between" alignItems={{ md: 'center' }} spacing={2}>
          <Box>
            <Typography variant="h4">Engineering Deliverables & Reports</Typography>
            <Typography color="text.secondary" sx={{ mt: 0.5 }}>
              View deliverables and export reports in PDF, CSV spreadsheet, or JSON/MD formats.
            </Typography>
          </Box>
          <Stack direction="row" spacing={1}>
            <Chip icon={<CheckCircleIcon />} label={`${reports.length} Reports Ready`} color="success" variant="outlined" />
            <Chip icon={<PictureAsPdfIcon />} label="PDF Export" color="error" variant="outlined" />
            <Chip icon={<TableChartIcon />} label="CSV Export" color="success" variant="outlined" />
          </Stack>
        </Stack>
      </Paper>

      {reportError && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setReportError(null)}>
          {reportError}
        </Alert>
      )}

      <Paper elevation={0} sx={{ p: 2, mb: 2, border: 1, borderColor: 'divider' }}>
        <Stack direction="row" spacing={2} alignItems="center">
          <TextField
            size="small"
            placeholder="Search reports..."
            value={filterText}
            onChange={(e) => setFilterText(e.target.value)}
            InputProps={{ startAdornment: <InputAdornment position="start"><SearchIcon fontSize="small" /></InputAdornment> }}
            sx={{ width: 320 }}
          />
        </Stack>
      </Paper>

      <Box className="ag-theme-quartz" sx={{ height: 480, width: '100%', cursor: 'pointer' }}>
        <AgGridReact<ReportItem>
          rowData={reports}
          columnDefs={columnDefs}
          quickFilterText={filterText}
          pagination={true}
          paginationPageSize={10}
          domLayout="normal"
          onRowClicked={handleRowClick}
        />
      </Box>

      {/* Report Viewer Dialog */}
      <Dialog open={Boolean(activeReport || loadingReport)} onClose={() => setActiveReport(null)} maxWidth="lg" fullWidth>
        <DialogTitle sx={{ m: 0, p: 2, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Box>
            <Typography variant="h6">{activeReport?.filename ?? 'Loading Report...'}</Typography>
            {activeReport?.path && (
              <Typography variant="caption" color="text.secondary">
                Path: {activeReport.path}
              </Typography>
            )}
          </Box>
          <IconButton onClick={() => setActiveReport(null)} aria-label="close">
            <CloseIcon />
          </IconButton>
        </DialogTitle>
        <DialogContent dividers>
          {loadingReport ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', p: 6 }}>
              <CircularProgress />
            </Box>
          ) : activeReport ? (
            <Box
              component="pre"
              sx={{
                p: 2,
                borderRadius: 1,
                bgcolor: theme.palette.mode === 'dark' ? '#1e1e1e' : '#f8f9fa',
                color: theme.palette.mode === 'dark' ? '#d4d4d4' : '#24292e',
                fontFamily: 'monospace',
                fontSize: '0.85rem',
                maxHeight: '60vh',
                overflow: 'auto',
                whiteSpace: 'pre-wrap',
                wordBreak: 'break-word',
                m: 0
              }}
            >
              {activeReport.content}
            </Box>
          ) : null}
        </DialogContent>
        <DialogActions sx={{ p: 2, flexWrap: 'wrap', gap: 1 }}>
          {activeReport && (
            <>
              <Button startIcon={<ContentCopyIcon />} onClick={copyContent} variant="outlined">
                {copied ? 'Copied!' : 'Copy'}
              </Button>
              <Button
                startIcon={<PictureAsPdfIcon />}
                onClick={() => reportService.downloadPdf(activeReport.path, activeReport.filename, activeReport.content)}
                variant="contained"
                color="error"
              >
                Download PDF
              </Button>
              <Button
                startIcon={<TableChartIcon />}
                onClick={() => reportService.downloadCsv(activeReport.path, activeReport.filename, activeReport.content)}
                variant="contained"
                color="success"
              >
                Download CSV
              </Button>
              <Button
                startIcon={<DownloadIcon />}
                onClick={() => downloadFile(activeReport.content, activeReport.filename)}
                variant="outlined"
              >
                Raw File
              </Button>
            </>
          )}
          <Button onClick={() => setActiveReport(null)} color="inherit">
            Close
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
