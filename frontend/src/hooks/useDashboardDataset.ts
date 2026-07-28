import { useEffect, useState } from 'react';
import { dashboardDatasetService } from '../services/dashboardDatasetService';
import { DashboardDataset } from '../types/dashboard';

export function useDashboardDataset() {
  const [dataset, setDataset] = useState<DashboardDataset | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let active = true;
    dashboardDatasetService
      .getDashboardDataset()
      .then((data) => {
        if (active) {
          setDataset(data);
          setError(null);
        }
      })
      .catch((requestError) => {
        if (active) {
          setError(requestError instanceof Error ? requestError : new Error('Dashboard API request failed'));
        }
      })
      .finally(() => {
        if (active) {
          setIsLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  return { dataset, error, isLoading };
}
