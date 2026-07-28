import { jsPDF } from 'jspdf';

export interface ReportItem {
  name: string;
  category: string;
  status: string;
}

export interface ReportListResponse {
  reports: ReportItem[];
}

export interface ReportContentResponse {
  path: string;
  filename: string;
  content: string;
  content_type: string;
}

export class ReportService {
  async getReports(): Promise<ReportItem[]> {
    try {
      const response = await fetch('/api/reports', { headers: { Accept: 'application/json' } });
      if (response.ok) {
        const data = (await response.json()) as ReportListResponse | ReportItem[];
        if (Array.isArray(data)) return data;
        if ('reports' in data && Array.isArray(data.reports)) return data.reports;
      }
    } catch {
      // fallback to v1 endpoint
    }
    const fallbackResponse = await fetch('/api/v1/reports', { headers: { Accept: 'application/json' } });
    if (!fallbackResponse.ok) throw new Error(`Reports API failed with status ${fallbackResponse.status}`);
    const fallbackData = (await fallbackResponse.json()) as ReportListResponse | ReportItem[];
    if (Array.isArray(fallbackData)) return fallbackData;
    return fallbackData.reports ?? [];
  }

  async getReportContent(filePath: string): Promise<ReportContentResponse> {
    const url = `/api/reports/content?path=${encodeURIComponent(filePath)}`;
    const response = await fetch(url, { headers: { Accept: 'application/json' } });
    if (!response.ok) {
      const fallbackUrl = `/api/v1/reports/content?path=${encodeURIComponent(filePath)}`;
      const fallbackResponse = await fetch(fallbackUrl, { headers: { Accept: 'application/json' } });
      if (!fallbackResponse.ok) {
        throw new Error(`Report content failed with status ${fallbackResponse.status}`);
      }
      return (await fallbackResponse.json()) as ReportContentResponse;
    }
    return (await response.json()) as ReportContentResponse;
  }

  async downloadPdf(filePath: string, filename: string, content?: string): Promise<void> {
    try {
      const response = await fetch(`/api/reports/pdf?path=${encodeURIComponent(filePath)}`);
      if (response.ok) {
        const blob = await response.blob();
        this.triggerDownload(blob, filename.replace(/\.(json|md|txt)$/i, '.pdf'));
        return;
      }
    } catch {
      // fallback to client-side jsPDF
    }

    // Client-side PDF generation fallback
    const pdf = new jsPDF({ orientation: 'portrait', unit: 'mm', format: 'a4' });
    pdf.setFont('helvetica', 'bold');
    pdf.setFontSize(16);
    pdf.text('M/S EVOLET HEALTHCARE PVT LTD', 14, 18);

    pdf.setFont('helvetica', 'bold');
    pdf.setFontSize(12);
    pdf.text(`Engineering Deliverable Report: ${filename}`, 14, 26);

    pdf.setFont('helvetica', 'normal');
    pdf.setFontSize(9);
    pdf.setTextColor(100);
    pdf.text(`File Path: ${filePath}`, 14, 32);
    pdf.line(14, 35, 196, 35);

    pdf.setFontSize(8);
    pdf.setTextColor(30);

    const lines = (content ?? '').split('\n');
    let y = 42;
    for (const line of lines) {
      if (y > 280) {
        pdf.addPage();
        y = 15;
      }
      const textLine = line.length > 110 ? line.substring(0, 110) + '...' : line;
      pdf.text(textLine, 14, y);
      y += 4.5;
    }

    pdf.save(filename.replace(/\.(json|md|txt)$/i, '.pdf'));
  }

  async downloadCsv(filePath: string, filename: string, content?: string): Promise<void> {
    try {
      const response = await fetch(`/api/reports/csv?path=${encodeURIComponent(filePath)}`);
      if (response.ok) {
        const blob = await response.blob();
        this.triggerDownload(blob, filename.replace(/\.(json|md|txt)$/i, '.csv'));
        return;
      }
    } catch {
      // fallback to client-side CSV
    }

    // Client-side CSV generation fallback
    let csvData = 'Metric / Line, Value\n';
    if (content) {
      try {
        const json = JSON.parse(content);
        const flatten = (obj: Record<string, unknown>, prefix = ''): string => {
          let str = '';
          for (const [k, v] of Object.entries(obj)) {
            const key = prefix ? `${prefix}.${k}` : k;
            if (v && typeof v === 'object') {
              str += flatten(v as Record<string, unknown>, key);
            } else {
              str += `"${key.replace(/"/g, '""')}","${String(v ?? '').replace(/"/g, '""')}"\n`;
            }
          }
          return str;
        };
        csvData = 'Metric / Property Path, Value\n' + flatten(json);
      } catch {
        const lines = content.split('\n');
        csvData = 'Line, Content\n' + lines.map((l, i) => `${i + 1},"${l.replace(/"/g, '""')}"`).join('\n');
      }
    }

    const blob = new Blob([csvData], { type: 'text/csv;charset=utf-8' });
    this.triggerDownload(blob, filename.replace(/\.(json|md|txt)$/i, '.csv'));
  }

  private triggerDownload(blob: Blob, filename: string) {
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = filename;
    anchor.click();
    URL.revokeObjectURL(url);
  }
}

export const reportService = new ReportService();
