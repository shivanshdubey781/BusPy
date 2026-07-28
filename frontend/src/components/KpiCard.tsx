import { Card, CardContent, Typography } from '@mui/material';
import { SummaryKpi } from '../types/kpi';

interface Props {
  kpi: SummaryKpi;
}

export function KpiCard({ kpi }: Props) {
  return (
    <Card variant="outlined">
      <CardContent>
        <Typography color="text.secondary" variant="body2">
          {kpi.label}
        </Typography>
        <Typography variant="h5">
          {kpi.value}{kpi.unit ? ` ${kpi.unit}` : ''}
        </Typography>
      </CardContent>
    </Card>
  );
}
