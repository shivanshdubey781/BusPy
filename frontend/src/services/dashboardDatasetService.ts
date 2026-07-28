import { DashboardDataset } from '../types/dashboard';

export class DashboardDatasetService {
  async getDashboardDataset(): Promise<DashboardDataset> {
    const response = await fetch('/api/dashboard', {
      headers: {
        Accept: 'application/json'
      }
    });
    if (!response.ok) {
      throw new Error(`Dashboard API failed with status ${response.status}`);
    }
    return (await response.json()) as DashboardDataset;
  }
}

export const dashboardDatasetService = new DashboardDatasetService();
