import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { engineeringApiService } from '../services/engineeringApi';
import { EngineeringDataset, EngineeringRecord, EngineeringTreeNode } from '../types/engineering';

interface EngineeringWorkspaceContextValue {
  dataset: EngineeringDataset;
  loading: boolean;
  error?: string;
  selectedItem?: EngineeringRecord;
  tree: EngineeringTreeNode[];
  quickSearch: string;
  setQuickSearch: (value: string) => void;
  globalSearch: string;
  setGlobalSearch: (value: string) => void;
  expandedTreeIds: Set<string>;
  toggleTreeNode: (id: string) => void;
  collapseTree: () => void;
  expandTree: () => void;
  exportGrid: () => void;
  registerGridExporter: (exporter?: () => void) => void;
  selectItem: (id: string, type: EngineeringRecord['type']) => void;
  selectMetadataItem: (metadata: { type: EngineeringRecord['type']; code?: string; name?: string; id?: string }) => void;
  refresh: () => void;
}

const emptyDataset: EngineeringDataset = { buildings: [], departments: [], equipment: [] };
const EngineeringWorkspaceContext = createContext<EngineeringWorkspaceContextValue | undefined>(undefined);

function sameBuilding(department: EngineeringRecord, building: EngineeringRecord) {
  return department.buildingId === building.id || department.buildingName === building.name || department.raw.building_code === building.code;
}

function sameDepartment(equipment: EngineeringRecord, department: EngineeringRecord) {
  return equipment.departmentId === department.id || equipment.departmentName === department.name || equipment.raw.department_code === department.code;
}

function buildTree(dataset: EngineeringDataset): EngineeringTreeNode[] {
  return [
    {
      id: 'site',
      type: 'site',
      label: 'Site',
      children: dataset.buildings.map((building) => ({
        id: building.id,
        type: 'building',
        label: building.name,
        code: building.code,
        children: dataset.departments.filter((department) => sameBuilding(department, building)).map((department) => ({
          id: department.id,
          type: 'department',
          label: department.name,
          code: department.code,
          children: dataset.equipment.filter((equipment) => sameDepartment(equipment, department)).map((equipment) => ({
            id: equipment.id,
            type: 'equipment',
            label: equipment.name,
            code: equipment.code
          }))
        }))
      }))
    }
  ];
}

function flattenIds(nodes: EngineeringTreeNode[]): string[] {
  return nodes.flatMap((node) => [node.id, ...flattenIds(node.children ?? [])]);
}

export function EngineeringWorkspaceProvider({ children }: { children: ReactNode }) {
  const [dataset, setDataset] = useState<EngineeringDataset>(emptyDataset);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>();
  const [selectedItem, setSelectedItem] = useState<EngineeringRecord>();
  const [quickSearch, setQuickSearch] = useState('');
  const [globalSearch, setGlobalSearch] = useState('');
  const [expandedTreeIds, setExpandedTreeIds] = useState<Set<string>>(new Set(['site']));
  const [gridExporter, setGridExporter] = useState<(() => void) | undefined>();
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 60000);

    setLoading(true);
    setError(undefined);
    engineeringApiService.getEngineeringDataset(controller.signal)
      .then((nextDataset) => {
        setDataset(nextDataset);
        setSelectedItem(nextDataset.buildings[0] ?? nextDataset.departments[0] ?? nextDataset.equipment[0]);
      })
      .catch((loadError: unknown) => {
        if ((loadError as Error).name !== 'AbortError') {
          setError(loadError instanceof Error ? loadError.message : 'Engineering workspace data could not be loaded.');
        } else {
          setError('Engineering workspace data request timed out.');
        }
      })
      .finally(() => {
        window.clearTimeout(timeout);
        setLoading(false);
      });

    return () => {
      window.clearTimeout(timeout);
      controller.abort();
    };
  }, [reloadKey]);

  const selectItem = useCallback((id: string, type: EngineeringRecord['type']) => {
    if (type === 'site') {
      setSelectedItem(undefined);
      return;
    }
    const allItems = [...dataset.buildings, ...dataset.departments, ...dataset.equipment];
    setSelectedItem(allItems.find((item) => item.id === id && item.type === type));
  }, [dataset]);

  const selectMetadataItem = useCallback((metadata: { type: EngineeringRecord['type']; code?: string; name?: string; id?: string }) => {
    if (metadata.type === 'site') {
      setSelectedItem(undefined);
      return;
    }
    const allItems = [...dataset.buildings, ...dataset.departments, ...dataset.equipment];
    const selected = allItems.find((item) => (
      item.type === metadata.type
      && (
        item.id === metadata.id
        || Boolean(metadata.code && item.code === metadata.code)
        || Boolean(metadata.name && item.name === metadata.name)
      )
    ));
    setSelectedItem(selected);
  }, [dataset]);

  const tree = useMemo(() => buildTree(dataset), [dataset]);

  const toggleTreeNode = useCallback((id: string) => {
    setExpandedTreeIds((previous) => {
      const next = new Set(previous);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  }, []);

  const collapseTree = useCallback(() => setExpandedTreeIds(new Set()), []);
  const expandTree = useCallback(() => setExpandedTreeIds(new Set(flattenIds(tree))), [tree]);
  const exportGrid = useCallback(() => gridExporter?.(), [gridExporter]);
  const registerGridExporter = useCallback((exporter?: () => void) => setGridExporter(() => exporter), []);

  const value = useMemo(() => ({
    dataset,
    loading,
    error,
    selectedItem,
    tree,
    quickSearch,
    setQuickSearch,
    globalSearch,
    setGlobalSearch,
    expandedTreeIds,
    toggleTreeNode,
    collapseTree,
    expandTree,
    exportGrid,
    registerGridExporter,
    selectItem,
    selectMetadataItem,
    refresh: () => setReloadKey((key) => key + 1)
  }), [collapseTree, dataset, error, expandedTreeIds, expandTree, exportGrid, globalSearch, loading, quickSearch, registerGridExporter, selectItem, selectMetadataItem, selectedItem, toggleTreeNode, tree]);

  return <EngineeringWorkspaceContext.Provider value={value}>{children}</EngineeringWorkspaceContext.Provider>;
}

export function useEngineeringWorkspace() {
  const context = useContext(EngineeringWorkspaceContext);
  if (!context) {
    throw new Error('useEngineeringWorkspace must be used inside EngineeringWorkspaceProvider');
  }
  return context;
}
