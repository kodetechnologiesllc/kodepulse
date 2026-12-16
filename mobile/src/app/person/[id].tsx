import { Ionicons } from '@expo/vector-icons';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useEffect, useState } from 'react';
import { Linking, Pressable, Text, View } from 'react-native';

import { Avatar, Button, ErrorText, Screen } from '@/components/ui';
import { api, type PublicCard } from '@/lib/api';
import { subtitle } from '@/lib/format';
import { colors, font } from '@/lib/theme';

export default function Person() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const [card, setCard] = useState<PublicCard | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => { api.card(id).then(setCard).catch((e) => setError(e instanceof Error ? e.message : 'Could not load this card.')); }, [id]);

  async function toggle() {
    if (!card) return;
    setBusy(true);
    try {
      if (card.saved) await api.removeCard(card.id); else await api.saveCard(card.id);
      setCard({ ...card, saved: !card.saved });
    } catch (e) { setError(e instanceof Error ? e.message : 'Something went wrong.'); }
    finally { setBusy(false); }
  }

  const social = (base: string, v: string | null) => (v ? (/^https?:/.test(v) ? v : base + v.replace(/^@/, '')) : null);
  type Row = { icon: keyof typeof Ionicons.glyphMap; label: string; href: string | null };
  const all: Row[] = card ? [
    { icon: 'mail-outline', label: card.email ?? '', href: card.email ? `mailto:${card.email}` : null },
    { icon: 'call-outline', label: card.phone ?? '', href: card.phone ? `tel:${card.phone}` : null },
    { icon: 'globe-outline', label: card.website ?? '', href: card.website },
    { icon: 'logo-instagram', label: card.instagram ?? '', href: social('https://instagram.com/', card.instagram) },
    { icon: 'logo-facebook', label: card.facebook ?? '', href: social('https://facebook.com/', card.facebook) },
    { icon: 'logo-twitter', label: card.twitter ?? '', href: social('https://x.com/', card.twitter) },
    { icon: 'logo-linkedin', label: card.linkedin ?? '', href: social('https://linkedin.com/in/', card.linkedin) },
  ] : [];
  const rows = all.filter((r) => r.href);

  return (
    <Screen tabs={false}>
      <Pressable accessibilityRole="button" accessibilityLabel="Back" onPress={() => (router.canGoBack() ? router.back() : router.replace('/'))} style={{ flexDirection: 'row', alignItems: 'center', gap: 4 }}>
        <Ionicons name="chevron-back" size={24} color={colors.blue} />
        <Text style={{ fontFamily: font.medium, fontSize: 17, color: colors.blue }}>Back</Text>
      </Pressable>
      <ErrorText>{error}</ErrorText>
      {card && (
        <>
          <View style={{ alignItems: 'center', gap: 8, paddingVertical: 8 }}>
            <Avatar name={card.name} uri={card.avatar_url} size={96} />
            <Text style={{ fontFamily: font.display, fontSize: 28, color: colors.ink, textAlign: 'center' }}>{card.name}</Text>
            {!!subtitle(card.title, card.company) && <Text style={{ fontFamily: font.body, fontSize: 17, color: colors.muted, textAlign: 'center' }}>{subtitle(card.title, card.company)}</Text>}
          </View>
          {!!card.bio && <Text style={{ fontFamily: font.body, fontSize: 16, color: colors.ink, lineHeight: 23 }}>{card.bio}</Text>}
          <View style={{ gap: 10 }}>
            {rows.map((r) => (
              <Pressable key={r.icon} accessibilityRole="link" accessibilityLabel={r.label} onPress={() => r.href && Linking.openURL(r.href)}
                style={{ flexDirection: 'row', alignItems: 'center', gap: 14, padding: 16, backgroundColor: colors.surface, borderRadius: 16, borderWidth: 1, borderColor: colors.line }}>
                <Ionicons name={r.icon} size={22} color={colors.blue} />
                <Text numberOfLines={1} style={{ flex: 1, fontFamily: font.medium, fontSize: 16, color: colors.ink }}>{r.label}</Text>
              </Pressable>
            ))}
          </View>
          {!card.is_own && <Button label={card.saved ? 'Remove from my network' : 'Save to my network'} variant={card.saved ? 'outline' : 'blue'} onPress={toggle} loading={busy} />}
        </>
      )}
    </Screen>
  );
}
