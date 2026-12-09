import { Image } from 'expo-image';
import { Pressable, StyleSheet } from 'react-native';

import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { Spacing } from '@/constants/theme';
import type { Item } from '@/types/api';

export function ItemCard({ item, onPress }: { item: Item; onPress?: () => void }) {
  return (
    <Pressable onPress={onPress} style={({ pressed }) => [styles.card, pressed && { opacity: 0.7 }]}>
      <ThemedView type="backgroundElement" style={styles.inner}>
        {item.cutout_url ? (
          <Image source={item.cutout_url} style={styles.image} contentFit="contain" />
        ) : (
          <ThemedView type="backgroundSelected" style={styles.image} />
        )}
        <ThemedText type="smallBold">{item.category}</ThemedText>
        <ThemedText type="small" themeColor="textSecondary">
          {item.colors.join(', ') || 'untagged'}
        </ThemedText>
      </ThemedView>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  card: { width: '48%' },
  inner: { borderRadius: 16, padding: Spacing.three, gap: Spacing.one },
  image: { width: '100%', aspectRatio: 1, borderRadius: 12 },
});
