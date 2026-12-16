import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import { useState } from 'react';
import { Pressable, Text, View, useWindowDimensions } from 'react-native';

import KodeCard3D, { type CardFace } from '@/components/KodeCard3D';
import { Button, Pill, Screen, Wordmark } from '@/components/ui';
import { useAuth } from '@/lib/auth';
import { shareLink, subtitle } from '@/lib/format';
import { colors, font } from '@/lib/theme';

export default function MyCard() {
  const router = useRouter();
  const { profile } = useAuth();
  const { width } = useWindowDimensions();
  const [face, setFace] = useState<CardFace>('front');
  const [note, setNote] = useState<string | null>(null);
  if (!profile) return null;
  const cardW = Math.min(width - 70, 340);

  return (
    <Screen>
      <Wordmark />
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
        <Text accessibilityRole="header" style={{ fontFamily: font.display, fontSize: 34, color: colors.ink, letterSpacing: -0.5 }}>My card</Text>
        <Pill text="Live" />
      </View>

      <View style={{ alignItems: 'center' }}>
        <KodeCard3D name={profile.name} title={profile.title} company={profile.company} width={cardW} face={face} onFaceChange={setFace} />
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, marginTop: 4 }}>
          <Ionicons name="sync-outline" size={20} color={colors.muted} />
          <Text style={{ fontFamily: font.body, fontSize: 16, color: colors.muted }}>Swipe to rotate</Text>
        </View>
      </View>

      <View accessibilityRole="tablist" style={{ flexDirection: 'row', alignSelf: 'center', padding: 4, borderRadius: 999, borderWidth: 1, borderColor: colors.line, backgroundColor: colors.surface, width: 260 }}>
        {(['front', 'back'] as const).map((f) => (
          <Pressable key={f} accessibilityRole="tab" accessibilityState={{ selected: face === f }} onPress={() => setFace(f)}
            style={{ flex: 1, height: 40, borderRadius: 999, alignItems: 'center', justifyContent: 'center', backgroundColor: face === f ? colors.blue : 'transparent' }}>
            <Text style={{ fontFamily: font.medium, fontSize: 16, color: face === f ? '#fff' : colors.ink }}>{f === 'front' ? 'Front' : 'Back'}</Text>
          </Pressable>
        ))}
      </View>

      <View style={{ gap: 4 }}>
        <Text style={{ fontFamily: font.display, fontSize: 28, color: colors.ink }}>{profile.name}</Text>
        {!!subtitle(profile.title, profile.company) && <Text style={{ fontFamily: font.body, fontSize: 17, color: colors.muted }}>{subtitle(profile.title, profile.company)}</Text>}
      </View>

      <View style={{ gap: 10 }}>
        <Button label="Share my card" onPress={async () => { const r = await shareLink(profile.share_url, `${profile.name}'s Kode Pulse card`); setNote(r === 'copied' ? 'Link copied.' : null); }} />
        {note && <Text accessibilityRole="alert" style={{ textAlign: 'center', fontFamily: font.medium, color: colors.ok }}>{note}</Text>}
        <View style={{ flexDirection: 'row', gap: 10 }}>
          <View style={{ flex: 1 }}><Button variant="outline" label="Edit profile" onPress={() => router.push('/profile')} /></View>
          <View style={{ flex: 1 }}><Button variant="outline" label="QR code" icon={<Ionicons name="qr-code-outline" size={20} color={colors.ink} />} onPress={() => router.push('/qr')} /></View>
        </View>
      </View>
    </Screen>
  );
}
