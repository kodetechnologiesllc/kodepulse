import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import { Pressable, Text, View } from 'react-native';
import QRCode from 'react-native-qrcode-svg';

import { Button, Screen } from '@/components/ui';
import { useAuth } from '@/lib/auth';
import { shareLink } from '@/lib/format';
import { colors, font } from '@/lib/theme';

export default function QR() {
  const router = useRouter();
  const { profile } = useAuth();
  if (!profile) return null;
  return (
    <Screen tabs={false}>
      <Pressable accessibilityRole="button" accessibilityLabel="Close" onPress={() => (router.canGoBack() ? router.back() : router.replace('/'))} style={{ alignSelf: 'flex-end', padding: 6 }}>
        <Ionicons name="close" size={28} color={colors.ink} />
      </Pressable>
      <View style={{ alignItems: 'center', gap: 20 }}>
        <Text style={{ fontFamily: font.display, fontSize: 28, color: colors.ink }}>{profile.name}</Text>
        <View style={{ padding: 24, backgroundColor: '#fff', borderRadius: 24, borderWidth: 1, borderColor: colors.line }}>
          <QRCode value={profile.share_url} size={240} />
        </View>
        <Text style={{ fontFamily: font.body, fontSize: 15, color: colors.muted, textAlign: 'center' }}>Point a phone camera here to open your card.</Text>
      </View>
      <Button label="Share link" onPress={() => shareLink(profile.share_url, `${profile.name}'s Kode Pulse card`)} />
    </Screen>
  );
}
