import { useEffect, useState } from 'react';
import { assetService, CapexSummary, LifecycleSummary } from '../services/assetService';

export interface AssetsData {
  capex: CapexSummary;
  lifecycle: LifecycleSummary;
}

export function useAssetsData() {
  const [data, setData] = useState<AssetsData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    let isMounted = true;
    setIsLoading(true);
    Promise.all([assetService.getCapex(), assetService.getLifecycle()])
      .then(([capex, lifecycle]) => {
        if (isMounted) {
          setData({ capex, lifecycle });
          setIsLoading(false);
        }
      })
      .catch((err: unknown) => {
        if (isMounted) {
          setError(err instanceof Error ? err : new Error(String(err)));
          setIsLoading(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, []);

  return { data, isLoading, error };
}
