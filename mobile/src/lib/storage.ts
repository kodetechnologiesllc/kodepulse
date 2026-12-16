import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';

// Phones keep the login token in the secure keychain. The browser has no keychain, so it uses localStorage.
const KEY = 'kodepulse_token';

export async function loadToken(): Promise<string | null> {
  try {
    if (Platform.OS === 'web') return window.localStorage.getItem(KEY);
    return await SecureStore.getItemAsync(KEY);
  } catch {
    return null;
  }
}

export async function saveToken(token: string | null): Promise<void> {
  try {
    if (Platform.OS === 'web') {
      if (token) window.localStorage.setItem(KEY, token);
      else window.localStorage.removeItem(KEY);
      return;
    }
    if (token) await SecureStore.setItemAsync(KEY, token);
    else await SecureStore.deleteItemAsync(KEY);
  } catch {
    // If storage is blocked the person simply has to log in again next time.
  }
}
