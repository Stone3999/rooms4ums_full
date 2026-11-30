import { Component, inject, Input, Output, EventEmitter, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ForumService } from '../../core/services/forum.service';
import { LanguageService } from '../../core/services/language.service';

const MAX_ATTACHMENTS = 5;
const MAX_ATTACHMENT_BYTES = 3 * 1024 * 1024;
const ATTACHMENT_MIME_TYPES: Record<string, string> = {
  jpg: 'image/jpeg',
  jpeg: 'image/jpeg',
  png: 'image/png',
  webp: 'image/webp',
  pdf: 'application/pdf',
  doc: 'application/msword',
  docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  txt: 'text/plain'
};

@Component({
  selector: 'app-post-create',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="post-create-container win-panel">
      <div class="win-title-bar">
        <div class="win-title">{{ langService.translate('NEW_POST') }}</div>
        <button class="win-button close" (click)="onCancel.emit()">X</button>
      </div>

      <div class="form-content">
        <div class="field">
          <label>{{ langService.translate('TITLE') }}</label>
          <input type="text" [(ngModel)]="postData.title" (ngModelChange)="resetSubmissionKey()" class="win-input" placeholder="Título del post...">
        </div>

        <div class="field">
          <label>{{ langService.translate('CONTENT') }}</label>
          <textarea [(ngModel)]="postData.content" (ngModelChange)="resetSubmissionKey()" class="win-input" rows="6" placeholder="¿Qué estás pensando?"></textarea>
        </div>

        <div class="field">
          <label>FOTOS O DOCUMENTOS (MÁXIMO 5, 3 MB CADA UNO)</label>
          <input
            #attachmentPicker
            class="file-picker"
            type="file"
            multiple
            accept=".jpg,.jpeg,.png,.webp,.pdf,.doc,.docx,.txt"
            [disabled]="isSubmitting()"
            (change)="onFilesSelected($event)">
          <button class="win-button" type="button" [disabled]="isSubmitting()" (click)="attachmentPicker.click()">
            <i class="pixelart-icons-font-attachment"></i> ADJUNTAR ARCHIVOS
          </button>
          <div class="selected-files" *ngIf="selectedFiles.length">
            <div class="selected-file" *ngFor="let file of selectedFiles; let i = index">
              <span>{{ file.name }} ({{ formatFileSize(file.size) }})</span>
              <button class="win-button remove-file" type="button" [disabled]="isSubmitting()" (click)="removeFile(i)">QUITAR</button>
            </div>
          </div>
        </div>

        <div class="form-actions">
          <button class="win-button" (click)="onCancel.emit()">{{ langService.translate('CANCEL') }}</button>
          <button class="win-button accent" [disabled]="isSubmitting() || !postData.title || !postData.content" (click)="submit()">
            {{ isSubmitting() ? 'PUBLICANDO...' : langService.translate('PUBLISH') }}
          </button>
        </div>

        <div class="upload-error" *ngIf="errorMessage()">
          <i class="pixelart-icons-font-warning"></i>
          <span>{{ errorMessage() }}</span>
        </div>
      </div>
    </div>
  `,
  styles: [`
    :host { display: block; width: 100%; max-width: 600px; }
    .post-create-container { width: 100%; margin: 0 auto; flex-shrink: 0; }
    .form-content { padding: 15px; display: flex; flex-direction: column; gap: 15px; overflow-y: auto; max-height: 80vh; }
    .field { display: flex; flex-direction: column; gap: 5px; flex-shrink: 0; }
    .field label { font-size: 0.7rem; font-weight: bold; color: var(--accent-color); }
    
    .form-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 10px; }
    textarea { resize: vertical; }
    .file-picker { display: none; }
    .selected-files { display: flex; flex-direction: column; gap: 6px; }
    .selected-file { display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 0.7rem; overflow-wrap: anywhere; }
    .remove-file { flex-shrink: 0; }

    .upload-error {
      display: flex; align-items: flex-start; gap: 8px; padding: 10px;
      border: 1px solid #a33; background: rgba(255, 0, 0, 0.08);
      color: #ff8a8a; font-size: 0.72rem; line-height: 1.4;
    }
    .upload-error i { font-size: 1rem; }
  `]
})
export class PostCreateComponent {
  @Input() roomId: string = '';
  @Output() onCreated = new EventEmitter<any>();
  @Output() onCancel = new EventEmitter<void>();

  forumService = inject(ForumService);
  langService = inject(LanguageService);

  postData = { title: '', content: '' };
  selectedFiles: File[] = [];
  isSubmitting = signal(false);
  errorMessage = signal<string | null>(null);
  private submissionKey = this.newSubmissionKey();

  resetSubmissionKey() {
    this.submissionKey = this.newSubmissionKey();
  }

  private newSubmissionKey(): string {
    const uniqueId = globalThis.crypto?.randomUUID?.()
      ?? `${Date.now()}_${Math.random().toString(36).slice(2)}`;
    return `web_${uniqueId}`;
  }

  onFilesSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    const files = Array.from(input.files ?? []);
    input.value = '';
    let validationError: string | null = null;

    for (const file of files) {
      if (this.selectedFiles.length >= MAX_ATTACHMENTS) {
        validationError = `Solo puedes adjuntar hasta ${MAX_ATTACHMENTS} archivos.`;
        break;
      }

      const extension = file.name.split('.').pop()?.toLowerCase() ?? '';
      const expectedMimeType = ATTACHMENT_MIME_TYPES[extension];
      if (!expectedMimeType || (file.type && file.type !== expectedMimeType && file.type !== 'application/octet-stream')) {
        validationError = `${file.name}: formato no permitido. Usa JPG, PNG, WebP, PDF, DOC, DOCX o TXT.`;
        continue;
      }
      if (file.size === 0) {
        validationError = `${file.name}: el archivo está vacío.`;
        continue;
      }
      if (file.size > MAX_ATTACHMENT_BYTES) {
        validationError = `${file.name}: cada archivo debe pesar máximo 3 MB.`;
        continue;
      }

      this.selectedFiles.push(new File([file], file.name, { type: expectedMimeType }));
      this.resetSubmissionKey();
    }

    this.errorMessage.set(validationError);
  }

  removeFile(index: number) {
    this.selectedFiles.splice(index, 1);
    this.resetSubmissionKey();
  }

  formatFileSize(bytes: number): string {
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  private describeError(error: any): string {
    const raw = error?.error?.message ?? error?.message ?? error;
    const text = Array.isArray(raw) ? raw.join(' · ') : String(raw);
    if (text.includes('0 Unknown Error') || text.includes('Http failure response')) {
      return 'NO SE PUDO CONECTAR CON EL SERVIDOR. INTENTA DE NUEVO.';
    }
    return text.toUpperCase();
  }

  async submit() {
    if (!this.postData.title || !this.postData.content) return;

    this.isSubmitting.set(true);
    this.errorMessage.set(null);
    const formData = new FormData();
    formData.append('title', this.postData.title);
    formData.append('content', this.postData.content);
    formData.append('roomId', this.roomId);
    for (const file of this.selectedFiles) {
      formData.append('files', file, file.name);
    }

    try {
      const result = await this.forumService.createPost(formData, this.submissionKey);
      this.onCreated.emit(result);
      this.resetSubmissionKey();
      this.isSubmitting.set(false);
    } catch (error) {
      console.error('Error creating post:', error);
      this.errorMessage.set(this.describeError(error));
      this.isSubmitting.set(false);
    }
  }
}
