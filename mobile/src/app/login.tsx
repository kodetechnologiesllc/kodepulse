import { useState } from 'react';
import { KeyboardAvoidingView, Platform, Pressable, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import KodeCard3D from '@/components/KodeCard3D';
import { Button, ErrorText, Field, Screen, Wordmark } from '@/components/ui';
import { useAuth } from '@/lib/auth';
import { colors, font } from '@/lib/theme';

export default function Login() {
  const { signIn, signUp } = useAuth();
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  useSafeAreaInsets();

  async function submit() {
    setError(null);
    if (!email.trim() || !password || (mode === 'register' && (!name.trim() || !phone.trim()))) {
      return setError('Please fill in every field.');
    }
    setBusy(true);
    try {
      if (mode === 'login') await signIn(email, password);
      else await signUp(name, phone, email, password);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Something went wrong.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <Screen tabs={false}>
        <Wordmark />
        <View style={{ alignItems: 'center' }}>
          <KodeCard3D name="Kode Pulse" width={260} interactive={false} />
        </View>
        <View style={{ gap: 4 }}>
          <Text style={{ fontFamily: font.display, fontSize: 28, color: colors.ink }}>
            {mode === 'login' ? 'Welcome back' : 'Create your card'}
          </Text>
          <Text style={{ fontFamily: font.body, fontSize: 15, color: colors.muted }}>
            {mode === 'login' ? 'Log in to your Kode Pulse card and network.' : 'It takes less than a minute.'}
          </Text>
        </View>
        <View style={{ gap: 14 }}>
          {mode === 'register' && (
            <>
              <Field label="Full name" value={name} onChangeText={setName} autoCapitalize="words" autoComplete="name" />
              <Field label="Phone" value={phone} onChangeText={setPhone} keyboardType="phone-pad" autoComplete="tel" />
            </>
          )}
          <Field label="Email" value={email} onChangeText={setEmail} keyboardType="email-address" autoComplete="email" />
          <Field label="Password" value={password} onChangeText={setPassword} secureTextEntry autoComplete={mode === 'login' ? 'current-password' : 'new-password'} onSubmitEditing={submit} />
          <ErrorText>{error}</ErrorText>
          <Button label={mode === 'login' ? 'Log in' : 'Create my card'} variant="blue" onPress={submit} loading={busy} />
          <Pressable accessibilityRole="button" onPress={() => { setError(null); setMode(mode === 'login' ? 'register' : 'login'); }} style={{ alignItems: 'center', padding: 8 }}>
            <Text style={{ fontFamily: font.medium, color: colors.blue, fontSize: 15 }}>
              {mode === 'login' ? 'New here? Create a card' : 'Have an account? Log in'}
            </Text>
          </Pressable>
        </View>
      </Screen>
    </KeyboardAvoidingView>
  );
}
