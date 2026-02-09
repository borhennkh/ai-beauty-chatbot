import { Component, OnInit, ViewChild, ElementRef, AfterViewChecked } from '@angular/core';
import { ChatService } from './services/chat.service';
import { ChatMessage, Product, MessageMetadata, SystemStats } from './models/chat.model';

@Component({
  selector: 'app-root',
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent implements OnInit, AfterViewChecked {
  @ViewChild('chatMessages') private chatMessagesContainer!: ElementRef;
  @ViewChild('inputTextarea') private inputTextarea!: ElementRef;

  title = 'Glam Pro Beauty Assistant';
  sessionId: string = '';
  currentTime: string = '';
  userInput: string = '';
  isTyping: boolean = false;
  messages: ChatMessage[] = [];
  currentProducts: Product[] = [];
  currentMetadata?: MessageMetadata;
  systemStats: SystemStats = {
    djangoStatus: 'offline',
    fastApiStatus: 'offline',
    totalMessages: 0,
    beautyAdviceCount: 0,
    appSupportCount: 0,
    outOfScopeCount: 0
  };

  private shouldScrollToBottom = false;

  constructor(private chatService: ChatService) {}

  ngOnInit() {
    this.generateSessionId();
    this.updateCurrentTime();
    this.checkSystemHealth();
    
    // Subscribe to stats updates
    this.chatService.stats$.subscribe(stats => {
      this.systemStats = stats;
    });
  }

  ngAfterViewChecked() {
    if (this.shouldScrollToBottom) {
      this.scrollToBottom();
      this.shouldScrollToBottom = false;
    }
  }

  generateSessionId() {
    const timestamp = Date.now();
    const random = Math.random().toString(36).substr(2, 9);
    this.sessionId = `${timestamp}_${random}`.substring(0, 12);
  }

  updateCurrentTime() {
    const now = new Date();
    this.currentTime = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }

  checkSystemHealth() {
    this.chatService.checkSystemHealth();
  }

  refreshConnection() {
    this.checkSystemHealth();
  }

  getStatusText(): string {
    if (this.systemStats.djangoStatus === 'online' && this.systemStats.fastApiStatus === 'online') {
      return 'All Systems Online';
    }
    if (this.systemStats.djangoStatus === 'offline' && this.systemStats.fastApiStatus === 'offline') {
      return 'Systems Offline';
    }
    return 'Partial Connection';
  }

  sendMessage() {
    if (!this.userInput.trim() || this.isTyping) return;

    const message = this.userInput.trim();
    this.addUserMessage(message);
    this.userInput = '';
    this.isTyping = true;

    this.chatService.sendMessage({ message, session_id: this.sessionId }).subscribe({
      next: (response) => {
        this.isTyping = false;
        this.addBotMessage(response.reply || response.response || 'No response received', response.metadata, response.products);
        
        if (response.products && response.products.length > 0) {
          this.currentProducts = response.products;
        }
        
        if (response.metadata) {
          this.currentMetadata = response.metadata;
        }

        this.systemStats.totalMessages += 2;
        this.shouldScrollToBottom = true;
      },
      error: (error) => {
        this.isTyping = false;
        this.addErrorMessage('Failed to get response. Please check your connection.');
        console.error('Chat error:', error);
      }
    });
  }

  sendQuickQuery(query: string) {
    this.userInput = query;
    this.sendMessage();
  }

  onEnterKey(event: KeyboardEvent) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.sendMessage();
    }
  }

  addUserMessage(text: string) {
    const message: ChatMessage = {
      id: Date.now().toString(),
      type: 'user',
      message: text,
      timestamp: new Date()
    };
    this.messages.push(message);
    this.shouldScrollToBottom = true;
  }

  addBotMessage(text: string, metadata?: MessageMetadata, products?: Product[]) {
    const message: ChatMessage = {
      id: Date.now().toString(),
      type: 'bot',
      message: text,
      timestamp: new Date(),
      metadata,
      products
    };
    this.messages.push(message);
    this.shouldScrollToBottom = true;
  }

  addErrorMessage(text: string) {
    const message: ChatMessage = {
      id: Date.now().toString(),
      type: 'bot',
      message: text,
      timestamp: new Date()
    };
    this.messages.push(message);
    this.shouldScrollToBottom = true;
  }

  formatMessage(text: string): string {
    return text
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/\n\n/g, '</p><p>')
      .replace(/\n/g, '<br>');
  }

  scrollToBottom() {
    try {
      if (this.chatMessagesContainer) {
        const element = this.chatMessagesContainer.nativeElement;
        element.scrollTop = element.scrollHeight;
      }
    } catch (err) {
      console.error('Scroll error:', err);
    }
  }

  getRelevance(): number {
    return this.currentMetadata?.query_understood ? 90 : 40;
  }

  createNewSession() {
    this.generateSessionId();
    this.messages = [];
    this.currentProducts = [];
    this.currentMetadata = undefined;
    this.systemStats.totalMessages = 0;
  }

  clearChat() {
    if (confirm('Are you sure you want to clear the chat?')) {
      this.messages = [];
      this.currentProducts = [];
      this.currentMetadata = undefined;
    }
  }

  exportChat() {
    const chatText = this.messages.map(msg => {
      const time = msg.timestamp.toLocaleTimeString();
      const sender = msg.type === 'user' ? 'You' : 'Beauty Assistant';
      return `[${time}] ${sender}: ${msg.message}`;
    }).join('\n\n');

    const blob = new Blob([chatText], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `beauty-chat-${this.sessionId}.txt`;
    link.click();
    window.URL.revokeObjectURL(url);
  }
}
