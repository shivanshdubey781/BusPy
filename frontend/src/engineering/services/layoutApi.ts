export async function getFactoryLayoutSvg(signal?: AbortSignal): Promise<string> {
  const response = await fetch('/api/layout', { headers: { Accept: 'image/svg+xml' }, signal });
  if (!response.ok) {
    throw new Error('/api/layout failed with status ' + response.status);
  }
  const svg = await response.text();
  if (!svg.trim().startsWith('<svg') && !svg.includes('<svg')) {
    throw new Error('Factory layout response is not a valid SVG document.');
  }
  return svg;
}
