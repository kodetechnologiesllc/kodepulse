import { useFocusEffect, useRouter } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { Text, View } from 'react-native';

import PersonRow from '@/components/PersonRow';
import { Button, Field, Screen, Wordmark } from '@/components/ui';
import { api, type Person } from '@/lib/api';
import { colors, font } from '@/lib/theme';

export default function Network() {
  const router = useRouter();
  const [q, setQ] = useState('');
  const [people, setPeople] = useState<Person[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async (query: string) => {
    try { setError(null); setPeople((await api.network(query)).people); }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not load your network.'); }
  }, []);

  useFocusEffect(useCallback(() => { void load(q); /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [load]));
  useEffect(() => { const t = setTimeout(() => void load(q), 250); return () => clearTimeout(t); }, [q, load]);

  return (
    <Screen>
      <Wordmark />
      <Text accessibilityRole="header" style={{ fontFamily: font.display, fontSize: 34, color: colors.ink, letterSpacing: -0.5 }}>Network</Text>
      <Field label="Search" placeholder="Name, title or company" value={q} onChangeText={setQ} />
      {error && <Text accessibilityRole="alert" style={{ color: colors.danger, fontFamily: font.medium }}>{error}</Text>}
      <View style={{ gap: 10 }}>
        {people?.map((p) => <PersonRow key={p.id} p={p} onPress={() => router.push(`/person/${p.id}`)} />)}
        {people && people.length === 0 && !error && (
          <View style={{ gap: 12 }}>
            <Text style={{ fontFamily: font.body, fontSize: 16, color: colors.muted }}>
              {q ? 'No one matches that search.' : 'Your Pulse Wallet is empty. Scan a QR code to save your first contact.'}
            </Text>
            {!q && <Button label="Scan a QR code" onPress={() => router.push('/scan')} />}
          </View>
        )}
      </View>
    </Screen>
  );
}
