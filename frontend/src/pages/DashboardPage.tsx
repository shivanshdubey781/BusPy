import AccountBalanceIcon from '@mui/icons-material/AccountBalance';
import AirIcon from '@mui/icons-material/Air';
import AutorenewIcon from '@mui/icons-material/Autorenew';
import BoltIcon from '@mui/icons-material/Bolt';
import DataUsageIcon from '@mui/icons-material/DataUsage';
import FactoryIcon from '@mui/icons-material/Factory';
import LightbulbIcon from '@mui/icons-material/Lightbulb';
import SpaceDashboardIcon from '@mui/icons-material/SpaceDashboard';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';
import WaterDropIcon from '@mui/icons-material/WaterDrop';
import { Alert, Box, Card, CardContent, Chip, CircularProgress, Divider, LinearProgress, Stack, Typography, alpha, useTheme } from '@mui/material';
import { Bar, Doughnut } from 'react-chartjs-2';
import { ArcElement, BarElement, CategoryScale, Chart as ChartJS, Legend, LinearScale, Tooltip } from 'chart.js';
import { ReactNode } from 'react';
import { useDashboardDataset } from '../hooks/useDashboardDataset';

ChartJS.register(CategoryScale, LinearScale, BarElement, ArcElement, Tooltip, Legend);

function numberValue(value: number | null | undefined, digits = 2) {
  if (value === null || value === undefined) {
    return 'N/A';
  }
  return new Intl.NumberFormat('en-IN', { maximumFractionDigits: digits }).format(value);
}

function moneyValue(value: number | null | undefined) {
  if (value === null || value === undefined) {
    return 'N/A';
  }
  return `Rs ${new Intl.NumberFormat('en-IN', { notation: 'compact', maximumFractionDigits: 2 }).format(value)}`;
}

function statusColor(score: number | null | undefined) {
  if (score === null || score === undefined) {
    return 'default';
  }
  if (score >= 80) {
    return 'success';
  }
  if (score >= 60) {
    return 'warning';
  }
  return 'error';
}

function statusLabel(score: number | null | undefined) {
  if (score === null || score === undefined) {
    return 'Unknown';
  }
  if (score >= 80) {
    return 'Healthy';
  }
  if (score >= 60) {
    return 'Watch';
  }
  return 'Critical';
}

interface MetricCardProps {
  title: string;
  value: string;
  detail: string;
  icon: ReactNode;
  tone: string;
  progress?: number | null;
}

function MetricCard({ title, value, detail, icon, tone, progress }: MetricCardProps) {
  return (
    <Card variant="outlined" sx={{ height: '100%', borderColor: alpha(tone, 0.22) }}>
      <CardContent sx={{ height: '100%' }}>
        <Stack spacing={2} sx={{ height: '100%' }}>
          <Stack direction="row" alignItems="flex-start" justifyContent="space-between" spacing={2}>
            <Box>
              <Typography variant="overline" color="text.secondary">
                {title}
              </Typography>
              <Typography variant="h5" sx={{ mt: 0.25, lineHeight: 1.15 }}>
                {value}
              </Typography>
            </Box>
            <Box sx={{ bgcolor: alpha(tone, 0.12), color: tone, borderRadius: 1.5, display: 'grid', p: 1, placeItems: 'center' }}>
              {icon}
            </Box>
          </Stack>
          <Typography variant="body2" color="text.secondary" sx={{ flexGrow: 1 }}>
            {detail}
          </Typography>
          {progress !== undefined && (
            <LinearProgress
              variant="determinate"
              value={Math.max(0, Math.min(100, progress ?? 0))}
              sx={{ bgcolor: alpha(tone, 0.12), borderRadius: 4, height: 8, '& .MuiLinearProgress-bar': { bgcolor: tone } }}
            />
          )}
        </Stack>
      </CardContent>
    </Card>
  );
}

