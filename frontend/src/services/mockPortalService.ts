import { BuildingScore, SummaryKpi } from '../types/kpi';

export class MockPortalService {
  getSummaryKpis(): SummaryKpi[] {
    return [
      { label: 'Factory Health', value: '84.96', unit: '%' },
      { label: 'Factory Readiness', value: '80', unit: '/100' },
      { label: 'Architecture', value: '1.3.0 FROZEN' },
      { label: 'Analytics Engines', value: '6' }
    ];
  }

  getBuildingScores(): BuildingScore[] {
    return [
      { building: 'Phase-1 Front Shed (B)', investment: 'INR 42,045,000', utilization: '22.33%', lifecycle: 'Healthy/Unknown', score: 47.33 },
      { building: 'Rear Shed (C)', investment: 'INR 67,465,000', utilization: '40.08%', lifecycle: 'Healthy/Unknown', score: 65.08 }
    ];
  }
}

export const portalService = new MockPortalService();
