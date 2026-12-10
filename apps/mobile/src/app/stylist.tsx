import { useMutation, useQuery } from '@tanstack/react-query';
import { router } from 'expo-router';
import { Pressable, StyleSheet, View } from 'react-native';

import { Screen } from '@/components/screen';
import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { Spacing } from '@/constants/theme';
import { api } from '@/lib/api';
import { useAvatar } from '@/lib/avatar-store';
import { equippedFromIds } from '@/lib/outfit';

const OCCASIONS = ['Office', 'Casual', 'Date night', 'Wedding', 'Gym', 'Travel'];

export default function StylistScreen() {
  const suggest = useMutation({ mutationFn: api.suggestOutfits });
  const items = useQuery({ queryKey: ['items'], queryFn: api.listItems });
  const setAll = useAvatar((s) => s.setAll);

  return (
    <Screen title="Stylist">
      <ThemedText type="small" themeColor="textSecondary">
        Pick an occasion and get three outfits from clothes you own.
      </ThemedText>
      <View style={styles.row}>
        {OCCASIONS.map((o) => (
          <Pressable key={o} onPress={() => suggest.mutate(o.toLowerCase())}>
            <ThemedView type={suggest.variables === o.toLowerCase() ? 'backgroundSelected' : 'backgroundElement'} style={styles.chip}>
              <ThemedText type="small">{o}</ThemedText>
            </ThemedView>
          </Pressable>
        ))}
      </View>
      {suggest.isPending && <ThemedText type="small">Styling…</ThemedText>}
      {suggest.error && <ThemedText type="small">{suggest.error.message}</ThemedText>}
      {suggest.data?.map((outfit, i) => (
        <ThemedView key={i} type="backgroundElement" style={styles.card}>
          <ThemedText type="smallBold">Outfit {i + 1}</ThemedText>
          <ThemedText type="small">{outfit.reason}</ThemedText>
          <ThemedText type="small" themeColor="textSecondary">
            {outfit.item_ids.length} items
          </ThemedText>
          <Pressable
            onPress={() => {
              setAll(equippedFromIds(items.data ?? [], outfit.item_ids));
              router.navigate('/avatar');
            }}>
            <ThemedText type="linkPrimary">Try it on</ThemedText>
          </Pressable>
        </ThemedView>
      ))}
    </Screen>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: 'row', flexWrap: 'wrap', gap: Spacing.two },
  chip: { borderRadius: 999, paddingVertical: Spacing.two, paddingHorizontal: Spacing.three },
  card: { borderRadius: 16, padding: Spacing.three, gap: Spacing.one },
});
