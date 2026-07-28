import { useEffect, useState } from 'react';
import { ReportItem, reportService } from '../services/reportService';

export function useReportsData() {
  const [reports, setReports] = useState<ReportItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    let isMounted = true;
    setIsLoading(true);
    reportService
      .getReports()
      .then((items) => {
        if (isMounted) {
          setReports(items);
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

  return { reports, isLoading, error };
}
