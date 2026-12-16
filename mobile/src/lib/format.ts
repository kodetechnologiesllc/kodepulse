import { Platform, Share } from 'react-native';

export const firstName = (name: string) => name.trim().split(/\s+/)[0] || name;

export function greeting(date = new Date()) {
  const h = date.getHours();
  return h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening';
}

export const initials = (name: string) =>
  name.trim().split(/\s+/).slice(0, 2).map((w) => w[0]?.toUpperCase() ?? '').join('');

export const subtitle = (title?: string | null, company?: string | null) =>
  [title, company].filter(Boolean).join(', ');

/** Opens the phone's share sheet. In a browser without one, copies the link instead. Returns what happened. */
export async function shareLink(url: string, message: string): Promise<'shared' | 'copied' | 'failed'> {
  try {
    if (Platform.OS === 'web' && !(navigator as Navigator & { share?: unknown }).share) {
      await navigator.clipboard.writeText(url);
      return 'copied';
    }
    await Share.share(Platform.OS === 'ios' ? { message, url } : { message: `${message} ${url}` });
    return 'shared';
  } catch {
    return 'failed';
  }
}
