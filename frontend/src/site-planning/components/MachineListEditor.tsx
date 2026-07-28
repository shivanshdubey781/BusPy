/**
 * Crestview Engineering Platform (CEP)
 *
 * MachineListEditor — form to add, edit, and remove machine specs.
 */

import AddIcon from '@mui/icons-material/Add';
import DeleteIcon from '@mui/icons-material/Delete';
import {
  Box,
  Button,
  Chip,
  Divider,
  FormControl,
  IconButton,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  TextField,
  Tooltip,
  Typography,
} from '@mui/material';
import React, { useState } from 'react';

import { useSiteRecommendation } from '../context/SiteRecommendationContext';
import { DEFAULT_MACHINE_SPEC } from '../types/siteRecommendation';
import type { MachineSpec } from '../types/siteRecommendation';

// ---------------------------------------------------------------------------
// Machine row
// ---------------------------------------------------------------------------

interface MachineRowProps {
  machine: MachineSpec;
  onRemove: () => void;
}

function MachineRow({ machine, onRemove }: MachineRowProps) {
  const fireColor: Record<string, string> = { A: '#e53935', B: '#fb8c00', C: '#fdd835' };
  return (
    <Box
      sx={{
        display: 'flex',
        alignItems: 'center',
        gap: 1,
        py: 0.75,
        px: 1,
        borderRadius: 1,
        bgcolor: 'rgba(99,179,237,0.06)',
        border: '1px solid rgba(99,179,237,0.15)',
      }}
    >
      <Box sx={{ flex: 1, minWidth: 0 }}>
        <Typography variant="body2" fontWeight={700} noWrap>
          {machine.code}
        </Typography>
        <Typography variant="caption" color="text.secondary">
          {machine.footprint_m[0]} m × {machine.footprint_m[1]} m &nbsp;·&nbsp;
          {machine.power_kw} kW &nbsp;·&nbsp; Phase {machine.phase}
        </Typography>
      </Box>
      {machine.fire_class && (
        <Chip
          label={`Fire ${machine.fire_class}`}
          size="small"
          sx={{
            bgcolor: `${fireColor[machine.fire_class] ?? '#e53935'}22`,
            color: fireColor[machine.fire_class] ?? '#e53935',
            border: `1px solid ${fireColor[machine.fire_class] ?? '#e53935'}55`,
            fontSize: 10,
            height: 20,
          }}
        />
      )}
      {machine.power_kw >= 50 && (
        <Chip
          label="HV"
          size="small"
          sx={{
            bgcolor: 'rgba(79,142,247,0.15)',
            color: '#4f8ef7',
            border: '1px solid rgba(79,142,247,0.3)',
            fontSize: 10,
            height: 20,
          }}
        />
      )}
      <Tooltip title="Remove machine">
        <IconButton size="small" onClick={onRemove} sx={{ color: 'text.secondary' }}>
          <DeleteIcon fontSize="small" />
        </IconButton>
      </Tooltip>
    </Box>
  );
}

// ---------------------------------------------------------------------------
// Add machine form
// ---------------------------------------------------------------------------

