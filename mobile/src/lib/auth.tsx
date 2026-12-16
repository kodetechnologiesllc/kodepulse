import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';

import { api, setApiToken, setUnauthorizedHandler, type Profile } from '@/lib/api';
import { loadToken, saveToken } from '@/lib/storage';

type AuthState = {
  status: 'loading' | 'signedOut' | 'signedIn';
  profile: Profile | null;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (name: string, phone: string, email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
  setProfile: (p: Profile) => void;
};

const Ctx = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<AuthState['status']>('loading');
  const [profile, setProfile] = useState<Profile | null>(null);

  const finish = useCallback(async (token: string, p: Profile) => {
    setApiToken(token);
    await saveToken(token);
    setProfile(p);
    setStatus('signedIn');
  }, []);

  const signOut = useCallback(async () => {
    setApiToken(null);
    await saveToken(null);
    setProfile(null);
    setStatus('signedOut');
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(() => { void signOut(); });
    (async () => {
      const saved = await loadToken();
      if (!saved) return setStatus('signedOut');
      setApiToken(saved);
      try {
        setProfile(await api.me());
        setStatus('signedIn');
      } catch {
        // An expired token or a server hiccup: send them to log in rather than a blank screen.
        setApiToken(null);
        setStatus('signedOut');
      }
    })();
    return () => setUnauthorizedHandler(null);
  }, [signOut]);

  const value = useMemo<AuthState>(() => ({
    status, profile, setProfile, signOut,
    signIn: async (email, password) => {
      const r = await api.login(email.trim(), password);
      await finish(r.token, r.profile);
    },
    signUp: async (name, phone, email, password) => {
      const r = await api.register(name.trim(), phone.trim(), email.trim(), password);
      await finish(r.token, r.profile);
    },
  }), [status, profile, signOut, finish]);

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useAuth(): AuthState {
  const v = useContext(Ctx);
  if (!v) throw new Error('useAuth must be used inside AuthProvider');
  return v;
}
