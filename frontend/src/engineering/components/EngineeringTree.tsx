import AccountTreeIcon from '@mui/icons-material/AccountTree';
import ApartmentIcon from '@mui/icons-material/Apartment';
import BusinessIcon from '@mui/icons-material/Business';
import ExpandLessIcon from '@mui/icons-material/ExpandLess';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import PrecisionManufacturingIcon from '@mui/icons-material/PrecisionManufacturing';
import SearchIcon from '@mui/icons-material/Search';
import { Box, IconButton, InputAdornment, List, ListItemButton, ListItemIcon, ListItemText, Paper, Skeleton, TextField, Tooltip, Typography } from '@mui/material';
import { useMemo, useState } from 'react';
import { useEngineeringWorkspace } from '../context/EngineeringWorkspaceContext';
import { EngineeringTreeNode } from '../types/engineering';

const icons = {
  site: <AccountTreeIcon fontSize="small" />,
  building: <BusinessIcon fontSize="small" />,
  department: <ApartmentIcon fontSize="small" />,
  equipment: <PrecisionManufacturingIcon fontSize="small" />
};

function filterTree(nodes: EngineeringTreeNode[], search: string): EngineeringTreeNode[] {
  if (!search.trim()) return nodes;
  const needle = search.toLowerCase();
  return nodes
    .map((node) => ({ ...node, children: filterTree(node.children ?? [], search) }))
    .filter((node) => node.label.toLowerCase().includes(needle) || node.code?.toLowerCase().includes(needle) || (node.children?.length ?? 0) > 0);
}

function TreeNode({ node, depth, expanded, selectedId, onToggle }: {
  node: EngineeringTreeNode;
  depth: number;
  expanded: Set<string>;
  selectedId?: string;
  onToggle: (id: string) => void;
}) {
  const { selectItem } = useEngineeringWorkspace();
  const hasChildren = Boolean(node.children?.length);
  const isOpen = expanded.has(node.id);

  return (
    <>
      <ListItemButton
        selected={selectedId === node.id}
        onClick={() => selectItem(node.id, node.type)}
        aria-label={`${node.type} ${node.label}`}
        sx={{ pl: 1 + depth * 2, borderRadius: 1, mb: 0.25 }}
      >
        <ListItemIcon sx={{ minWidth: 32 }}>{icons[node.type]}</ListItemIcon>
        <ListItemText primary={node.label} secondary={node.code} primaryTypographyProps={{ noWrap: true, fontSize: 14 }} secondaryTypographyProps={{ noWrap: true }} />
        {hasChildren && (
          <IconButton
            size="small"
            aria-label={isOpen ? `Collapse ${node.label}` : `Expand ${node.label}`}
            onClick={(event) => {
              event.stopPropagation();
              onToggle(node.id);
            }}
          >
            {isOpen ? <ExpandLessIcon fontSize="small" /> : <ExpandMoreIcon fontSize="small" />}
          </IconButton>
        )}
      </ListItemButton>
      {hasChildren && isOpen && node.children?.map((child) => (
        <TreeNode key={`${child.type}-${child.id}`} node={child} depth={depth + 1} expanded={expanded} selectedId={selectedId} onToggle={onToggle} />
      ))}
    </>
  );
}

export function EngineeringTree() {
  const { tree, loading, selectedItem, expandedTreeIds, toggleTreeNode, collapseTree, expandTree } = useEngineeringWorkspace();
  const [search, setSearch] = useState('');
  const visibleTree = useMemo(() => filterTree(tree, search), [search, tree]);

  return (
    <Paper elevation={0} sx={{ p: 2, height: '100%', border: 1, borderColor: 'divider', overflow: 'hidden' }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1.5 }}>
        <Typography variant="h6">Engineering Tree</Typography>
        <Box>
          <Tooltip title="Collapse tree">
            <IconButton size="small" aria-label="Collapse tree" onClick={collapseTree}><ExpandLessIcon /></IconButton>
          </Tooltip>
          <Tooltip title="Expand tree">
            <IconButton size="small" aria-label="Expand tree" onClick={expandTree}><ExpandMoreIcon /></IconButton>
          </Tooltip>
        </Box>
      </Box>
      <TextField
        fullWidth
        size="small"
        label="Search"
        value={search}
        onChange={(event) => setSearch(event.target.value)}
        InputProps={{ startAdornment: <InputAdornment position="start"><SearchIcon fontSize="small" /></InputAdornment> }}
      />
      <Box sx={{ mt: 1.5, height: 'calc(100% - 96px)', overflow: 'auto' }}>
        {loading ? (
          Array.from({ length: 7 }).map((_, index) => <Skeleton key={index} height={36} />)
        ) : visibleTree.length ? (
          <List dense aria-label="Engineering hierarchy">
            {visibleTree.map((node) => (
              <TreeNode key={node.id} node={node} depth={0} expanded={expandedTreeIds} selectedId={selectedItem?.id} onToggle={toggleTreeNode} />
            ))}
          </List>
        ) : (
          <Typography color="text.secondary" sx={{ mt: 3, textAlign: 'center' }}>No engineering items found.</Typography>
        )}
      </Box>
    </Paper>
  );
}
