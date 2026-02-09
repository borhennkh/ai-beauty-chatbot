import { Component, OnInit, ViewChild, ElementRef, AfterViewChecked, Input } from '@angular/core';
import { ChatService } from '../../services/chat.service';
import { ChatMessage } from '../../models/chat.model';

@Component({
  selector: 'app-chat',
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.css']
})
export class ChatComponent implements OnInit, AfterViewChecked {
  @ViewChild('messagesContainer') private messagesContainer!: ElementRef;
  @ViewChild('messageInput') private messageInput!: ElementRef;
  @Input() sessionId: string = '';
  
  messages: ChatMessage[] = [];
  userMessage: string = '';
  isLoading: boolean = false;
  private shouldScroll: boolean = false;

  constructor(private chatService: ChatService) {}

  ngOnInit(): void {
    this.addBotMessage('Hello! I\'m your AI beauty assistant. I can help with skincare, haircare, and cosmetic product recommendations. Ask me anything about beauty!');
  }

  ngAfterViewChecked(): void {
    if (this.shouldScroll) {
      this.scrollToBottom();
      this.shouldScroll = false;
    }
  }

  sendMessage(): void {
    if (!this.userMessage.trim() || this.isLoading) return;

    const userMsg: ChatMessage = {
      id: this.generateId(),
      type: 'user',
      message: this.userMessage,
      timestamp: new Date()
    };

    this.messages.push(userMsg);
    this.shouldScroll = true;

    const requestMessage = this.userMessage;
    this.userMessage = '';
    this.isLoading = true;

    this.chatService.sendMessage({ message: requestMessage, session_id: this.sessionId }).subscribe({
      next: (response) => {
        console.warn('🔥 BACKEND RESPONSE:', response);
        console.log('Sponsored product from backend:', response.sponsored_product);
        
        let messageText = response.reply || response.response || 'No response received';
        
        // TEMPORARY DEBUG: Add sponsored product to message text
        if (response.sponsored_product) {
          messageText += '\n\n---\n**SPONSORED PRODUCT:**\n';
          messageText += `**${response.sponsored_product.name}** by ${response.sponsored_product.brand}\n`;
          messageText += `${response.sponsored_product.description}\n`;
          messageText += `Price: ${response.sponsored_product.price}\n`;
          messageText += `_${response.sponsored_product.disclosure}_`;
        }
        
        const botMsg: ChatMessage = {
          id: this.generateId(),
          type: 'bot',
          message: messageText,
          timestamp: new Date(),
          intent: response.intent || response.metadata?.intent,
          concerns: response.concerns,
          sponsoredProduct: response.sponsored_product
        };
        
        console.log('Bot message object:', botMsg);
        console.log('Bot message sponsoredProduct:', botMsg.sponsoredProduct);
        
        this.messages.push(botMsg);
        this.shouldScroll = true;
        this.isLoading = false;
      },
      error: (error) => {
        const errorMsg: ChatMessage = {
          id: this.generateId(),
          type: 'bot',
          message: `⚠️ Error: ${error.message || 'Failed to get response. Please check if services are running.'}`,
          timestamp: new Date()
        };
        this.messages.push(errorMsg);
        this.shouldScroll = true;
        this.isLoading = false;
      }
    });
  }

  sendQuickQuery(query: string): void {
    this.userMessage = query;
    this.sendMessage();
  }

  onEnterKey(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.sendMessage();
    }
  }

  clearChat(): void {
    if (confirm('Are you sure you want to clear the chat?')) {
      const welcomeMessage = this.messages[0];
      this.messages = [welcomeMessage];
    }
  }

  formatMessage(message: string): string {
    // Convert markdown-style formatting
    return message
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/\n\n/g, '<br><br>')
      .replace(/\n/g, '<br>');
  }

  private addBotMessage(message: string): void {
    const botMsg: ChatMessage = {
      id: this.generateId(),
      type: 'bot',
      message,
      timestamp: new Date()
    };
    this.messages.push(botMsg);
    this.shouldScroll = true;
  }

  private scrollToBottom(): void {
    try {
      this.messagesContainer.nativeElement.scrollTop = this.messagesContainer.nativeElement.scrollHeight;
    } catch(err) { }
  }

  private generateId(): string {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
  }

  getIntentClass(intent: string): string {
    if (intent === 'BEAUTY_ADVICE') return 'beauty';
    if (intent === 'APP_SUPPORT') return 'support';
    return 'out';
  }
}

