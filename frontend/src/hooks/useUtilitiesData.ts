import { useEffect, useState } from 'react';
import { AirSummary, ElectricalSummary, SpaceSummary, utilityService, WaterSummary } from '../services/utilityService';

export interface UtilitiesData {
  electrical: ElectricalSummary;
  air: AirSummary;
  water: WaterSummary;
  space: SpaceSummary;
}

export function useUtilitiesData() {
  const [data, setData] = useState<UtilitiesData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    let isMounted = true;
    setIsLoading(true);
    Promise.all([
      utilityService.getElectrical(),
      utilityService.getAir(),
      utilityService.getWater(),
      utilityService.getSpace()
    ])
      .then(([electrical, air, water, space]) => {
        if (isMounted) {
          setData({ electrical, air, water, space });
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
