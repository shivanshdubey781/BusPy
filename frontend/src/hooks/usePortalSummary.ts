import { useMemo } from 'react';
import { portalService } from '../services/mockPortalService';

export function usePortalSummary() {
  return useMemo(() => portalService.getSummaryKpis(), []);
}
