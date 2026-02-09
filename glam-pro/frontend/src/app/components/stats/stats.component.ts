import { Component, OnInit } from '@angular/core';
import { ChatService } from '../../services/chat.service';
import { SystemStats } from '../../models/chat.model';

@Component({
  selector: 'app-stats',
  template: `
    <div class="stats-grid">
      <div class="stat-card">
        <h4>Django Backend</h4>
        <div class="value">
          <span [class]="'status ' + (stats.djangoStatus === 'online' ? 'online' : 'offline')"></span>
          {{ stats.djangoStatus }}
        </div>
      </div>
      
      <div class="stat-card">
        <h4>FastAPI Service</h4>
        <div class="value">
          <span [class]="'status ' + (stats.fastApiStatus === 'online' ? 'online' : 'offline')"></span>
          {{ stats.fastApiStatus }}
        </div>
      </div>
      
      <div class="stat-card">
        <h4>Total Messages</h4>
        <div class="value">{{ stats.totalMessages }}</div>
      </div>
      
      <div class="stat-card">
        <h4>Beauty Advice</h4>
        <div class="value">{{ stats.beautyAdviceCount }}</div>
      </div>
      
      <div class="stat-card">
        <h4>App Support</h4>
        <div class="value">{{ stats.appSupportCount }}</div>
      </div>
      
      <div class="stat-card">
        <h4>Out of Scope</h4>
        <div class="value">{{ stats.outOfScopeCount }}</div>
      </div>
    </div>
  `
})
export class StatsComponent implements OnInit {
  stats: SystemStats = {
    djangoStatus: 'offline',
    fastApiStatus: 'offline',
    totalMessages: 0,
    beautyAdviceCount: 0,
    appSupportCount: 0,
    outOfScopeCount: 0
  };

  constructor(private chatService: ChatService) {}

  ngOnInit(): void {
    this.chatService.stats$.subscribe(stats => {
      this.stats = stats;
    });
  }
}
