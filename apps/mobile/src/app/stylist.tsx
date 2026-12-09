import { useMutation } from '@tanstack/react-query';
import { Pressable, StyleSheet, View } from 'react-native';

import { Screen } from '@/components/screen';
import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { Spacing } from '@/constants/theme';
import { api } from '@/lib/api';

const OCCASIONS = ['Office', 'Casual', 'Date night', 'Wedding', 'Gym', 'Travel'];

export default function StylistScreen() {
  const suggest = useMutation({ mutationFn: api.suggestOutfits });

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
