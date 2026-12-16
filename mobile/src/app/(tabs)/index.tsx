import { Ionicons, MaterialCommunityIcons } from '@expo/vector-icons';
import { LinearGradient } from 'expo-linear-gradient';
import { useFocusEffect, useRouter } from 'expo-router';
import { useCallback, useState } from 'react';
import { Pressable, Text, View, useWindowDimensions } from 'react-native';

import KodeCard3D from '@/components/KodeCard3D';
import PersonRow from '@/components/PersonRow';
import { Avatar, Screen, Wordmark } from '@/components/ui';
import { api, type HomeData } from '@/lib/api';
import { useAuth } from '@/lib/auth';
import { firstName, greeting, shareLink, subtitle } from '@/lib/format';
import { colors, font } from '@/lib/theme';

function Action({ icon, label, onPress }: { icon: React.ReactNode; label: string; onPress: () => void }) {
  return (
    <Pressable accessibilityRole="button" accessibilityLabel={label} onPress={onPress}
      style={{ flex: 1, alignItems: 'center', gap: 8, paddingVertical: 16, backgroundColor: colors.surface, borderRadius: 18, borderWidth: 1, borderColor: colors.line }}>
      {icon}
      <Text style={{ fontFamily: font.medium, fontSize: 14, color: colors.ink }}>{label}</Text>
    </Pressable>
  );
}

export default function Home() {
  const router = useRouter();
  const { profile } = useAuth();
  const { width } = useWindowDimensions();
  const [data, setData] = useState<HomeData | null>(null);
  const [refreshing, setRefreshing] = useState(false);
  const cardW = Math.min(width - 90, 300);

  const load = useCallback(async () => {
    try { setData(await api.home()); } catch { /* keep what we have */ }
  }, []);
  useFocusEffect(useCallback(() => { void load(); }, [load]));

  if (!profile) return null;
  const icon = (n: keyof typeof Ionicons.glyphMap) => <Ionicons name={n} size={26} color={colors.ink} />;

  return (
    <Screen refreshing={refreshing} onRefresh={async () => { setRefreshing(true); await load(); setRefreshing(false); }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }}>
        <Wordmark align="left" size={14} />
        <Pressable accessibilityRole="button" accessibilityLabel="Profile" onPress={() => router.push('/profile')}>
          <Avatar name={profile.name} uri={profile.avatar_url} size={44} />
        </Pressable>
      </View>

      <View style={{ gap: 4 }}>
        <Text accessibilityRole="header" style={{ fontFamily: font.semibold, fontSize: 28, color: colors.ink, letterSpacing: -0.5 }}>
          {greeting()}, {firstName(profile.name)}
        </Text>
        <Text style={{ fontFamily: font.body, fontSize: 16, color: colors.muted }}>Your network at a glance</Text>
      </View>

      <View style={{ alignItems: 'center', height: cardW / 1.586 + 120 }}>
        <View style={{ position: 'absolute', bottom: 34, width: cardW * 0.9, height: 62 }}>
          <LinearGradient colors={['#E4E6EE', '#C9CDD8']} style={{ position: 'absolute', bottom: 0, width: '100%', height: 44, borderRadius: 999, boxShadow: '0px 16px 24px rgba(17,17,20,0.14)' }} />
          <LinearGradient colors={['#F6F7FA', '#E1E4EC']} style={{ position: 'absolute', bottom: 14, width: '100%', height: 44, borderRadius: 999, borderWidth: 1, borderColor: '#fff' }} />
        </View>
        <KodeCard3D name={profile.name} title={profile.title} company={profile.company} width={cardW} orbit />
        <Text style={{ position: 'absolute', bottom: 0, fontFamily: font.medium, fontSize: 16, color: colors.ink }}>My digital card</Text>
      </View>

      <View style={{ flexDirection: 'row', gap: 10 }}>
        <Action label="Share" icon={icon('share-outline')} onPress={() => shareLink(profile.share_url, `${profile.name}'s Kode Pulse card`)} />
        <Action label="Tap" icon={<MaterialCommunityIcons name="contactless-payment" size={26} color={colors.ink} />} onPress={() => router.push('/connect')} />
        <Action label="Scan" icon={icon('scan-outline')} onPress={() => router.push('/scan')} />
        <Action label="Add" icon={icon('add')} onPress={() => router.push('/scan')} />
      </View>

      <View style={{ flexDirection: 'row', gap: 12 }}>
        {[['Connections', data?.connections], ['New this week', data?.new_this_week]].map(([label, v]) => (
          <View key={label as string} style={{ flex: 1, padding: 16, backgroundColor: colors.surface, borderRadius: 18, borderWidth: 1, borderColor: colors.line, gap: 6 }}>
            <Text style={{ fontFamily: font.body, fontSize: 14, color: colors.muted }}>{label}</Text>
            <Text style={{ fontFamily: font.semibold, fontSize: 34, color: colors.ink }}>{v ?? '–'}</Text>
          </View>
        ))}
      </View>

      <View style={{ gap: 12 }}>
        <Text accessibilityRole="header" style={{ fontFamily: font.semibold, fontSize: 20, color: colors.ink }}>Recent connections</Text>
        {data && data.recent.length === 0 && (
          <Text style={{ fontFamily: font.body, fontSize: 15, color: colors.muted }}>
            No connections yet. Share your card or scan someone’s QR code to add your first one.
          </Text>
        )}
        {data?.recent.map((p) => <PersonRow key={p.id} p={p} onPress={() => router.push(`/person/${p.id}`)} />)}
      </View>
    </Screen>
  );
}
