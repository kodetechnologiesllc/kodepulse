import { Ionicons, MaterialCommunityIcons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import { useEffect } from 'react';
import { Pressable, Text, View, useWindowDimensions } from 'react-native';
import Animated, { Easing, useAnimatedStyle, useSharedValue, withDelay, withRepeat, withTiming } from 'react-native-reanimated';

import KodeCard3D from '@/components/KodeCard3D';
import { Screen, Wordmark } from '@/components/ui';
import { useAuth } from '@/lib/auth';
import { shareLink } from '@/lib/format';
import { colors, font } from '@/lib/theme';

function Ring({ delay, size }: { delay: number; size: number }) {
  const t = useSharedValue(0);
  useEffect(() => { t.value = withDelay(delay, withRepeat(withTiming(1, { duration: 3000, easing: Easing.out(Easing.quad) }), -1, false)); }, [delay, t]);
  const style = useAnimatedStyle(() => ({ opacity: 0.55 * (1 - t.value), transform: [{ scaleX: 0.35 + t.value * 0.65 }, { scaleY: (0.35 + t.value * 0.65) * 0.32 }] }));
  return <Animated.View pointerEvents="none" style={[{ position: 'absolute', width: size, height: size, borderRadius: size / 2, borderWidth: 2, borderColor: colors.blue, backgroundColor: 'rgba(28,59,255,0.06)' }, style]} />;
}

function Row({ icon, label, onPress }: { icon: React.ReactNode; label: string; onPress: () => void }) {
  return (
    <Pressable accessibilityRole="button" accessibilityLabel={label} onPress={onPress}
      style={{ flexDirection: 'row', alignItems: 'center', gap: 16, height: 62, paddingHorizontal: 18, backgroundColor: colors.surface, borderRadius: 16, borderWidth: 1, borderColor: colors.line }}>
      {icon}
      <Text style={{ flex: 1, fontFamily: font.medium, fontSize: 17, color: colors.ink }}>{label}</Text>
      <Ionicons name="chevron-forward" size={20} color={colors.muted} />
    </Pressable>
  );
}

export default function Connect() {
  const router = useRouter();
  const { profile } = useAuth();
  const { width } = useWindowDimensions();
  if (!profile) return null;
  const cardW = Math.min(width - 130, 250);
  const i = (n: keyof typeof Ionicons.glyphMap) => <Ionicons name={n} size={24} color={colors.ink} />;

  return (
    <Screen>
      <Wordmark />
      <View style={{ alignItems: 'center', gap: 2 }}>
        <Text accessibilityRole="header" style={{ fontFamily: font.display, fontSize: 40, color: colors.ink, letterSpacing: -0.5 }}>Connect</Text>
        <Text style={{ fontFamily: font.body, fontSize: 18, color: colors.muted }}>Make a connection</Text>
      </View>

      <View style={{ alignItems: 'center', height: cardW / 1.586 + 110, justifyContent: 'flex-start' }}>
        <View pointerEvents="none" style={{ position: 'absolute', top: cardW / 1.586 + 10, alignItems: 'center', justifyContent: 'center', width: cardW * 1.1, height: 130 }}>
          <Ring delay={0} size={cardW * 1.1} />
          <Ring delay={1000} size={cardW * 1.1} />
          <Ring delay={2000} size={cardW * 1.1} />
        </View>
        <KodeCard3D name={profile.name} title={profile.title} company={profile.company} width={cardW} interactive={false} tiltX={14} tiltZ={-6} />
      </View>

      <View style={{ alignItems: 'center', gap: 6 }}>
        <MaterialCommunityIcons name="contactless-payment" size={34} color={colors.blue} />
        <Text style={{ fontFamily: font.display, fontSize: 28, color: colors.ink }}>Ready to connect</Text>
        <Text style={{ fontFamily: font.body, fontSize: 16, color: colors.muted, textAlign: 'center' }}>
          Share your card with a link or QR code. Tap-to-share with a physical KODE card is coming soon.
        </Text>
      </View>

      <View style={{ gap: 10 }}>
        <Row label="Share link" icon={i('link-outline')} onPress={() => shareLink(profile.share_url, `${profile.name}'s Kode Pulse card`)} />
        <Row label="Show QR code" icon={i('qr-code-outline')} onPress={() => router.push('/qr')} />
        <Row label="Scan QR code" icon={i('scan-outline')} onPress={() => router.push('/scan')} />
      </View>
    </Screen>
  );
}
