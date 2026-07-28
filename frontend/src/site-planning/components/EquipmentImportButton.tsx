/**
 * Crestview Engineering Platform (CEP)
 *
 * EquipmentImportButton — Bulk equipment register importer component.
 * Supports XLSX/CSV file uploads, parses machines, shows warnings/reviews,
 * and populates the site-planning context.
 */

import React, { useState } from 'react';
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';

import { useSiteRecommendation } from '../context/SiteRecommendationContext';
import { importEquipment } from '../services/siteRecommendationApi';
import type { ImportedMachine } from '../types/siteRecommendation';

export function EquipmentImportButton() {
  const { setMachines } = useSiteRecommendation();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Dialog state
  const [open, setOpen] = useState(false);
  const [importedData, setImportedData] = useState<{
    machines: ImportedMachine[];
    warnings: string[];
    totalParsed: number;
    totalExpanded: number;
  } | null>(null);

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setLoading(true);
    setError(null);

    try {
      const response = await importEquipment(file);
      setImportedData({
        machines: response.machines,
        warnings: response.warnings,
        totalParsed: response.total_parsed,
        totalExpanded: response.total_expanded,
      });
      setOpen(true);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to parse equipment list file.');
    } finally {
      setLoading(false);
      // Reset input value so same file can be uploaded again
      event.target.value = '';
    }
  };

  const handleConfirm = () => {
    if (importedData) {
      // Map ImportedMachine specs to core MachineSpec context state
      const mapped = importedData.machines.map((m) => ({
        code: m.code,
        footprint_m: m.footprint_m,
        power_kw: m.power_kw,
        phase: m.phase as 1 | 3,
        label: m.label,
        assigned_area: m.assigned_area,
        heat_output: 'normal' as const,
        vibration: 'normal' as const,
        fire_class: m.fire_class,
        noise_db: null,
        clearance_service_m: m.clearance_service_m,
        category: m.category ?? '',
      }));
      setMachines(mapped);
    }
    setOpen(false);
    setImportedData(null);
  };

  const handleCancel = () => {
    setOpen(false);
    setImportedData(null);
  };

  return (
    <Box sx={{ mb: 2 }}>
      <Button
        component="label"
        variant="contained"
        startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <CloudUploadIcon />}
        disabled={loading}
        sx={{
          background: 'linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%)',
          boxShadow: '0 4px 12px rgba(29, 78, 216, 0.2)',
          fontWeight: 600,
          textTransform: 'none',
          '&:hover': {
            background: 'linear-gradient(135deg, #2563eb 0%, #1e40af 100%)',
          },
        }}
      >
        {loading ? 'Importing...' : 'Import Equipment List'}
        <input
          type="file"
          accept=".xlsx,.csv"
          onChange={handleFileChange}
          style={{ display: 'none' }}
        />
      </Button>

      {error && (
        <Alert severity="error" sx={{ mt: 1, borderRadius: 2 }}>
          {error}
        </Alert>
      )}

      {/* Review Modal Dialog */}
      <Dialog open={open} onClose={handleCancel} maxWidth="md" fullWidth>
        <DialogTitle sx={{ fontWeight: 600 }}>Review Imported Equipment List</DialogTitle>
        <DialogContent dividers>
          {importedData && (
            <Box>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                Successfully parsed <strong>{importedData.totalParsed}</strong> master lines and expanded
                them into <strong>{importedData.totalExpanded}</strong> distinct machine items (via quantities).
              </Typography>

              {/* Warnings List */}
              {importedData.warnings.length > 0 && (
                <Box sx={{ mb: 3, maxHeight: 150, overflowY: 'auto' }}>
                  <Alert
                    severity="warning"
                    icon={<WarningAmberIcon />}
                    sx={{ borderRadius: 2 }}
                  >
                    <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                      Footprint & Configuration Warnings ({importedData.warnings.length}):
                    </Typography>
                    <ul style={{ margin: '4px 0 0 16px', padding: 0 }}>
                      {importedData.warnings.map((w, idx) => (
                        <li key={idx}>
                          <Typography variant="caption">{w}</Typography>
                        </li>
                      ))}
                    </ul>
                  </Alert>
                </Box>
              )}

              {/* Machines Review Table */}
              <TableContainer sx={{ maxHeight: 350, border: '1px solid rgba(224, 224, 224, 1)', borderRadius: 2 }}>
                <Table size="small" stickyHeader>
                  <TableHead>
                    <TableRow>
                      <TableCell sx={{ fontWeight: 600 }}>Code</TableCell>
                      <TableCell sx={{ fontWeight: 600 }}>Name</TableCell>
                      <TableCell sx={{ fontWeight: 600 }}>Shop Area</TableCell>
                      <TableCell sx={{ fontWeight: 600 }} align="right">Power (kW)</TableCell>
                      <TableCell sx={{ fontWeight: 600 }} align="right">Footprint (W x H)</TableCell>
                      <TableCell sx={{ fontWeight: 600 }}>Fire Safety</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {importedData.machines.map((m) => (
                      <TableRow key={m.code} hover>
                        <TableCell sx={{ fontFamily: 'monospace' }}>{m.code}</TableCell>
                        <TableCell>{m.label}</TableCell>
                        <TableCell>{m.assigned_area || 'Unassigned'}</TableCell>
                        <TableCell align="right">{m.power_kw} kW</TableCell>
                        <TableCell align="right">{`${m.footprint_m[0]}m × ${m.footprint_m[1]}m`}</TableCell>
                        <TableCell>{m.fire_class ? `Class ${m.fire_class}` : 'None'}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </Box>
          )}
        </DialogContent>
        <DialogActions sx={{ p: 2 }}>
          <Button onClick={handleCancel} color="inherit" sx={{ textTransform: 'none' }}>
            Cancel
          </Button>
          <Button
            onClick={handleConfirm}
            variant="contained"
            color="primary"
            sx={{
              textTransform: 'none',
              fontWeight: 600,
              background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
              '&:hover': {
                background: 'linear-gradient(135deg, #059669 0%, #047857 100%)',
              },
            }}
          >
            Add All to Site Plan
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
