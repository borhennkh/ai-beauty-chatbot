import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { BehaviorSubject, Observable } from 'rxjs';
import { tap, catchError } from 'rxjs/operators';
import { ChatRequest, ChatResponse, DebugLog, SystemStats } from '../models/chat.model';

@Injectable({
  providedIn: 'root'
})
export class ChatService {
  private djangoUrl = 'http://127.0.0.1:8000';
  private fastApiUrl = 'http://127.0.0.1:8001';

  private debugLogsSubject = new BehaviorSubject<DebugLog[]>([]);
  public debugLogs$ = this.debugLogsSubject.asObservable();

  private statsSubject = new BehaviorSubject<SystemStats>({
    djangoStatus: 'offline',
    fastApiStatus: 'offline',
    totalMessages: 0,
    beautyAdviceCount: 0,
    appSupportCount: 0,
    outOfScopeCount: 0
  });
  public stats$ = this.statsSubject.asObservable();

  constructor(private http: HttpClient) {
    this.checkSystemHealth();
  }

  sendMessage(request: ChatRequest): Observable<ChatResponse> {
    this.addDebugLog('request', 'Sending chat message', request);

    return this.http.post<ChatResponse>(`${this.fastApiUrl}/api/chat`, request).pipe(
      tap(response => {
        console.log('=== RAW RESPONSE FROM HTTP ===');
        console.log('Full response:', response);
        console.log('Type of response:', typeof response);
        console.log('Has sponsored_product?', 'sponsored_product' in response);
        console.log('sponsored_product value:', response.sponsored_product);
        console.log('==============================');
        
        this.addDebugLog('response', 'Received chat response', response);
        this.updateStats(response);
      }),
      catchError(error => {
        this.addDebugLog('error', 'Chat request failed', error);
        throw error;
      })
    );
  }

  checkSystemHealth(): void {
    // Check Django
    this.http.get(`${this.djangoUrl}/health/`).subscribe({
      next: () => {
        this.updateDjangoStatus('online');
        this.addDebugLog('info', 'Django backend: ONLINE');
      },
      error: () => {
        this.updateDjangoStatus('offline');
        this.addDebugLog('error', 'Django backend: OFFLINE');
      }
    });

    // Check FastAPI
    this.http.get(`${this.fastApiUrl}/api/health`).subscribe({
      next: () => {
        this.updateFastApiStatus('online');
        this.addDebugLog('info', 'FastAPI service: ONLINE');
      },
      error: () => {
        this.updateFastApiStatus('offline');
        this.addDebugLog('error', 'FastAPI service: OFFLINE');
      }
    });
  }

  getConcerns(): Observable<any> {
    return this.http.get(`${this.djangoUrl}/api/config/concerns/`).pipe(
      tap(data => this.addDebugLog('info', 'Fetched concerns from Django', data))
    );
  }

  getProducts(): Observable<any> {
    return this.http.get(`${this.djangoUrl}/api/config/products/`).pipe(
      tap(data => this.addDebugLog('info', 'Fetched products from Django', data))
    );
  }

  getSponsors(): Observable<any> {
    return this.http.get(`${this.djangoUrl}/api/config/sponsors/`).pipe(
      tap(data => this.addDebugLog('info', 'Fetched sponsors from Django', data))
    );
  }

  private addDebugLog(type: DebugLog['type'], message: string, data?: any): void {
    const logs = this.debugLogsSubject.value;
    const newLog: DebugLog = {
      timestamp: new Date(),
      type,
      message,
      data
    };
    this.debugLogsSubject.next([newLog, ...logs].slice(0, 50)); // Keep last 50 logs
  }

  private updateStats(response: ChatResponse): void {
    const currentStats = this.statsSubject.value;
    const newStats = { ...currentStats };
    
    newStats.totalMessages++;
    
    if (response.intent === 'BEAUTY_ADVICE') {
      newStats.beautyAdviceCount++;
    } else if (response.intent === 'APP_SUPPORT') {
      newStats.appSupportCount++;
    } else if (response.intent === 'OUT_OF_SCOPE') {
      newStats.outOfScopeCount++;
    }
    
    this.statsSubject.next(newStats);
  }

  private updateDjangoStatus(status: 'online' | 'offline'): void {
    const currentStats = this.statsSubject.value;
    this.statsSubject.next({ ...currentStats, djangoStatus: status });
  }

  private updateFastApiStatus(status: 'online' | 'offline'): void {
    const currentStats = this.statsSubject.value;
    this.statsSubject.next({ ...currentStats, fastApiStatus: status });
  }

  clearDebugLogs(): void {
    this.debugLogsSubject.next([]);
  }
}
