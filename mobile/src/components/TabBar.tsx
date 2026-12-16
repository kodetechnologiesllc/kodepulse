import { MaterialCommunityIcons, Ionicons } from '@expo/vector-icons';
import { type TabTriggerSlotProps } from 'expo-router/ui';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { colors, font } from '@/lib/theme';

type IconName = keyof typeof Ionicons.glyphMap;

type ItemProps = TabTriggerSlotProps & { label: string; icon: IconName; iconActive: IconName };

export function Item({ label, icon, iconActive, isFocused, ...rest }: ItemProps) {
  const tint = isFocused ? colors.blue : colors.muted;
  return (
    <Pressable {...(rest as object)} accessibilityRole="tab" accessibilityLabel={label} accessibilityState={{ selected: !!isFocused }} style={styles.item}>
      <Ionicons name={isFocused ? iconActive : icon} size={24} color={tint} />
      <Text style={[styles.label, { color: tint, fontFamily: isFocused ? font.semibold : font.medium }]}>{label}</Text>
    </Pressable>
  );
}

export function Connect({ isFocused, ...rest }: TabTriggerSlotProps) {
  return (
    <Pressable {...(rest as object)} accessibilityRole="tab" accessibilityLabel="Connect" accessibilityState={{ selected: !!isFocused }} style={styles.item}>
      <View style={styles.connectCircle}>
        <MaterialCommunityIcons name="contactless-payment" size={30} color="#fff" />
      </View>
      <Text style={[styles.label, { color: isFocused ? colors.blue : colors.muted, fontFamily: isFocused ? font.semibold : font.medium, marginTop: 4 }]}>Connect</Text>
    </Pressable>
  );
}

export function useBarStyle() {
  const insets = useSafeAreaInsets();
  return StyleSheet.flatten([styles.bar, { paddingBottom: Math.max(insets.bottom, 10) }]);
}

const styles = StyleSheet.create({
  bar: {
    position: 'absolute', left: 0, right: 0, bottom: 0, flexDirection: 'row', alignItems: 'flex-end',
    backgroundColor: 'rgba(255,255,255,0.96)', borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: colors.line,
    paddingTop: 8, paddingHorizontal: 6,
  },
  item: { flex: 1, alignItems: 'center', gap: 3, paddingVertical: 6 },
  label: { fontSize: 11 },
  connectCircle: {
    width: 62, height: 62, borderRadius: 31, backgroundColor: colors.blue, alignItems: 'center', justifyContent: 'center',
    marginTop: -30, shadowColor: colors.blue, shadowOpacity: 0.4, shadowRadius: 14, shadowOffset: { width: 0, height: 6 }, elevation: 8,
    borderWidth: 4, borderColor: '#fff',
  },
});
