import { LayoutMetadataDocument } from './metadataTypes';

export async function getLayoutMetadata(signal?: AbortSignal): Promise<LayoutMetadataDocument> {
  const response = await fetch('/api/layout/metadata', { headers: { Accept: 'application/json' }, signal });
  if (!response.ok) {
    throw new Error('/api/layout/metadata failed with status ' + response.status);
  }
  return response.json() as Promise<LayoutMetadataDocument>;
}
