import { Component, OnInit } from '@angular/core';
import { ChatService } from '../../services/chat.service';
import { DebugLog } from '../../models/chat.model';

@Component({
  selector: 'app-debug-panel',
  template: `
    <div class="card">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
        <h3 style="margin: 0;">🔍 Debug Console</h3>
        <button 
          (click)="clearLogs()" 
          style="padding: 6px 12px; background: #dc3545; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 0.85rem;">
          Clear
        </button>
      </div>
      
      <div class="debug-panel">
        <div *ngIf="debugLogs.length === 0" style="text-align: center; color: #858585; padding: 20px;">
          No debug logs yet...
        </div>
        
        <div *ngFor="let log of debugLogs" [class]="'debug-entry ' + log.type">
          <div class="timestamp">{{ log.timestamp | date:'HH:mm:ss.SSS' }}</div>
          <div class="label">{{ getLogLabel(log.type) }}:</div>
          <div style="margin-top: 4px;">{{ log.message }}</div>
          <div *ngIf="log.data" style="margin-top: 8px; padding: 8px; background: #1e1e1e; border-radius: 4px; overflow-x: auto;">
            <pre style="margin: 0; font-size: 0.75rem; color: #ce9178;">{{ formatData(log.data) }}</pre>
          </div>
        </div>
      </div>
      
      <div style="margin-top: 16px; padding: 12px; background: #f8f9fa; border-radius: 8px;">
        <h4 style="margin-bottom: 8px; font-size: 0.9rem;">Quick Actions</h4>
        <div style="display: flex; gap: 8px; flex-wrap: wrap;">
          <button (click)="fetchConcerns()" class="action-btn">Get Concerns</button>
          <button (click)="fetchProducts()" class="action-btn">Get Products</button>
          <button (click)="fetchSponsors()" class="action-btn">Get Sponsors</button>
          <button (click)="checkHealth()" class="action-btn">Check Health</button>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .action-btn {
      padding: 8px 16px;
      background: #667eea;
      color: white;
      border: none;
      border-radius: 6px;
      font-size: 0.85rem;
      cursor: pointer;
      transition: background 0.3s;
    }
    .action-btn:hover {
      background: #5568d3;
    }
  `]
})
export class DebugPanelComponent implements OnInit {
  debugLogs: DebugLog[] = [];

  constructor(private chatService: ChatService) {}

  ngOnInit(): void {
    this.chatService.debugLogs$.subscribe(logs => {
      this.debugLogs = logs;
    });
  }

  getLogLabel(type: string): string {
    const labels: any = {
      'info': 'ℹ INFO',
      'error': '❌ ERROR',
      'request': '⬆ REQUEST',
      'response': '⬇ RESPONSE'
    };
    return labels[type] || type.toUpperCase();
  }

  formatData(data: any): string {
    try {
      return JSON.stringify(data, null, 2);
    } catch {
      return String(data);
    }
  }

  clearLogs(): void {
    this.chatService.clearDebugLogs();
  }

  fetchConcerns(): void {
    this.chatService.getConcerns().subscribe({
      next: () => {},
      error: (err) => console.error('Failed to fetch concerns', err)
    });
  }

  fetchProducts(): void {
    this.chatService.getProducts().subscribe({
      next: () => {},
      error: (err) => console.error('Failed to fetch products', err)
    });
  }

  fetchSponsors(): void {
    this.chatService.getSponsors().subscribe({
      next: () => {},
      error: (err) => console.error('Failed to fetch sponsors', err)
    });
  }

  checkHealth(): void {
    this.chatService.checkSystemHealth();
  }
}
