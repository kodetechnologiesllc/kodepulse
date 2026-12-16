import { Ionicons } from '@expo/vector-icons';
import { CameraView, useCameraPermissions } from 'expo-camera';
import { useRouter } from 'expo-router';
import { useRef, useState } from 'react';
import { Platform, Pressable, Text, View } from 'react-native';

import { Button, ErrorText, Field, Screen } from '@/components/ui';
import { colors, font } from '@/lib/theme';

/** Pulls the card number out of a Kode Pulse link such as https://www.usekodepulse.com/p/12 */
export const parseCardId = (text: string) => text.match(/\/p\/(\d+)(?:[/?#]|$)/)?.[1] ?? null;

export default function Scan() {
  const router = useRouter();
  const [perm, ask] = useCameraPermissions();
  const [link, setLink] = useState('');
  const [error, setError] = useState<string | null>(null);
  const handled = useRef(false);

  const open = (text: string) => {
    const id = parseCardId(text);
    if (!id) return setError('That doesn’t look like a Kode Pulse card link.');
    handled.current = true;
    router.replace(`/person/${id}`);
  };

  const showCamera = Platform.OS !== 'web' && perm?.granted;

  return (
    <Screen tabs={false}>
      <Pressable accessibilityRole="button" accessibilityLabel="Close" onPress={() => (router.canGoBack() ? router.back() : router.replace('/'))} style={{ alignSelf: 'flex-end', padding: 6 }}>
        <Ionicons name="close" size={28} color={colors.ink} />
      </Pressable>
      <Text accessibilityRole="header" style={{ fontFamily: font.display, fontSize: 30, color: colors.ink }}>Scan a card</Text>

      {showCamera ? (
        <View style={{ height: 320, borderRadius: 24, overflow: 'hidden', backgroundColor: '#000' }}>
          <CameraView style={{ flex: 1 }} facing="back" barcodeScannerSettings={{ barcodeTypes: ['qr'] }}
            onBarcodeScanned={({ data }) => { if (!handled.current) open(data); }} />
        </View>
      ) : Platform.OS !== 'web' ? (
        <View style={{ gap: 12 }}>
          <Text style={{ fontFamily: font.body, fontSize: 16, color: colors.muted }}>Allow camera access to scan someone’s QR code.</Text>
          <Button label="Allow camera" variant="blue" onPress={() => void ask()} />
        </View>
      ) : null}

      <View style={{ gap: 12 }}>
        <Text style={{ fontFamily: font.medium, fontSize: 16, color: colors.ink }}>Or paste a card link</Text>
        <Field label="Card link" placeholder="https://www.usekodepulse.com/p/12" value={link} onChangeText={(t) => { setLink(t); setError(null); }} keyboardType="url" onSubmitEditing={() => open(link)} />
        <ErrorText>{error}</ErrorText>
        <Button label="Open card" onPress={() => open(link)} />
      </View>
    </Screen>
  );
}