function AddMachineForm({ onAdd }: { onAdd: (m: MachineSpec) => void }) {
  const [form, setForm] = useState<MachineSpec>({ ...DEFAULT_MACHINE_SPEC });
  const [codeError, setCodeError] = useState('');

  const handleChange = <K extends keyof MachineSpec>(key: K, value: MachineSpec[K]) => {
    setForm((prev) => ({ ...prev, [key]: value }));
    if (key === 'code') setCodeError('');
  };

  const handleAdd = () => {
    if (!form.code.trim()) {
      setCodeError('Machine code is required.');
      return;
    }
    onAdd({ ...form, code: form.code.trim().toUpperCase() });
    setForm({ ...DEFAULT_MACHINE_SPEC });
  };

  return (
    <Box sx={{ pt: 1 }}>
      <Typography variant="caption" color="text.secondary" sx={{ mb: 1, display: 'block' }}>
        New machine
      </Typography>
      <Stack spacing={1}>
        <TextField
          size="small"
          label="Code (e.g. CNC-01)"
          value={form.code}
          onChange={(e) => handleChange('code', e.target.value)}
          error={Boolean(codeError)}
          helperText={codeError}
          inputProps={{ style: { textTransform: 'uppercase' } }}
          fullWidth
        />
        <Stack direction="row" spacing={1}>
          <TextField
            size="small"
            label="Width (m)"
            type="number"
            value={form.footprint_m[0]}
            onChange={(e) =>
              handleChange('footprint_m', [parseFloat(e.target.value) || 1, form.footprint_m[1]])
            }
            inputProps={{ min: 0.1, step: 0.5 }}
            sx={{ flex: 1 }}
          />
          <TextField
            size="small"
            label="Height (m)"
            type="number"
            value={form.footprint_m[1]}
            onChange={(e) =>
              handleChange('footprint_m', [form.footprint_m[0], parseFloat(e.target.value) || 1])
            }
            inputProps={{ min: 0.1, step: 0.5 }}
            sx={{ flex: 1 }}
          />
        </Stack>
        <Stack direction="row" spacing={1}>
          <TextField
            size="small"
            label="Power (kW)"
            type="number"
            value={form.power_kw}
            onChange={(e) => handleChange('power_kw', parseFloat(e.target.value) || 0)}
            inputProps={{ min: 0, step: 5 }}
            sx={{ flex: 1 }}
          />
          <FormControl size="small" sx={{ flex: 1 }}>
            <InputLabel>Phase</InputLabel>
            <Select
              label="Phase"
              value={form.phase}
              onChange={(e) => handleChange('phase', Number(e.target.value) as 1 | 3)}
            >
              <MenuItem value={1}>1-Phase</MenuItem>
              <MenuItem value={3}>3-Phase</MenuItem>
            </Select>
          </FormControl>
        </Stack>
        <Stack direction="row" spacing={1}>
          <FormControl size="small" sx={{ flex: 1 }}>
            <InputLabel>Fire Class</InputLabel>
            <Select
              label="Fire Class"
              value={form.fire_class ?? ''}
              onChange={(e) =>
                handleChange('fire_class', e.target.value === '' ? null : e.target.value)
              }
            >
              <MenuItem value="">None</MenuItem>
              <MenuItem value="A">Class A</MenuItem>
              <MenuItem value="B">Class B</MenuItem>
              <MenuItem value="C">Class C</MenuItem>
            </Select>
          </FormControl>
          <TextField
            size="small"
            label="Clearance (m)"
            type="number"
            value={form.clearance_service_m}
            onChange={(e) =>
              handleChange('clearance_service_m', parseFloat(e.target.value) || 1)
            }
            inputProps={{ min: 0, step: 0.5 }}
            sx={{ flex: 1 }}
          />
        </Stack>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={handleAdd}
          size="small"
          sx={{
            bgcolor: 'rgba(99,179,237,0.2)',
            color: '#63b3ed',
            border: '1px solid rgba(99,179,237,0.4)',
            '&:hover': { bgcolor: 'rgba(99,179,237,0.3)' },
          }}
        >
          Add Machine
        </Button>
      </Stack>
    </Box>
  );
}

// ---------------------------------------------------------------------------
// Main component
// ---------------------------------------------------------------------------

export function MachineListEditor() {
  const { machines, addMachine, removeMachine } = useSiteRecommendation();

  const handleAdd = (machine: MachineSpec) => {
    if (machines.some((m) => m.code === machine.code)) {
      // Silently de-duplicate by appending an index
      const disambiguated = { ...machine, code: `${machine.code}-${machines.length + 1}` };
      addMachine(disambiguated);
    } else {
      addMachine(machine);
    }
  };

  return (
    <Box>
      <Typography
        variant="subtitle2"
        fontWeight={700}
        sx={{ mb: 1, color: '#63b3ed', letterSpacing: 0.5 }}
      >
        MACHINES ({machines.length})
      </Typography>

      {machines.length === 0 ? (
        <Typography variant="caption" color="text.secondary">
          No machines added yet. Use the form below to add machines to the site.
        </Typography>
      ) : (
        <Stack spacing={0.75} sx={{ mb: 1.5, maxHeight: 280, overflowY: 'auto' }}>
          {machines.map((m) => (
            <MachineRow
              key={m.code}
              machine={m}
              onRemove={() => removeMachine(m.code)}
            />
          ))}
        </Stack>
      )}

      <Divider sx={{ my: 1.5, borderColor: 'rgba(99,179,237,0.15)' }} />
      <AddMachineForm onAdd={handleAdd} />
    </Box>
  );
}
