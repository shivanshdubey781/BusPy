/**
 * Crestview Engineering Platform (CEP)
 *
 * SitePlanningPage — main page for the Site Placement Add-on.
 *
 * Layout:
 *   Header      : Action buttons + Strategy selection dropdown + PDF Drawing Extractor
 *   Left panel  : Bulk XLSX/CSV Importer + MachineListEditor
 *   Centre      : SitePlanCanvas (SVG site map showing plot, shops, placements, staging)
 *   Right panel : Score summary + constraint violations + zone list
 */

import React from 'react';
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Divider,
  FormControl,
  Grid,
  InputLabel,
  LinearProgress,
  MenuItem,
  Paper,
  Select,
  Stack,
  Tooltip,
  Typography,
} from '@mui/material';
import AutoFixHighIcon from '@mui/icons-material/AutoFixHigh';
import RefreshIcon from '@mui/icons-material/Refresh';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';

import { MachineListEditor } from '../site-planning/components/MachineListEditor';
import { SitePlanCanvas } from '../site-planning/components/SitePlanCanvas';
import { EquipmentImportButton } from '../site-planning/components/EquipmentImportButton';
import { PDFSiteGeometryExtractor } from '../site-planning/components/PDFSiteGeometryExtractor';
import RelationshipChartPanel from '../site-planning/components/RelationshipChartPanel';
import {
  SiteRecommendationProvider,
  useSiteRecommendation,
} from '../site-planning/context/SiteRecommendationContext';
import type { ConstraintViolation, ZoneSuggestion } from '../site-planning/types/siteRecommendation';

// ---------------------------------------------------------------------------
// Score panel
// ---------------------------------------------------------------------------

function readinessColour(readiness: string): string {
  switch (readiness) {
    case 'READY': return '#10b981';
    case 'GOOD': return '#3b82f6';
    case 'IMPROVEMENT REQUIRED': return '#f59e0b';
    default: return '#ef4444';
  }
}

