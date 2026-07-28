import AirIcon from '@mui/icons-material/Air';
import BoltIcon from '@mui/icons-material/Bolt';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import SpaceDashboardIcon from '@mui/icons-material/SpaceDashboard';
import WaterDropIcon from '@mui/icons-material/WaterDrop';
import {
  Alert,
  Box,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Divider,
  Paper,
  Stack,
  Tab,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tabs,
  Typography,
  alpha,
  useTheme
} from '@mui/material';
import { useState } from 'react';
import { useUtilitiesData } from '../hooks/useUtilitiesData';

function numberFormat(val: number | null | undefined, digits = 2) {
  if (val === null || val === undefined) return 'N/A';
  return new Intl.NumberFormat('en-IN', { maximumFractionDigits: digits }).format(val);
}

interface MetricProps {
  title: string;
  value: string;
  subtitle: string;
  tone: string;
}

function MetricCard({ title, value, subtitle, tone }: MetricProps) {
  return (
    <Card variant="outlined" sx={{ borderColor: alpha(tone, 0.25), height: '100%' }}>
      <CardContent>
        <Typography variant="overline" color="text.secondary">
          {title}
        </Typography>
        <Typography variant="h5" sx={{ my: 0.5, color: tone, fontWeight: 700 }}>
          {value}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          {subtitle}
        </Typography>
      </CardContent>
    </Card>
  );
}

