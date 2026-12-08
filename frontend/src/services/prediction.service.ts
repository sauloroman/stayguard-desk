import { buildQueryParams } from '../api/buildQueryParams';
import { httpClient, type HttpClientAdapter } from '../api/httpClient.adapter';
import type {
  BatchPredictionPayload,
  BatchPredictionResponse,
  CreatePredictionPayload,
  OperationalSummary,
  PredictionRecord,
  UpdatePredictionPayload,
} from '../types/prediction.types';
import type { PaginatedResult, QueryPayload } from '../types/query.types';

export class PredictionService {
  private readonly http: HttpClientAdapter;

  constructor(http: HttpClientAdapter = httpClient) {
    this.http = http;
  }

  public getAll(
    query: QueryPayload<PredictionRecord> = {}
  ): Promise<PaginatedResult<PredictionRecord>> {
    return this.http.get<PaginatedResult<PredictionRecord>>('/predictions', {
      params: buildQueryParams(query),
    });
  }

  public getSummary(): Promise<OperationalSummary> {
    return this.http.get<OperationalSummary>('/predictions/summary');
  }

  public getById(id: string): Promise<PredictionRecord> {
    return this.http.get<PredictionRecord>(`/predictions/${id}`);
  }

  public create(payload: CreatePredictionPayload): Promise<PredictionRecord> {
    return this.http.post<PredictionRecord>('/predictions', payload);
  }

  public batchPredict(payload: BatchPredictionPayload): Promise<BatchPredictionResponse> {
    return this.http.post<BatchPredictionResponse>('/predictions/batch', payload);
  }

  public update(id: string, payload: UpdatePredictionPayload): Promise<PredictionRecord> {
    return this.http.patch<PredictionRecord>(`/predictions/${id}`, payload);
  }

  public deleteById(id: string): Promise<{ message: string }> {
    return this.http.delete<{ message: string }>(`/predictions/${id}`);
  }
}

export const predictionService = new PredictionService();
