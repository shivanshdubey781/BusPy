import AccountBalanceIcon from '@mui/icons-material/AccountBalance';
import AutorenewIcon from '@mui/icons-material/Autorenew';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import FactoryIcon from '@mui/icons-material/Factory';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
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
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
  alpha,
  useTheme
} from '@mui/material';
import { useAssetsData } from '../hooks/useAssetsData';

function formatMoney(val: number | null | undefined) {
  if (val === null || val === undefined) return 'N/A';
  return `Rs ${new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 }).format(val)}`;
}

function formatNum(val: number | null | undefined, digits = 2) {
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

export function AssetsPage() {
  const theme = useTheme();
  const { data, isLoading, error } = useAssetsData();

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 360 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !data) {
    return <Alert severity="error">{error?.message ?? 'Failed to connect to backend CAPEX and Lifecycle calculation APIs.'}</Alert>;
  }

  const { capex, lifecycle } = data;
  const cpxPlt = capex.summary.plant_summary;
  const lifPlt = lifecycle.summary.plant_summary;

  return (
    <Box sx={{ pb: 4 }}>
      <Paper elevation={0} sx={{ p: 3, mb: 3, border: 1, borderColor: 'divider', borderRadius: 2 }}>
        <Stack direction={{ xs: 'column', md: 'row' }} justifyContent="space-between" alignItems={{ md: 'center' }} spacing={2}>
          <Box>
            <Typography variant="h4">Capital Expenditure & Asset Lifecycle</Typography>
            <Typography color="text.secondary" sx={{ mt: 0.5 }}>
              Live backend analytics from CAPEX Engine (CPX-001) and Asset Lifecycle Engine (LIF-001).
            </Typography>
          </Box>
          <Stack direction="row" spacing={1}>
            <Chip icon={<CheckCircleIcon />} label="Backend Connected" color="success" variant="outlined" />
            <Chip label="Architecture 1.3.0" variant="outlined" />
          </Stack>
        </Stack>
      </Paper>

      <Box sx={{ display: 'grid', gap: 2, gridTemplateColumns: { xs: '1fr', sm: 'repeat(2, 1fr)', lg: 'repeat(4, 1fr)' }, mb: 3 }}>
        <MetricCard title="Total Plant Investment" value={formatMoney(cpxPlt.total_equipment_investment_inr)} subtitle={`Equipment count: ${cpxPlt.total_equipment}`} tone={theme.palette.primary.main} />
        <MetricCard title="Current Replacement Value" value={formatMoney(cpxPlt.current_replacement_value_inr)} subtitle={`Risk Index: ${lifPlt.lifecycle_risk_index}`} tone="#0e7490" />
        <MetricCard title="Investment Density" value={`${formatMoney(cpxPlt.investment_per_sq_m)} / m²`} subtitle={`Plant area: ${formatNum(cpxPlt.plant_area_sq_m, 0)} m²`} tone="#b7791f" />
        <MetricCard title="Avg Equipment Cost" value={formatMoney(cpxPlt.average_equipment_cost_inr)} subtitle={`Known cost items: ${cpxPlt.equipment_with_known_cost}`} tone="#6d5bd0" />
      </Box>

      <Card variant="outlined" sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>CAPEX Highlights</Typography>
          <Stack direction={{ xs: 'column', md: 'row' }} spacing={3} divider={<Divider orientation="vertical" flexItem />}>
            <Box sx={{ flex: 1 }}>
              <Typography variant="subtitle2" color="text.secondary">Highest Value Building</Typography>
              <Typography variant="h6" sx={{ mt: 0.5 }}>{cpxPlt.highest_value_building_name}</Typography>
              <Typography variant="body2" color="text.secondary">
                Investment: {formatMoney(cpxPlt.highest_value_building_investment_inr)} ({cpxPlt.highest_value_building_id})
              </Typography>
            </Box>
            <Box sx={{ flex: 1 }}>
              <Typography variant="subtitle2" color="text.secondary">Highest Value Department</Typography>
              <Typography variant="h6" sx={{ mt: 0.5 }}>{cpxPlt.highest_value_department}</Typography>
              <Typography variant="body2" color="text.secondary">
                Investment: {formatMoney(cpxPlt.highest_value_department_investment_inr)}
              </Typography>
            </Box>
          </Stack>
        </CardContent>
      </Card>

      <Card variant="outlined">
        <CardContent>
          <Typography variant="h6" gutterBottom>Building CAPEX & Lifecycle Summary</Typography>
          <TableContainer>
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell>Building ID</TableCell>
                  <TableCell>Building Name</TableCell>
                  <TableCell align="right">Equipment Count</TableCell>
                  <TableCell align="right">Building Investment (INR)</TableCell>
                  <TableCell align="right">Investment Share (%)</TableCell>
                  <TableCell align="right">Replacement Value Due (INR)</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {capex.summary.building_summary.map((bld) => {
                  const lifBld = lifecycle.summary.building_summary.find((l) => l.building_id === bld.building_id);
                  return (
                    <TableRow key={bld.building_id}>
                      <TableCell>{bld.building_id}</TableCell>
                      <TableCell>{bld.building_name}</TableCell>
                      <TableCell align="right">{bld.equipment_count}</TableCell>
                      <TableCell align="right">{formatMoney(bld.building_investment_inr)}</TableCell>
                      <TableCell align="right">{formatNum(bld.investment_share_percent, 2)}%</TableCell>
                      <TableCell align="right">{formatMoney(lifBld?.replacement_value_due_inr)}</TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>
    </Box>
  );
}
