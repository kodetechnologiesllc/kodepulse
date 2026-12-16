import { Ionicons } from '@expo/vector-icons';
import { Pressable, Text, View } from 'react-native';

import { Avatar } from '@/components/ui';
import type { Person } from '@/lib/api';
import { subtitle } from '@/lib/format';
import { colors, font } from '@/lib/theme';

export default function PersonRow({ p, onPress }: { p: Person; onPress: () => void }) {
  return (
    <Pressable accessibilityRole="button" accessibilityLabel={`Open ${p.name}`} onPress={onPress}
      style={{ flexDirection: 'row', alignItems: 'center', gap: 14, padding: 14, backgroundColor: colors.surface, borderRadius: 18, borderWidth: 1, borderColor: colors.line }}>
      <Avatar name={p.name} uri={p.avatar_url} size={48} />
      <View style={{ flex: 1 }}>
        <Text numberOfLines={1} style={{ fontFamily: font.semibold, fontSize: 16, color: colors.ink }}>{p.name}</Text>
        {!!subtitle(p.title, p.company) && <Text numberOfLines={1} style={{ fontFamily: font.body, fontSize: 14, color: colors.muted }}>{subtitle(p.title, p.company)}</Text>}
      </View>
      <Ionicons name="chevron-forward" size={20} color={colors.muted} />
    </Pressable>
  );
}