export function DashboardPage() {
  const theme = useTheme();
  const { dataset, error, isLoading } = useDashboardDataset();
  if (isLoading) {
    return (
      <Box sx={{ alignItems: 'center', display: 'flex', minHeight: 360, justifyContent: 'center' }}>
        <CircularProgress />
      </Box>
    );
  }
  if (error || !dataset) {
    return <Alert severity="error">{error?.message ?? 'Dashboard API did not return data.'}</Alert>;
  }

  const { summary_kpis: summary, composite_kpis: composite } = dataset;
  const palette = {
    blue: theme.palette.primary.main,
    green: theme.palette.secondary.main,
    amber: '#b7791f',
    red: '#c2410c',
    violet: '#6d5bd0',
    cyan: '#0e7490',
    slate: '#475569'
  };
  const factoryHealth = composite.factory_health_score;

  const cardGrid = {
    display: 'grid',
    gap: 2,
    gridTemplateColumns: { xs: '1fr', sm: 'repeat(2, minmax(0, 1fr))', xl: 'repeat(4, minmax(0, 1fr))' }
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { labels: { boxWidth: 10, usePointStyle: true } },
      tooltip: { intersect: false }
    },
    scales: {
      x: { grid: { display: false } },
      y: { beginAtZero: true, grid: { color: alpha(theme.palette.text.primary, 0.08) } }
    }
  };

  const utilityChart = {
    labels: ['Electrical', 'Air', 'Water'],
    datasets: [
      {
        label: 'Demand',
        data: [summary.utilities.electrical_demand_kw ?? 0, summary.utilities.air_demand_cfm ?? 0, summary.utilities.water_demand_lpd ?? 0],
        backgroundColor: [palette.blue, palette.green, palette.cyan],
        borderRadius: 6
      }
    ]
  };

  const readinessChart = {
    labels: ['Factory Health', 'Expansion', 'Lifecycle', 'EDQI'],
    datasets: [
      {
        data: [
          composite.factory_health_score ?? 0,
          composite.expansion_readiness_index ?? 0,
          composite.lifecycle_readiness_index ?? 0,
          composite.engineering_data_quality_index ?? 0
        ],
        backgroundColor: [palette.blue, palette.green, palette.violet, palette.amber],
        borderColor: theme.palette.background.paper,
        borderWidth: 3
      }
    ]
  };

  const buildingChart = {
    labels: dataset.building_scorecard.map((item) => item.building),
    datasets: [
      {
        label: 'Investment',
        data: dataset.building_scorecard.map((item) => item.investment_inr ?? 0),
        backgroundColor: palette.blue,
        borderRadius: 6
      },
      {
        label: 'Electrical load',
        data: dataset.building_scorecard.map((item) => item.electrical_load_kw ?? 0),
        backgroundColor: palette.amber,
        borderRadius: 6
      }
    ]
  };

  return (
    <Box sx={{ pb: 4 }}>
      <Box
        sx={{
          bgcolor: 'background.paper',
          border: '1px solid',
          borderColor: 'divider',
          borderRadius: 2,
          mb: 3,
          p: { xs: 2, md: 3 }
        }}
      >
        <Stack direction={{ xs: 'column', lg: 'row' }} alignItems={{ xs: 'stretch', lg: 'center' }} justifyContent="space-between" spacing={3}>
          <Box>
            <Typography variant="h4">Executive Dashboard</Typography>
            <Typography color="text.secondary" sx={{ mt: 0.5 }}>
              KPI-001 visualization from dashboard_dataset.json.
            </Typography>
          </Box>
          <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap>
            <Chip label={`Factory Status: ${statusLabel(factoryHealth)}`} color={statusColor(factoryHealth)} />
            <Chip label={`Validation: ${dataset.metadata.validation_status}`} color="success" variant="outlined" />
            <Chip label={`Architecture ${dataset.metadata.architecture_version} ${dataset.metadata.architecture_status}`} variant="outlined" />
          </Stack>
        </Stack>
      </Box>

      <Box sx={cardGrid}>
        <MetricCard title="Factory Health" value={`${numberValue(factoryHealth)}%`} detail={`Factory readiness score ${numberValue(composite.factory_readiness_score, 0)}/100`} icon={<FactoryIcon />} tone={palette.blue} progress={factoryHealth} />
        <MetricCard title="Electrical" value={`${numberValue(summary.utilities.electrical_demand_kw)} kW`} detail={`Connected load ${numberValue(summary.utilities.electrical_connected_load_kw)} kW`} icon={<BoltIcon />} tone={palette.amber} />
        <MetricCard title="Air" value={`${numberValue(summary.utilities.air_demand_cfm)} CFM`} detail="Compressed air demand from KPI dataset." icon={<AirIcon />} tone={palette.green} />
        <MetricCard title="Water" value={`${numberValue(summary.utilities.water_demand_lpd, 0)} LPD`} detail="Peak water demand from KPI dataset." icon={<WaterDropIcon />} tone={palette.cyan} />
        <MetricCard title="Space" value={`${numberValue(summary.space.space_utilization_percent)}%`} detail={`Equipment density ${numberValue(summary.space.equipment_density_per_1000_sq_m)} per 1000 sq.m`} icon={<SpaceDashboardIcon />} tone={palette.violet} progress={summary.space.space_utilization_percent} />
        <MetricCard title="Expansion" value={`${numberValue(summary.space.expansion_capacity_percent)}%`} detail={`Candidate: ${dataset.executive_insights.expansion_candidate ?? 'N/A'}`} icon={<TrendingUpIcon />} tone={palette.green} progress={summary.space.expansion_capacity_percent} />
        <MetricCard title="CAPEX" value={moneyValue(summary.finance.total_investment_inr)} detail={`Investment density ${moneyValue(summary.finance.investment_density_inr_per_sq_m)} / sq.m`} icon={<AccountBalanceIcon />} tone={palette.blue} />
        <MetricCard title="Replacement Value" value={moneyValue(summary.finance.replacement_value_inr)} detail={`Critical assets ${numberValue(summary.lifecycle.critical_assets, 0)}`} icon={<AutorenewIcon />} tone={palette.red} />
        <MetricCard title="EDQI" value={`${numberValue(summary.data_quality.overall_edqi_percent)}%`} detail={`Power ${numberValue(summary.data_quality.power_completeness_percent)}%, footprint ${numberValue(summary.data_quality.footprint_completeness_percent)}%`} icon={<DataUsageIcon />} tone={palette.slate} progress={summary.data_quality.overall_edqi_percent} />
      </Box>

      <Box sx={{ display: 'grid', gap: 2, gridTemplateColumns: { xs: '1fr', lg: '1.35fr 0.85fr' }, mt: 3 }}>
        <Card variant="outlined">
          <CardContent>
            <Typography variant="h6">Factory Utilities</Typography>
            <Box sx={{ height: 320, mt: 2 }}>
              <Bar data={utilityChart} options={{ ...chartOptions, plugins: { ...chartOptions.plugins, legend: { display: false } } }} />
            </Box>
          </CardContent>
        </Card>
        <Card variant="outlined">
          <CardContent>
            <Typography variant="h6">Readiness Indices</Typography>
            <Box sx={{ height: 320, mt: 2 }}>
              <Doughnut data={readinessChart} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } } }} />
            </Box>
          </CardContent>
        </Card>
      </Box>

      <Box sx={{ display: 'grid', gap: 2, gridTemplateColumns: { xs: '1fr', xl: '1.2fr 0.8fr' }, mt: 3 }}>
        <Card variant="outlined">
          <CardContent>
            <Typography variant="h6">Building Scorecard</Typography>
            <Box sx={{ height: 340, mt: 2 }}>
              <Bar data={buildingChart} options={chartOptions} />
            </Box>
          </CardContent>
        </Card>
        <Box sx={{ display: 'grid', gap: 2, gridTemplateColumns: { xs: '1fr', md: '1fr 1fr', xl: '1fr' } }}>
          <Card variant="outlined">
            <CardContent>
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
                <WarningAmberIcon color="warning" />
                <Typography variant="h6">Top Risks</Typography>
              </Stack>
              <Stack divider={<Divider flexItem />} spacing={1.5}>
                {dataset.top_risks.map((item) => (
                  <Stack key={item.risk} direction="row" alignItems="center" justifyContent="space-between" spacing={2}>
                    <Typography variant="body2">{item.risk}</Typography>
                    <Chip size="small" label={item.severity ?? 'N/A'} color={item.severity === 'High' ? 'error' : 'warning'} variant="outlined" />
                  </Stack>
                ))}
              </Stack>
            </CardContent>
          </Card>
          <Card variant="outlined">
            <CardContent>
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
                <LightbulbIcon color="secondary" />
                <Typography variant="h6">Top Opportunities</Typography>
              </Stack>
              <Stack divider={<Divider flexItem />} spacing={1.5}>
                {dataset.top_opportunities.map((item) => (
                  <Box key={item.opportunity}>
                    <Typography variant="body2" fontWeight={700}>
                      {item.opportunity}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {item.building ? `${item.building}: ${numberValue(item.utilization_percent)}% utilization` : `Overall EDQI ${numberValue(item.overall_edqi_percent)}%`}
                    </Typography>
                  </Box>
                ))}
              </Stack>
            </CardContent>
          </Card>
        </Box>
      </Box>
    </Box>
  );
}
