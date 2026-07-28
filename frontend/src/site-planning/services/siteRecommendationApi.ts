/**
 * Crestview Engineering Platform (CEP)
 *
 * Fetch wrapper for the Site Recommendation API.
 */

import type {
  ImportResultResponse,
  PDFExtractionResponse,
  SiteInputRequest,
  SiteRecommendationResponse,
} from '../types/siteRecommendation';

const ANALYZE_ENDPOINT = '/api/site-recommendation/analyze';
const IMPORT_ENDPOINT = '/api/site-recommendation/import-equipment';
const EXTRACT_ENDPOINT = '/api/site-recommendation/extract-site-pdf';

/**
 * POST the site input to the backend and return the recommendation response.
 */
export async function analyzeSite(
  payload: SiteInputRequest,
  signal?: AbortSignal,
): Promise<SiteRecommendationResponse> {
  const response = await fetch(ANALYZE_ENDPOINT, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'application/json',
    },
    body: JSON.stringify(payload),
    signal,
  });

  if (!response.ok) {
    throw new Error(
      `Site recommendation API returned ${response.status} ${response.statusText}`,
    );
  }

  return response.json() as Promise<SiteRecommendationResponse>;
}

/**
 * Upload an equipment register sheet (XLSX/CSV) for parsing.
 */
export async function importEquipment(
  file: File,
  signal?: AbortSignal,
): Promise<ImportResultResponse> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(IMPORT_ENDPOINT, {
    method: 'POST',
    body: formData,
    signal,
  });

  if (!response.ok) {
    throw new Error(
      `Equipment import API returned ${response.status} ${response.statusText}`,
    );
  }

  return response.json() as Promise<ImportResultResponse>;
}

/**
 * Upload a site drawing PDF to extract boundary lines.
 */
export async function extractSitePdf(
  file: File,
  signal?: AbortSignal,
): Promise<PDFExtractionResponse> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(EXTRACT_ENDPOINT, {
    method: 'POST',
    body: formData,
    signal,
  });

  if (!response.ok) {
    throw new Error(
      `PDF site extraction API returned ${response.status} ${response.statusText}`,
    );
  }

  return response.json() as Promise<PDFExtractionResponse>;
}