function ScorePanel() {
  const { response } = useSiteRecommendation();
  if (!response) return null;

  const { score_summary, constraint_report, zones_used } = response;
  const colour = readinessColour(score_summary.factory_readiness);

  return (
    <Stack spacing={2}>
      {/* Factory score */}
      <Box
        sx={{
          p: 2,
          borderRadius: 2,
          border: `1px solid ${colour}44`,
          bgcolor: `${colour}0b`,
        }}
      >
        <Typography variant="caption" color="text.secondary">
          Factory Score
        </Typography>
        <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 1, mb: 0.5 }}>
          <Typography variant="h3" fontWeight={800} sx={{ color: colour }}>
            {score_summary.factory_score.toFixed(0)}
          </Typography>
          <Typography variant="body2" color="text.secondary">/ 100</Typography>
        </Box>
        <LinearProgress
          variant="determinate"
          value={score_summary.factory_score}
          sx={{
            height: 6,
            borderRadius: 3,
            bgcolor: `${colour}22`,
            '& .MuiLinearProgress-bar': { bgcolor: colour, borderRadius: 3 },
          }}
        />
        <Chip
          label={score_summary.factory_readiness}
          size="small"
          sx={{
            mt: 1,
            bgcolor: `${colour}22`,
            color: colour,
            border: `1px solid ${colour}55`,
            fontWeight: 700,
            fontSize: 10,
          }}
        />
      </Box>

      {/* AI provider / Strategy Source */}
      <Box>
        <Typography variant="caption" color="text.secondary">
          Zoning Advisor
        </Typography>
        <Typography variant="body2" sx={{ textTransform: 'capitalize', fontWeight: 600 }}>
          {response.ai_provider_used}
        </Typography>
      </Box>

      <Divider sx={{ borderColor: 'rgba(59,130,246,0.12)' }} />

      {/* Zones used (only displayed in Zones mode) */}
      {zones_used.length > 0 && (
        <Box>
          <Typography
            variant="caption"
            fontWeight={700}
            color="text.secondary"
            sx={{ mb: 0.75, display: 'block' }}
          >
            ZONES ({zones_used.length})
          </Typography>
          <Stack spacing={0.5}>
            {zones_used.map((z: ZoneSuggestion) => (
              <Box
                key={z.zone_id}
                sx={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 1,
                  p: 0.75,
                  borderRadius: 1,
                  bgcolor: 'rgba(59,130,246,0.06)',
                }}
              >
                <Chip
                  label={z.zone_id}
                  size="small"
                  sx={{
                    bgcolor: 'rgba(59,130,246,0.15)',
                    color: '#3b82f6',
                    fontSize: 9,
                    height: 18,
                  }}
                />
                <Typography variant="caption" color="text.secondary" noWrap>
                  {z.label}
                </Typography>
              </Box>
            ))}
          </Stack>
        </Box>
      )}

      <Divider sx={{ borderColor: 'rgba(59,130,246,0.12)' }} />

      {/* Constraint report */}
      <Box>
        <Typography
          variant="caption"
          fontWeight={700}
          color="text.secondary"
          sx={{ mb: 0.75, display: 'block' }}
        >
          CONSTRAINTS
        </Typography>
        {constraint_report.passed ? (
          <Alert severity="success" sx={{ py: 0.5, borderRadius: 2 }}>
            All constraint checks passed.
          </Alert>
        ) : (
          <Stack spacing={0.5}>
            {constraint_report.violations.map((v: ConstraintViolation, i: number) => (
              <Box
                key={i}
                sx={{
                  p: 0.75,
                  borderRadius: 1,
                  bgcolor: 'rgba(239,68,68,0.08)',
                  border: '1px solid rgba(239,68,68,0.25)',
                  display: 'flex',
                  gap: 1,
                  alignItems: 'flex-start',
                }}
              >
                <WarningAmberIcon
                  sx={{ color: '#ef4444', fontSize: 14, mt: 0.2 }}
                />
                <Box>
                  <Typography variant="caption" fontWeight={700} sx={{ color: '#ef4444' }}>
                    {v.rule} — {v.machine_code}
                  </Typography>
                  <Typography variant="caption" color="text.secondary" display="block">
                    {v.description}
                  </Typography>
                </Box>
              </Box>
            ))}
          </Stack>
        )}
      </Box>
    </Stack>
  );
}

// ---------------------------------------------------------------------------
// Inner workspace
// ---------------------------------------------------------------------------

