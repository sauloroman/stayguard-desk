import { httpClient, type HttpClientAdapter } from '../api/httpClient.adapter';
import type {
  DatasetSummary,
  EvaluationReport,
  RepresentativeCase,
} from '../types/prediction.types';

export interface HealthResponse {
  status: string;
  service: string;
  databaseConnected: boolean;
}

export class AnalyticsService {
  private readonly http: HttpClientAdapter;

  constructor(http: HttpClientAdapter = httpClient) {
    this.http = http;
  }

  public getHealth(): Promise<HealthResponse> {
    return this.http.get<HealthResponse>('/health');
  }

  public getExperiments(): Promise<EvaluationReport> {
    return this.http.get<EvaluationReport>('/experiments');
  }

  public getTestCases(): Promise<{ data: RepresentativeCase[]; total: number }> {
    return this.http.get<{ data: RepresentativeCase[]; total: number }>('/test-cases');
  }

  public getDatasetSummary(): Promise<DatasetSummary> {
    return this.http.get<DatasetSummary>('/dataset');
  }
}

export const analyticsService = new AnalyticsService();
