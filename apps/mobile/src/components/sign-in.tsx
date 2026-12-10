import { useState } from 'react';
import { Pressable, StyleSheet, TextInput } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { Spacing } from '@/constants/theme';
import { useTheme } from '@/hooks/use-theme';
import { supabase } from '@/lib/supabase';

/** Email one-time code: no password, and no deep link needed (works in Expo Go). */
export function SignIn() {
  const theme = useTheme();
  const [email, setEmail] = useState('');
  const [code, setCode] = useState('');
  const [sent, setSent] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run(fn: () => Promise<{ error: { message: string } | null }>) {
    setBusy(true);
    setError(null);
    const { error } = await fn();
    setBusy(false);
    if (error) setError(error.message);
    return !error;
  }

  const sendCode = async () => {
    if (await run(() => supabase!.auth.signInWithOtp({ email: email.trim() }))) setSent(true);
  };
  const verify = () => run(() => supabase!.auth.verifyOtp({ email: email.trim(), token: code.trim(), type: 'email' }));

  const input = [styles.input, { color: theme.text, backgroundColor: theme.backgroundElement }];

  return (
    <ThemedView style={styles.fill}>
      <SafeAreaView style={styles.content}>
        <ThemedText type="subtitle">FashRobe</ThemedText>
        <ThemedText type="small" themeColor="textSecondary">
          {sent ? `Enter the 6-digit code we emailed to ${email.trim()}.` : 'Sign in with your email. No password needed.'}
        </ThemedText>

        {sent ? (
          <TextInput
            style={input}
            value={code}
            onChangeText={setCode}
            placeholder="123456"
            placeholderTextColor={theme.textSecondary}
            keyboardType="number-pad"
            autoComplete="one-time-code"
            maxLength={6}
          />
        ) : (
          <TextInput
            style={input}
            value={email}
            onChangeText={setEmail}
            placeholder="you@example.com"
            placeholderTextColor={theme.textSecondary}
            keyboardType="email-address"
            autoCapitalize="none"
            autoComplete="email"
          />
        )}

        {error && <ThemedText type="small">{error}</ThemedText>}

        <Pressable disabled={busy} onPress={sent ? verify : sendCode}>
          <ThemedView type="backgroundSelected" style={[styles.button, busy && { opacity: 0.5 }]}>
            <ThemedText type="smallBold">{sent ? 'Sign in' : 'Email me a code'}</ThemedText>
          </ThemedView>
        </Pressable>
        {sent && (
          <Pressable onPress={() => setSent(false)}>
            <ThemedText type="linkPrimary">Use a different email</ThemedText>
          </Pressable>
        )}
      </SafeAreaView>
    </ThemedView>
  );
}

const styles = StyleSheet.create({
  fill: { flex: 1 },
  content: { flex: 1, justifyContent: 'center', padding: Spacing.four, gap: Spacing.three },
  input: { borderRadius: 12, padding: Spacing.three, fontSize: 16 },
  button: { borderRadius: 999, padding: Spacing.three, alignItems: 'center' },
});