function SitePlanningWorkspace() {
  const {
    boundary,
    machines,
    response,
    loading,
    error,
    placementMode,
    setPlacementMode,
    runAnalysis,
    reset,
  } = useSiteRecommendation();

  return (
    <Box sx={{ p: 1 }}>
      {/* Header Panel */}
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 3, mb: 2, flexWrap: 'wrap' }}>
        <Box sx={{ flex: 1 }}>
          <Typography variant="h4" fontWeight={800} sx={{ letterSpacing: '-0.02em' }}>
            Site Planning
          </Typography>
          <Typography variant="body2" color="text.secondary">
            AI-assisted layout design with custom boundaries & linear production flow
          </Typography>
        </Box>
        
        {/* Strategy Mode Dropdown */}
        <FormControl size="small" sx={{ minWidth: 200 }}>
          <InputLabel id="placement-strategy-select-label">Layout Strategy</InputLabel>
          <Select
            labelId="placement-strategy-select-label"
            value={placementMode}
            label="Layout Strategy"
            onChange={(e) => setPlacementMode(e.target.value as 'optimized' | 'zones' | 'linear_production')}
            disabled={loading}
          >
            <MenuItem value="optimized">SLP Optimized ⭐ (Recommended)</MenuItem>
            <MenuItem value="zones">AI Zoning (Zonal)</MenuItem>
            <MenuItem value="linear_production">Linear Production (Flow-based)</MenuItem>
          </Select>
        </FormControl>

        <Stack direction="row" spacing={1}>
          <Tooltip title="Clear workspace and start over">
            <Button
              variant="outlined"
              startIcon={<RefreshIcon />}
              onClick={reset}
              disabled={loading}
              size="small"
              sx={{ textTransform: 'none', fontWeight: 600, borderRadius: 2 }}
            >
              Reset
            </Button>
          </Tooltip>
          <Button
            variant="contained"
            startIcon={loading ? <CircularProgress size={16} color="inherit" /> : <AutoFixHighIcon />}
            onClick={runAnalysis}
            disabled={loading || machines.length === 0}
            size="small"
            sx={{
              background: 'linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%)',
              fontWeight: 600,
              textTransform: 'none',
              borderRadius: 2,
              '&:hover': {
                background: 'linear-gradient(135deg, #2563eb 0%, #1e40af 100%)',
              },
            }}
          >
            {loading ? 'Analysing…' : 'Run Analysis'}
          </Button>
        </Stack>
      </Box>

      {/* PDF Drawing Geometry Extractor Component */}
      <PDFSiteGeometryExtractor />

      {error && (
        <Alert severity="error" sx={{ my: 2, borderRadius: 2 }}>
          {error}
        </Alert>
      )}

      <Grid container spacing={2} sx={{ mt: 1, alignItems: 'stretch' }}>
        {/* Left panel — bulk importer & manual list editor */}
        <Grid item xs={12} lg={3}>
          <Paper
            elevation={0}
            sx={{
              p: 2,
              height: '100%',
              border: '1px solid',
              borderColor: 'divider',
              borderRadius: 3,
            }}
          >
            <Typography variant="subtitle2" sx={{ fontWeight: 700, mb: 1, color: 'text.secondary' }}>
              EQUIPMENT MANAGER
            </Typography>
            {/* Bulk spreadsheet upload button */}
            <EquipmentImportButton />
            <Divider sx={{ my: 1.5 }} />
            <MachineListEditor />
          </Paper>
        </Grid>

        {/* Centre panel — Canvas render */}
        <Grid item xs={12} lg={6}>
          <Paper
            elevation={0}
            sx={{
              p: 1.5,
              border: '1px solid',
              borderColor: 'divider',
              borderRadius: 3,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              minHeight: 480,
              position: 'relative',
              overflow: 'hidden',
              bgcolor: '#111827',
            }}
          >
            {loading && (
              <Box
                sx={{
                  position: 'absolute',
                  inset: 0,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  bgcolor: 'rgba(17, 24, 39, 0.7)',
                  zIndex: 10,
                  borderRadius: 3,
                }}
              >
                <CircularProgress color="primary" />
              </Box>
            )}
            <SitePlanCanvas
              boundary={boundary}
              placements={response?.placements ?? []}
              zones={response?.zones_used ?? []}
              width={560}
              height={440}
            />
          </Paper>
        </Grid>

        {/* Right panel — scoring, warnings & constraints checklist */}
        <Grid item xs={12} lg={3}>
          <Paper
            elevation={0}
            sx={{
              p: 2,
              height: '100%',
              border: '1px solid',
              borderColor: 'divider',
              borderRadius: 3,
            }}
          >
            {response ? (
              <ScorePanel />
            ) : (
              <Box sx={{ textAlign: 'center', pt: 6 }}>
                <AutoFixHighIcon sx={{ fontSize: 56, color: 'text.disabled', mb: 1.5 }} />
                <Typography variant="body2" color="text.secondary">
                  Add machines or upload a list, then click <strong>Run Analysis</strong> to review placements.
                </Typography>
              </Box>
            )}
          </Paper>
        </Grid>
      </Grid>

      {/* SLP Relationship Chart — shown below the canvas in optimized mode */}
      {response?.relationship_chart && placementMode === 'optimized' && (
        <Box sx={{ mt: 1, px: 0 }}>
          <RelationshipChartPanel
            entries={response.relationship_chart}
            placementMode={placementMode}
          />
        </Box>
      )}
    </Box>
  );
}

// ---------------------------------------------------------------------------
// Page export
// ---------------------------------------------------------------------------

export function SitePlanningPage() {
  return (
    <SiteRecommendationProvider>
      <SitePlanningWorkspace />
    </SiteRecommendationProvider>
  );
}
export default SitePlanningPage;
