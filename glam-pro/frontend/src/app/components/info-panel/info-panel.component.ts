import { Component, OnInit } from '@angular/core';
import { ChatService } from '../../services/chat.service';

@Component({
  selector: 'app-info-panel',
  templateUrl: './info-panel.component.html',
  styleUrls: ['./info-panel.component.css']
})
export class InfoPanelComponent implements OnInit {
  products: any[] = [];
  productCount = 0;
  
  // Analysis data
  intentValue = '-';
  productsSuggested = 'No';
  ragActive = 'Checking...';
  responseType = '-';
  relevanceWidth = 0;

  // Test queries
  testQueries = [
    { query: 'I have acne-prone skin, what should I use?', icon: 'fa-leaf', label: 'Acne-prone skin' },
    { query: 'Recommend a frizz control product for curly hair', icon: 'fa-wind', label: 'Frizz control' },
    { query: 'What\'s the best anti-aging serum?', icon: 'fa-clock', label: 'Anti-aging' },
    { query: 'How to take care of dry lips?', icon: 'fa-kiss-wink-heart', label: 'Dry lips' },
    { query: 'Difference between SPF 30 and SPF 50', icon: 'fa-sun', label: 'SPF comparison' },
    { query: 'Gentle makeup remover for sensitive eyes', icon: 'fa-eye', label: 'Makeup remover' }
  ];

  constructor(private chatService: ChatService) {}

  ngOnInit(): void {
    this.chatService.stats$.subscribe(stats => {
      this.ragActive = stats.fastApiStatus === 'online' ? 'Yes' : 'No';
    });
  }

  updateProducts(products: any[]): void {
    this.products = products || [];
    this.productCount = this.products.length;
  }

  updateAnalysis(metadata: any): void {
    if (!metadata) return;
    
    this.intentValue = metadata.intent || '-';
    this.productsSuggested = metadata.products_suggested ? 'Yes' : 'No';
    this.responseType = metadata.response_type || '-';
    this.relevanceWidth = metadata.query_understood ? 90 : 40;
  }

  sendTestQuery(query: string): void {
    // This will be handled by the chat component
    // We'll emit an event or use a service
  }
}
