/**
 * Crestview Engineering Platform (CEP)
 *
 * React context for the Site Recommendation feature.
 * Provides shared state (input, response, loading, error) and
 * the runAnalysis action to the entire site-planning page tree.
 */

import React, {
  createContext,
  useCallback,
  useContext,
  useRef,
  useState,
} from 'react';

import { analyzeSite } from '../services/siteRecommendationApi';
import type {
  MachineSpec,
  SiteBoundary,
  SiteInputRequest,
  SiteRecommendationResponse,
} from '../types/siteRecommendation';
import { DEFAULT_BOUNDARY } from '../types/siteRecommendation';

// ---------------------------------------------------------------------------
// Context shape
// ---------------------------------------------------------------------------

interface SiteRecommendationState {
  boundary: SiteBoundary;
  machines: MachineSpec[];
  response: SiteRecommendationResponse | null;
  loading: boolean;
  error: string | null;
  placementMode: 'optimized' | 'zones' | 'linear_production';
}

interface SiteRecommendationActions {
  setBoundary: (b: SiteBoundary) => void;
  setMachines: (machines: MachineSpec[]) => void;
  addMachine: (machine: MachineSpec) => void;
  removeMachine: (code: string) => void;
  updateMachine: (code: string, updated: MachineSpec) => void;
  setPlacementMode: (mode: 'optimized' | 'zones' | 'linear_production') => void;
  runAnalysis: () => Promise<void>;
  reset: () => void;
}

type SiteRecommendationContextValue = SiteRecommendationState & SiteRecommendationActions;

// ---------------------------------------------------------------------------
// Context creation
// ---------------------------------------------------------------------------

const SiteRecommendationContext = createContext<SiteRecommendationContextValue | null>(null);

// ---------------------------------------------------------------------------
// Provider
// ---------------------------------------------------------------------------

interface SiteRecommendationProviderProps {
  children: React.ReactNode;
}

export function SiteRecommendationProvider({ children }: SiteRecommendationProviderProps) {
  const [boundary, setBoundary] = useState<SiteBoundary>(DEFAULT_BOUNDARY);
  const [machines, setMachines] = useState<MachineSpec[]>([]);
  const [response, setResponse] = useState<SiteRecommendationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [placementMode, setPlacementMode] = useState<'optimized' | 'zones' | 'linear_production'>('optimized');  // v4: changed from 'zones' to 'optimized'

  const abortRef = useRef<AbortController | null>(null);

  const addMachine = useCallback((machine: MachineSpec) => {
    setMachines((prev) => [...prev, machine]);
  }, []);

  const removeMachine = useCallback((code: string) => {
    setMachines((prev) => prev.filter((m) => m.code !== code));
  }, []);

  const updateMachine = useCallback((code: string, updated: MachineSpec) => {
    setMachines((prev) => prev.map((m) => (m.code === code ? updated : m)));
  }, []);

  const runAnalysis = useCallback(async () => {
    if (machines.length === 0) {
      setError('Add at least one machine before running the analysis.');
      return;
    }

    // Cancel any in-flight request
    abortRef.current?.abort();
    abortRef.current = new AbortController();

    setLoading(true);
    setError(null);

    const payload: SiteInputRequest = {
      boundary,
      machines,
      placement_mode: placementMode,
    };

    try {
      const result = await analyzeSite(payload, abortRef.current.signal);
      setResponse(result);
    } catch (err: unknown) {
      if (err instanceof Error && err.name === 'AbortError') {
        return; // Cancelled — do not update state
      }
      setError(
        err instanceof Error
          ? err.message
          : 'An unknown error occurred. Please try again.',
      );
    } finally {
      setLoading(false);
    }
  }, [boundary, machines, placementMode]);

  const reset = useCallback(() => {
    abortRef.current?.abort();
    setMachines([]);
    setBoundary(DEFAULT_BOUNDARY);
    setResponse(null);
    setError(null);
    setLoading(false);
    setPlacementMode('zones');
  }, []);

  const value: SiteRecommendationContextValue = {
    boundary,
    machines,
    response,
    loading,
    error,
    placementMode,
    setBoundary,
    setMachines,
    addMachine,
    removeMachine,
    updateMachine,
    setPlacementMode,
    runAnalysis,
    reset,
  };

  return (
    <SiteRecommendationContext.Provider value={value}>
      {children}
    </SiteRecommendationContext.Provider>
  );
}

// ---------------------------------------------------------------------------
// Hook
// ---------------------------------------------------------------------------

export function useSiteRecommendation(): SiteRecommendationContextValue {
  const ctx = useContext(SiteRecommendationContext);
  if (!ctx) {
    throw new Error(
      'useSiteRecommendation must be used inside a SiteRecommendationProvider',
    );
  }
  return ctx;
}
