import { Ionicons } from '@expo/vector-icons';
import { useEffect, useState } from 'react';
import { Pressable, Switch, Text, View } from 'react-native';

import KodeCard3D from '@/components/KodeCard3D';
import { Avatar, Button, ErrorText, Field, Pill, Screen, Wordmark } from '@/components/ui';
import { api, type ShowKey } from '@/lib/api';
import { useAuth } from '@/lib/auth';
import { subtitle } from '@/lib/format';
import { colors, font } from '@/lib/theme';

type Form = Record<'name' | 'title' | 'company' | 'email' | 'phone' | 'website' | 'bio' | 'instagram' | 'facebook' | 'twitter' | 'linkedin', string>;
const KEYS = ['name', 'title', 'company', 'email', 'phone', 'website', 'bio', 'instagram', 'facebook', 'twitter', 'linkedin'] as const;
const SHARE: { key: ShowKey; label: string }[] = [
  { key: 'email', label: 'Email' }, { key: 'phone', label: 'Phone' }, { key: 'website', label: 'Website' }, { key: 'bio', label: 'Bio' },
  { key: 'instagram', label: 'Instagram' }, { key: 'facebook', label: 'Facebook' }, { key: 'twitter', label: 'X / Twitter' }, { key: 'linkedin', label: 'LinkedIn' },
];

export default function ProfileScreen() {
  const { profile, setProfile, signOut } = useAuth();
  const [form, setForm] = useState<Form | null>(null);
  const [show, setShow] = useState<Record<ShowKey, boolean> | null>(null);
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState<string | null>(null);

  useEffect(() => {
    if (!profile) return;
    setForm(Object.fromEntries(KEYS.map((k) => [k, profile[k] ?? ''])) as Form);
    setShow(Object.fromEntries(SHARE.map(({ key }) => [key, profile[`show_${key}`]])) as Record<ShowKey, boolean>);
  }, [profile]);

  if (!profile || !form || !show) return null;
  const set = (k: keyof Form) => (v: string) => { setSaved(null); setForm({ ...form, [k]: v }); };

  async function save() {
    if (!form || !show) return;
    if (!form.name.trim()) return setError('Your name can’t be empty.');
    setBusy(true); setError(null); setSaved(null);
    try {
      const patch: Record<string, string | boolean> = { ...form };
      for (const { key } of SHARE) patch[`show_${key}`] = show[key];
      const updated = await api.updateMe(patch);
      setProfile(updated);
      // The server drops values it can't use (for example a Facebook name that isn't a link). Tell the person.
      const dropped = KEYS.filter((k) => form[k].trim() && !updated[k]);
      if (dropped.length) setError(`Not saved (not valid): ${dropped.join(', ')}. Check for typos, or use a full link or username.`);
      else setSaved('Saved. Your card is up to date.');
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Could not save.');
    } finally {
      setBusy(false);
    }
  }

  const f = (label: string, k: keyof Form, extra: object = {}) => <Field key={k} label={label} value={form[k]} onChangeText={set(k)} {...extra} />;

  return (
    <Screen>
      <Wordmark />
      <Text accessibilityRole="header" style={{ fontFamily: font.display, fontSize: 34, color: colors.ink, letterSpacing: -0.5 }}>Your profile</Text>

      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 16 }}>
        <Avatar name={profile.name} uri={profile.avatar_url} size={80} />
        <View style={{ flex: 1, gap: 4 }}>
          <Text numberOfLines={1} style={{ fontFamily: font.semibold, fontSize: 20, color: colors.ink }}>{profile.name}</Text>
          {!!subtitle(profile.title, profile.company) && <Text numberOfLines={2} style={{ fontFamily: font.body, fontSize: 15, color: colors.muted }}>{subtitle(profile.title, profile.company)}</Text>}
          <Pill text="Live profile" />
        </View>
      </View>

      <View style={{ padding: 16, gap: 14, backgroundColor: colors.surface, borderRadius: 20, borderWidth: 1, borderColor: colors.line }}>
        {f('Name', 'name', { autoCapitalize: 'words' })}
        {f('Job title', 'title', { autoCapitalize: 'words' })}
        {f('Company', 'company', { autoCapitalize: 'words' })}
        {f('Email', 'email', { keyboardType: 'email-address' })}
        {f('Phone', 'phone', { keyboardType: 'phone-pad' })}
        {f('Website', 'website', { keyboardType: 'url', placeholder: 'yourwebsite.com' })}
        {f('Bio', 'bio', { multiline: true, autoCapitalize: 'sentences' })}
        {f('Instagram', 'instagram', { placeholder: 'username' })}
        {f('Facebook', 'facebook', { placeholder: 'username or link' })}
        {f('X / Twitter', 'twitter', { placeholder: 'username' })}
        {f('LinkedIn', 'linkedin', { placeholder: 'username or link' })}
      </View>

      <View style={{ backgroundColor: colors.surface, borderRadius: 16, borderWidth: 1, borderColor: colors.line, overflow: 'hidden' }}>
        <Pressable accessibilityRole="button" accessibilityState={{ expanded: open }} onPress={() => setOpen(!open)}
          style={{ flexDirection: 'row', alignItems: 'center', gap: 14, height: 62, paddingHorizontal: 18 }}>
          <Ionicons name="lock-closed-outline" size={24} color={colors.ink} />
          <Text style={{ flex: 1, fontFamily: font.medium, fontSize: 17, color: colors.ink }}>Control what you share</Text>
          <Ionicons name={open ? 'chevron-down' : 'chevron-forward'} size={20} color={colors.muted} />
        </Pressable>
        {open && (
          <View style={{ paddingHorizontal: 18, paddingBottom: 8 }}>
            <Text style={{ fontFamily: font.body, fontSize: 14, color: colors.muted, marginBottom: 6 }}>Your name, title and company are always visible. Choose what else people see.</Text>
            {SHARE.map(({ key, label }) => (
              <View key={key} style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', height: 46 }}>
                <Text style={{ fontFamily: font.body, fontSize: 16, color: colors.ink }}>{label}</Text>
                <Switch accessibilityLabel={`Show ${label}`} value={show[key]} onValueChange={(v) => { setSaved(null); setShow({ ...show, [key]: v }); }} trackColor={{ true: colors.blue }} />
              </View>
            ))}
          </View>
        )}
      </View>

      <ErrorText>{error}</ErrorText>
      {saved && <Text accessibilityRole="alert" style={{ color: colors.ok, fontFamily: font.medium, fontSize: 15 }}>{saved}</Text>}
      <Button label="Save changes" variant="blue" onPress={save} loading={busy} />
      <Button label="Log out" variant="outline" onPress={() => void signOut()} />
    </Screen>
  );
}
