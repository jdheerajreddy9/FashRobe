import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Image } from 'expo-image';
import { useEffect, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { Spacing } from '@/constants/theme';
import { api } from '@/lib/api';
import { CATEGORY_SLOT, COLORS, FORMALITY } from '@/lib/categories';
import type { Item, ItemUpdate } from '@/types/api';

/** Waits for a scan to finish, then lets the user confirm or fix each item's tags. */
export function ScanReview({ scanId, onDone }: { scanId: string; onDone: () => void }) {
  const scan = useQuery({
    queryKey: ['scan', scanId],
    queryFn: () => api.getScan(scanId),
    refetchInterval: (q) => (q.state.data?.status === 'processing' ? 2000 : false),
  });
  const items = useQuery({
    queryKey: ['items'],
    queryFn: api.listItems,
    enabled: scan.data?.status === 'done',
  });

  const status = scan.data?.status;
  const mine = items.data?.filter((i) => scan.data?.item_ids.includes(i.id)) ?? [];

  return (
    <ThemedView style={styles.fill}>
      <SafeAreaView style={styles.fill}>
        <ScrollView contentContainerStyle={styles.content}>
          <ThemedText type="subtitle">Check your items</ThemedText>
          {(!status || status === 'processing' || status === 'uploaded') && (
            <ThemedText type="small" themeColor="textSecondary">
              Finding each piece of clothing… the first scan after a break can take up to a minute.
            </ThemedText>
          )}
          {status === 'failed' && <ThemedText type="small">That scan failed. Try another photo.</ThemedText>}
          {status === 'done' && mine.length > 0 && (
            <ThemedText type="small" themeColor="textSecondary">
              Found {mine.length} {mine.length === 1 ? 'item' : 'items'}. Fix anything that's wrong.
            </ThemedText>
          )}
          {mine.map((item) => (
            <ReviewCard key={item.id} item={item} />
          ))}
          <Pressable onPress={onDone}>
            <ThemedView type="backgroundSelected" style={styles.button}>
              <ThemedText type="smallBold">Done</ThemedText>
            </ThemedView>
          </Pressable>
        </ScrollView>
      </SafeAreaView>
    </ThemedView>
  );
}

function ReviewCard({ item }: { item: Item }) {
  const queryClient = useQueryClient();
  const [draft, setDraft] = useState<Item>(item);
  useEffect(() => setDraft(item), [item]);

  const save = async (patch: ItemUpdate) => {
    setDraft((d) => ({ ...d, ...patch }));
    await api.updateItem(item.id, patch);
    queryClient.invalidateQueries({ queryKey: ['items'] });
  };
  const toggleColor = (c: string) =>
    save({ colors: draft.colors.includes(c) ? draft.colors.filter((x) => x !== c) : [...draft.colors, c] });

  return (
    <ThemedView type="backgroundElement" style={styles.card}>
      {item.cutout_url && <Image source={item.cutout_url} style={styles.image} contentFit="contain" />}

      <ThemedText type="smallBold">What is it?</ThemedText>
      <Chips
        options={Object.keys(CATEGORY_SLOT)}
        selected={[draft.category]}
        onPress={(c) => save({ category: c, slot: CATEGORY_SLOT[c] })}
      />

      <ThemedText type="smallBold">Colours</ThemedText>
      <Chips options={COLORS} selected={draft.colors} onPress={toggleColor} />

      <ThemedText type="smallBold">How dressy?</ThemedText>
      <Chips
        options={FORMALITY}
        selected={draft.formality ? [FORMALITY[draft.formality - 1]] : []}
        onPress={(f) => save({ formality: FORMALITY.indexOf(f) + 1 })}
      />
    </ThemedView>
  );
}

function Chips({ options, selected, onPress }: { options: string[]; selected: string[]; onPress: (o: string) => void }) {
  return (
    <View style={styles.chips}>
      {options.map((o) => (
        <Pressable key={o} onPress={() => onPress(o)}>
          <ThemedView type={selected.includes(o) ? 'backgroundSelected' : 'background'} style={styles.chip}>
            <ThemedText type="small">{o}</ThemedText>
          </ThemedView>
        </Pressable>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  fill: { flex: 1 },
  content: { padding: Spacing.four, gap: Spacing.three },
  card: { borderRadius: 16, padding: Spacing.three, gap: Spacing.two },
  image: { width: '100%', aspectRatio: 1.2 },
  chips: { flexDirection: 'row', flexWrap: 'wrap', gap: Spacing.one },
  chip: { borderRadius: 999, paddingVertical: Spacing.one, paddingHorizontal: Spacing.two },
  button: { borderRadius: 999, padding: Spacing.three, alignItems: 'center' },
});
