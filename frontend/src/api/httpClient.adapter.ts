import axios, { isAxiosError, type AxiosInstance, type AxiosRequestConfig } from 'axios';
import { envs } from '../config/envs';

export interface HttpRequestConfig {
  params?: Record<string, string | number | boolean | undefined>;
  headers?: Record<string, string>;
}

export class HttpClientAdapter {
  private readonly client: AxiosInstance;

  constructor(baseURL: string = envs.API_URL) {
    this.client = axios.create({
      baseURL,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  public async get<T>(url: string, config?: HttpRequestConfig): Promise<T> {
    const response = await this.client.get<T>(url, config as AxiosRequestConfig);
    return response.data;
  }

  public async post<T>(url: string, body?: unknown, config?: HttpRequestConfig): Promise<T> {
    const response = await this.client.post<T>(url, body, config as AxiosRequestConfig);
    return response.data;
  }

  public async patch<T>(url: string, body?: unknown, config?: HttpRequestConfig): Promise<T> {
    const response = await this.client.patch<T>(url, body, config as AxiosRequestConfig);
    return response.data;
  }

  public async delete<T>(url: string, config?: HttpRequestConfig): Promise<T> {
    const response = await this.client.delete<T>(url, config as AxiosRequestConfig);
    return response.data;
  }

  public static getErrorMessage(error: unknown): string {
    if (isAxiosError<{ error?: string; message?: string }>(error)) {
      return (
        error.response?.data?.error ??
        error.response?.data?.message ??
        error.message ??
        'Error de comunicación con el servidor.'
      );
    }

    if (error instanceof Error) {
      return error.message;
    }

    return 'Ocurrió un error inesperado.';
  }
}

export const httpClient = new HttpClientAdapter();
