// Talks to the Kode Pulse backend (the same server that runs usekodepulse.com).
export const API_URL = (process.env.EXPO_PUBLIC_API_URL ?? 'https://www.usekodepulse.com').replace(/\/$/, '');

export type Person = { id: number; name: string; title: string | null; company: string | null; avatar_url: string | null };

export type ShowKey = 'email' | 'phone' | 'website' | 'instagram' | 'facebook' | 'twitter' | 'linkedin' | 'bio';

export type Profile = Person & {
  email: string | null;
  phone: string | null;
  website: string | null;
  bio: string | null;
  instagram: string | null;
  facebook: string | null;
  twitter: string | null;
  linkedin: string | null;
  share_url: string;
} & Record<`show_${ShowKey}`, boolean>;

export type PublicCard = Person & {
  email: string | null; phone: string | null; website: string | null; bio: string | null;
  instagram: string | null; facebook: string | null; twitter: string | null; linkedin: string | null;
  share_url: string; saved: boolean; is_own: boolean;
};

export type HomeData = { name: string; connections: number; new_this_week: number; recent: Person[] };

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

let token: string | null = null;
let onUnauthorized: (() => void) | null = null;
export const setApiToken = (t: string | null) => { token = t; };
export const setUnauthorizedHandler = (fn: (() => void) | null) => { onUnauthorized = fn; };

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}/api/v1${path}`, {
      method,
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError('Can’t reach Kode Pulse. Check your connection and try again.', 0);
  }
  if (res.ok) return (await res.json()) as T;

  let message = 'Something went wrong. Please try again.';
  try {
    const data = await res.json();
    if (typeof data.detail === 'string') message = data.detail;
    else if (Array.isArray(data.detail) && data.detail[0]?.msg) message = 'Please check your details and try again.';
  } catch {
    // keep the default message
  }
  if (res.status === 401 && token && onUnauthorized) onUnauthorized();
  throw new ApiError(message, res.status);
}

export const api = {
  login: (email: string, password: string) =>
    request<{ token: string; profile: Profile }>('POST', '/auth/login', { email, password }),
  register: (name: string, phone: string, email: string, password: string) =>
    request<{ token: string; profile: Profile }>('POST', '/auth/register', { name, phone, email, password }),
  me: () => request<Profile>('GET', '/me'),
  updateMe: (patch: Partial<Record<keyof Profile, string | boolean | null>>) => request<Profile>('PUT', '/me', patch),
  home: () => request<HomeData>('GET', '/home'),
  network: (q = '') => request<{ count: number; people: Person[] }>('GET', `/network?q=${encodeURIComponent(q)}`),
  card: (id: number | string) => request<PublicCard>('GET', `/cards/${id}`),
  saveCard: (id: number) => request<{ saved: boolean }>('POST', `/network/${id}`),
  removeCard: (id: number) => request<{ saved: boolean }>('DELETE', `/network/${id}`),
};