export function UtilitiesPage() {
  const theme = useTheme();
  const { data, isLoading, error } = useUtilitiesData();
  const [tabIndex, setTabIndex] = useState(0);

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 360 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !data) {
    return <Alert severity="error">{error?.message ?? 'Failed to connect to backend utilities calculation API.'}</Alert>;
  }

  const { electrical, air, water, space } = data;
  const elePlt = electrical.summary.plant_summary;
  const airPlt = air.summary.plant_summary;
  const wtrPlt = water.summary.plant_summary;
  const spcPlt = space.summary.plant_summary;

  return (
    <Box sx={{ pb: 4 }}>
      <Paper elevation={0} sx={{ p: 3, mb: 3, border: 1, borderColor: 'divider', borderRadius: 2 }}>
        <Stack direction={{ xs: 'column', md: 'row' }} justifyContent="space-between" alignItems={{ md: 'center' }} spacing={2}>
          <Box>
            <Typography variant="h4">Plant Utilities Analytics</Typography>
            <Typography color="text.secondary" sx={{ mt: 0.5 }}>
              Live backend calculations for Electrical (ELE-001), Compressed Air (AIR-001), Water (WTR-001), and Space (SPA-001).
            </Typography>
          </Box>
          <Stack direction="row" spacing={1}>
            <Chip icon={<CheckCircleIcon />} label="Backend Connected" color="success" variant="outlined" />
            <Chip label="Architecture 1.3.0" variant="outlined" />
          </Stack>
        </Stack>
      </Paper>

      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Tabs value={tabIndex} onChange={(_, val) => setTabIndex(val)} aria-label="Utility calculation tabs">
          <Tab icon={<BoltIcon />} iconPosition="start" label="Electrical (ELE-001)" />
          <Tab icon={<AirIcon />} iconPosition="start" label="Compressed Air (AIR-001)" />
          <Tab icon={<WaterDropIcon />} iconPosition="start" label="Water Demand (WTR-001)" />
          <Tab icon={<SpaceDashboardIcon />} iconPosition="start" label="Space Utilization (SPA-001)" />
        </Tabs>
      </Box>

      {/* Tab 0: Electrical */}
      {tabIndex === 0 && (
        <Box>
          <Box sx={{ display: 'grid', gap: 2, gridTemplateColumns: { xs: '1fr', sm: 'repeat(2, 1fr)', lg: 'repeat(4, 1fr)' }, mb: 3 }}>
            <MetricCard title="Connected Load" value={`${numberFormat(elePlt.connected_load_kw)} kW`} subtitle={`Powered equipment: ${elePlt.powered_equipment}/${elePlt.total_equipment}`} tone={theme.palette.primary.main} />
            <MetricCard title="Demand Load" value={`${numberFormat(elePlt.demand_load_kw)} kW`} subtitle={`Diversity factor: ${electrical.summary.diversity_factor}`} tone="#b7791f" />
            <MetricCard title="Transformer Rec." value={`${numberFormat(elePlt.recommended_transformer_rating_kva, 0)} kVA`} subtitle={`Req. capacity: ${numberFormat(elePlt.required_transformer_kva)} kVA`} tone="#0e7490" />
            <MetricCard title="DG Rec. Rating" value={`${numberFormat(elePlt.recommended_dg_rating_kva, 0)} kVA`} subtitle={`Req. DG capacity: ${numberFormat(elePlt.required_dg_kva)} kVA`} tone="#6d5bd0" />
          </Box>

          <Card variant="outlined" sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>Electrical Recommendations & Key Consumers</Typography>
              <Typography variant="body2" color="text.secondary" paragraph>
                Largest consumer building: <strong>{elePlt.largest_consumer_building_name} ({elePlt.largest_consumer_building_id})</strong> with connected load of {numberFormat(elePlt.largest_consumer_connected_load_kw)} kW ({numberFormat(elePlt.largest_consumer_demand_load_kw)} kW demand).
              </Typography>
              <Divider sx={{ my: 2 }} />
              <Typography variant="subtitle2" gutterBottom>Building Load Summary</Typography>
              <TableContainer>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Building ID</TableCell>
                      <TableCell>Building Name</TableCell>
                      <TableCell align="right">Equipment Count</TableCell>
                      <TableCell align="right">Connected Load (kW)</TableCell>
                      <TableCell align="right">Demand Load (kW)</TableCell>
                      <TableCell>Allocation</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {electrical.summary.building_summary.map((bld) => (
                      <TableRow key={bld.building_id}>
                        <TableCell>{bld.building_id}</TableCell>
                        <TableCell>{bld.building_name}</TableCell>
                        <TableCell align="right">{bld.equipment_count}</TableCell>
                        <TableCell align="right">{numberFormat(bld.connected_load_kw)}</TableCell>
                        <TableCell align="right">{numberFormat(bld.demand_load_kw)}</TableCell>
                        <TableCell><Chip size="small" label={bld.transformer_allocation} variant="outlined" /></TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Box>
      )}

      {/* Tab 1: Compressed Air */}
      {tabIndex === 1 && (
        <Box>
          <Box sx={{ display: 'grid', gap: 2, gridTemplateColumns: { xs: '1fr', sm: 'repeat(2, 1fr)', lg: 'repeat(4, 1fr)' }, mb: 3 }}>
            <MetricCard title="Connected Air Load" value={`${numberFormat(airPlt.connected_load_cfm)} CFM`} subtitle={`Air equipment: ${airPlt.air_equipment_count}`} tone={theme.palette.secondary.main} />
            <MetricCard title="Demand Air Load" value={`${numberFormat(airPlt.demand_load_cfm)} CFM`} subtitle={`Diversity factor: ${air.summary.diversity_factor}`} tone="#0e7490" />
            <MetricCard title="Req. Compressor" value={`${numberFormat(airPlt.required_compressor_capacity_cfm)} CFM`} subtitle="Calculated required capacity" tone="#b7791f" />
            <MetricCard title="Rec. Standard Compressor" value={`${numberFormat(airPlt.recommended_standard_compressor_cfm, 0)} CFM`} subtitle="Recommended rating" tone={theme.palette.primary.main} />
          </Box>

          <Card variant="outlined">
            <CardContent>
              <Typography variant="h6" gutterBottom>Compressed Air Building Summary</Typography>
              <TableContainer>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Building ID</TableCell>
                      <TableCell>Building Name</TableCell>
                      <TableCell align="right">Equipment Count</TableCell>
                      <TableCell align="right">Connected Load (CFM)</TableCell>
                      <TableCell align="right">Demand Load (CFM)</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {air.summary.building_summary.map((bld) => (
                      <TableRow key={bld.building_id}>
                        <TableCell>{bld.building_id}</TableCell>
                        <TableCell>{bld.building_name}</TableCell>
                        <TableCell align="right">{bld.equipment_count}</TableCell>
                        <TableCell align="right">{numberFormat(bld.connected_load_cfm)}</TableCell>
                        <TableCell align="right">{numberFormat(bld.demand_load_cfm)}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Box>
      )}

      {/* Tab 2: Water Demand */}
      {tabIndex === 2 && (
        <Box>
          <Box sx={{ display: 'grid', gap: 2, gridTemplateColumns: { xs: '1fr', sm: 'repeat(2, 1fr)', lg: 'repeat(4, 1fr)' }, mb: 3 }}>
            <MetricCard title="Connected Water Demand" value={`${numberFormat(wtrPlt.connected_water_demand_lpd, 0)} LPD`} subtitle={`Water equipment: ${wtrPlt.water_equipment_processed}`} tone="#0e7490" />
            <MetricCard title="Peak Water Demand" value={`${numberFormat(wtrPlt.peak_water_demand_lpd, 0)} LPD`} subtitle={`Diversity factor: ${water.summary.diversity_factor}`} tone="#b7791f" />
            <MetricCard title="Rec. Storage Tank" value={`${numberFormat(wtrPlt.recommended_underground_water_tank_lpd, 0)} LPD`} subtitle="1-Day underground storage tank" tone={theme.palette.primary.main} />
            <MetricCard title="Rec. Transfer Pump Flow" value={`${numberFormat(wtrPlt.recommended_transfer_pump_flow_lpm)} LPM`} subtitle="Recommended pump flow rate" tone="#6d5bd0" />
          </Box>

          <Card variant="outlined">
            <CardContent>
              <Typography variant="h6" gutterBottom>Water Demand Building Summary</Typography>
              <TableContainer>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Building ID</TableCell>
                      <TableCell>Building Name</TableCell>
                      <TableCell align="right">Equipment Count</TableCell>
                      <TableCell align="right">Connected Demand (LPD)</TableCell>
                      <TableCell align="right">Peak Demand (LPD)</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {water.summary.building_summary.map((bld) => (
                      <TableRow key={bld.building_id}>
                        <TableCell>{bld.building_id}</TableCell>
                        <TableCell>{bld.building_name}</TableCell>
                        <TableCell align="right">{bld.equipment_count}</TableCell>
                        <TableCell align="right">{numberFormat(bld.connected_water_demand_lpd, 0)}</TableCell>
                        <TableCell align="right">{numberFormat(bld.peak_water_demand_lpd, 0)}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Box>
      )}

      {/* Tab 3: Space Utilization */}
      {tabIndex === 3 && (
        <Box>
          <Box sx={{ display: 'grid', gap: 2, gridTemplateColumns: { xs: '1fr', sm: 'repeat(2, 1fr)', lg: 'repeat(4, 1fr)' }, mb: 3 }}>
            <MetricCard title="Plant Total Area" value={`${numberFormat(spcPlt.total_plant_area_sq_m, 0)} m²`} subtitle={`Building area: ${numberFormat(spcPlt.total_building_area_sq_m, 0)} m²`} tone={theme.palette.primary.main} />
            <MetricCard title="Space Utilization" value={`${numberFormat(spcPlt.overall_utilization_percent)}%`} subtitle={`Occupied: ${numberFormat(spcPlt.occupied_area_sq_m, 0)} m²`} tone="#6d5bd0" />
            <MetricCard title="Expansion Capacity" value={`${numberFormat(spcPlt.expansion_capacity_percent)}%`} subtitle={`Free space: ${numberFormat(spcPlt.free_area_sq_m, 0)} m²`} tone={theme.palette.secondary.main} />
            <MetricCard title="Equipment Density" value={`${numberFormat(spcPlt.equipment_density_per_1000_sq_m)} / 1000m²`} subtitle={`Equipment count: ${spcPlt.total_equipment}`} tone="#b7791f" />
          </Box>

          <Card variant="outlined">
            <CardContent>
              <Typography variant="h6" gutterBottom>Space Utilization Building Summary</Typography>
              <TableContainer>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Building ID</TableCell>
                      <TableCell>Building Name</TableCell>
                      <TableCell align="right">Total Floor Area (m²)</TableCell>
                      <TableCell align="right">Occupied Area (m²)</TableCell>
                      <TableCell align="right">Free Area (m²)</TableCell>
                      <TableCell align="right">Utilization (%)</TableCell>
                      <TableCell align="right">Expansion Capacity (%)</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {space.summary.building_summary.map((bld) => (
                      <TableRow key={bld.building_id}>
                        <TableCell>{bld.building_id}</TableCell>
                        <TableCell>{bld.building_name}</TableCell>
                        <TableCell align="right">{numberFormat(bld.total_floor_area_sq_m, 1)}</TableCell>
                        <TableCell align="right">{numberFormat(bld.occupied_area_sq_m, 1)}</TableCell>
                        <TableCell align="right">{numberFormat(bld.free_area_sq_m, 1)}</TableCell>
                        <TableCell align="right">{numberFormat(bld.utilization_percent, 2)}%</TableCell>
                        <TableCell align="right">{numberFormat(bld.expansion_capacity_percent, 2)}%</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Box>
      )}
    </Box>
  );
}
