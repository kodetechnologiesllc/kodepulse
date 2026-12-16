import { LinearGradient } from 'expo-linear-gradient';
import { type ReactNode } from 'react';
import {
  ActivityIndicator, Image, Pressable, RefreshControl, ScrollView, StyleSheet, Text, TextInput,
  View, type StyleProp, type TextInputProps, type ViewStyle,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { initials } from '@/lib/format';
import { colors, font, TAB_BAR_HEIGHT } from '@/lib/theme';

/** Page background plus safe-area padding. Set tabs to leave room for the floating tab bar. */
export function Screen({
  children, tabs = true, scroll = true, onRefresh, refreshing = false, style,
}: {
  children: ReactNode; tabs?: boolean; scroll?: boolean; onRefresh?: () => void; refreshing?: boolean;
  style?: StyleProp<ViewStyle>;
}) {
  const insets = useSafeAreaInsets();
  const pad = {
    paddingTop: insets.top + 12,
    paddingBottom: (tabs ? TAB_BAR_HEIGHT : 0) + insets.bottom + 24,
  };
  return (
    <LinearGradient colors={[colors.bgTop, colors.bg]} style={styles.fill}>
      {scroll ? (
        <ScrollView
          style={styles.fill}
          contentContainerStyle={[styles.content, pad, style]}
          keyboardShouldPersistTaps="handled"
          showsVerticalScrollIndicator={false}
          refreshControl={onRefresh ? <RefreshControl refreshing={refreshing} onRefresh={onRefresh} /> : undefined}>
          {children}
        </ScrollView>
      ) : (
        <View style={[styles.fill, styles.content, pad, style]}>{children}</View>
      )}
    </LinearGradient>
  );
}

/** "K O D E  P U L S E" wordmark. */
export function Wordmark({ size = 15, align = 'center' }: { size?: number; align?: 'center' | 'left' }) {
  return (
    <Text
      accessibilityRole="header"
      style={{
        fontFamily: font.wordmark, fontSize: size, letterSpacing: size * 0.5, color: colors.ink,
        textAlign: align, marginRight: align === 'center' ? -size * 0.5 : 0,
      }}>
      KODE PULSE
    </Text>
  );
}

export function Button({
  label, onPress, variant = 'black', loading, disabled, icon,
}: {
  label: string; onPress: () => void; variant?: 'black' | 'blue' | 'outline'; loading?: boolean; disabled?: boolean;
  icon?: ReactNode;
}) {
  const bg = variant === 'black' ? colors.black : variant === 'blue' ? colors.blue : colors.surface;
  const fg = variant === 'outline' ? colors.ink : '#fff';
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      disabled={disabled || loading}
      onPress={onPress}
      style={({ pressed }) => [
        styles.button,
        { backgroundColor: bg, opacity: disabled ? 0.45 : pressed ? 0.85 : 1 },
        variant === 'outline' && { borderWidth: 1, borderColor: colors.line },
      ]}>
      {loading ? <ActivityIndicator color={fg} /> : (
        <View style={styles.buttonRow}>
          {icon}
          <Text style={[styles.buttonText, { color: fg }]}>{label}</Text>
        </View>
      )}
    </Pressable>
  );
}

export function Avatar({ name, uri, size = 48 }: { name: string; uri?: string | null; size?: number }) {
  if (uri) return <Image source={{ uri }} accessibilityLabel={name} style={{ width: size, height: size, borderRadius: size / 2 }} />;
  return (
    <LinearGradient colors={['#2B2B31', '#111113']} style={{ width: size, height: size, borderRadius: size / 2, alignItems: 'center', justifyContent: 'center' }}>
      <Text style={{ color: '#fff', fontFamily: font.medium, fontSize: size * 0.36 }}>{initials(name)}</Text>
    </LinearGradient>
  );
}

export function Field({ label, ...props }: { label: string } & TextInputProps) {
  return (
    <View style={{ gap: 6 }}>
      <Text style={styles.label}>{label}</Text>
      <TextInput
        accessibilityLabel={label}
        placeholderTextColor="#A3A8B6"
        autoCapitalize="none"
        autoCorrect={false}
        {...props}
        style={[styles.input, props.multiline && { height: 96, paddingTop: 12, textAlignVertical: 'top' }, props.style]}
      />
    </View>
  );
}

export function Pill({ text, tone = 'blue' }: { text: string; tone?: 'blue' | 'dark' }) {
  return (
    <View style={[styles.pill, tone === 'dark' && { backgroundColor: colors.black }]}>
      <View style={[styles.pillDot, tone === 'dark' && { backgroundColor: colors.blue }]} />
      <Text style={[styles.pillText, tone === 'dark' && { color: '#fff' }]}>{text}</Text>
    </View>
  );
}

export function ErrorText({ children }: { children?: string | null }) {
  if (!children) return null;
  return <Text accessibilityRole="alert" style={styles.error}>{children}</Text>;
}

export const H1 = ({ children }: { children: ReactNode }) => <Text accessibilityRole="header" style={styles.h1}>{children}</Text>;

const styles = StyleSheet.create({
  fill: { flex: 1 },
  content: { paddingHorizontal: 20, gap: 20, width: '100%', maxWidth: 560, alignSelf: 'center' },
  button: { height: 54, borderRadius: 16, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 16 },
  buttonRow: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  buttonText: { fontFamily: font.medium, fontSize: 16 },
  label: { fontFamily: font.medium, fontSize: 13, color: colors.muted },
  input: {
    height: 48, borderRadius: 12, borderWidth: 1, borderColor: colors.line, backgroundColor: colors.surface,
    paddingHorizontal: 14, fontFamily: font.body, fontSize: 16, color: colors.ink,
  },
  pill: { flexDirection: 'row', alignItems: 'center', gap: 8, backgroundColor: colors.bluePale, paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999, alignSelf: 'flex-start' },
  pillDot: { width: 8, height: 8, borderRadius: 4, backgroundColor: colors.blue },
  pillText: { fontFamily: font.medium, fontSize: 14, color: colors.blue },
  error: { color: colors.danger, fontFamily: font.medium, fontSize: 14 },
  h1: { fontFamily: font.display, fontSize: 32, color: colors.ink, letterSpacing: -0.5 },
});
