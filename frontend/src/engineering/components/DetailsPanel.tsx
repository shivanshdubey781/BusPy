import AirIcon from '@mui/icons-material/Air';
import BoltIcon from '@mui/icons-material/Bolt';
import InfoIcon from '@mui/icons-material/Info';
import SquareFootIcon from '@mui/icons-material/SquareFoot';
import WaterDropIcon from '@mui/icons-material/WaterDrop';
import { Accordion, AccordionDetails, AccordionSummary, Box, Chip, Divider, Paper, Skeleton, Stack, Typography } from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import { useEngineeringWorkspace } from '../context/EngineeringWorkspaceContext';
import { EngineeringRecord } from '../types/engineering';

function valueText(value: unknown) {
  return value === undefined || value === null || value === '' ? 'Not provided' : String(value);
}

function DetailRow({ label, value }: { label: string; value: unknown }) {
  return (
    <Box sx={{ display: 'grid', gridTemplateColumns: '120px 1fr', gap: 1, py: 0.75 }}>
      <Typography color="text.secondary" variant="body2">{label}</Typography>
      <Typography variant="body2" sx={{ wordBreak: 'break-word' }}>{valueText(value)}</Typography>
    </Box>
  );
}

function rowsFor(item: EngineeringRecord) {
  if (item.type === 'building') {
    return [
      ['Name', item.name], ['Code', item.code], ['Area', item.area], ['Departments', item.departments],
      ['Power', item.power], ['Air', item.air], ['Water', item.water], ['Space', item.space], ['Status', item.status]
    ];
  }
  if (item.type === 'department') {
    return [
      ['Name', item.name], ['Building', item.buildingName], ['Equipment Count', item.equipmentCount],
      ['Connected Load', item.connectedLoad], ['Air Consumption', item.airConsumption],
      ['Water Consumption', item.waterConsumption], ['Area', item.area], ['Status', item.status]
    ];
  }
  return [
    ['Name', item.name], ['Equipment Code', item.code], ['Category', item.departmentName],
    ['Area / Building', item.buildingName],
    ['Quantity', item.raw?.quantity], ['Capacity', item.raw?.capacity],
    ['Power (kW)', item.power], ['Air Requirement', item.air], ['Water Requirement', item.water],
    ['Floor Space (sq.ft)', item.space],
    ['Lifecycle', item.lifecycle], ['Replacement Value', item.replacementValue], ['Status', item.status]
  ];
}

export function DetailsPanel() {
  const { selectedItem, loading } = useEngineeringWorkspace();

  return (
    <Paper elevation={0} sx={{ p: 2, height: '100%', border: 1, borderColor: 'divider', overflow: 'auto' }}>
      <Typography variant="h6" gutterBottom>Details</Typography>
      {loading ? (
        <Stack spacing={1}>{Array.from({ length: 8 }).map((_, index) => <Skeleton key={index} height={28} />)}</Stack>
      ) : selectedItem ? (
        <>
          <Stack direction="row" spacing={1} sx={{ mb: 2, flexWrap: 'wrap' }}>
            <Chip size="small" icon={<InfoIcon />} label={selectedItem.type} />
            <Chip size="small" label={selectedItem.status ?? 'Status not provided'} color={selectedItem.status ? 'primary' : 'default'} variant="outlined" />
          </Stack>
          {rowsFor(selectedItem).map(([label, value]) => <DetailRow key={String(label)} label={String(label)} value={value} />)}
          <Divider sx={{ my: 2 }} />
          <Accordion defaultExpanded>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}><Typography>Utilities</Typography></AccordionSummary>
            <AccordionDetails>
              <Stack spacing={1}>
                <DetailRow label="Power" value={selectedItem.power ?? selectedItem.connectedLoad} />
                <DetailRow label="Air" value={selectedItem.air ?? selectedItem.airConsumption} />
                <DetailRow label="Water" value={selectedItem.water ?? selectedItem.waterConsumption} />
                <DetailRow label="Space" value={selectedItem.space ?? selectedItem.area} />
              </Stack>
            </AccordionDetails>
          </Accordion>
        </>
      ) : (
        <Box sx={{ textAlign: 'center', py: 6 }}>
          <InfoIcon color="disabled" sx={{ fontSize: 48 }} />
          <Typography variant="h6">Select an item</Typography>
          <Typography color="text.secondary">Building, department, and equipment details appear here.</Typography>
        </Box>
      )}
    </Paper>
  );
}

export function SvgViewerPlaceholder() {
  return (
    <Paper elevation={0} sx={{ p: 2, border: 1, borderColor: 'divider', minHeight: 180 }}>
      <Typography variant="h6" gutterBottom>Factory Layout</Typography>
      <Box sx={{ border: 1, borderStyle: 'dashed', borderColor: 'divider', minHeight: 110, display: 'grid', placeItems: 'center', bgcolor: 'action.hover' }}>
        <Stack direction="row" spacing={2} alignItems="center">
          <SquareFootIcon color="disabled" />
          <Typography color="text.secondary">SVG Viewer Coming Soon</Typography>
        </Stack>
      </Box>
      <Stack direction="row" spacing={1} sx={{ mt: 1.5 }}>
        <Chip size="small" icon={<BoltIcon />} label="Power" variant="outlined" />
        <Chip size="small" icon={<AirIcon />} label="Air" variant="outlined" />
        <Chip size="small" icon={<WaterDropIcon />} label="Water" variant="outlined" />
      </Stack>
    </Paper>
  );
}
