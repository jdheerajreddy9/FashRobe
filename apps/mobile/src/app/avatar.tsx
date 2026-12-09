import { Image } from 'expo-image';
import { Pressable, StyleSheet, View } from 'react-native';

import { Screen } from '@/components/screen';
import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { Spacing } from '@/constants/theme';
import { useAvatar } from '@/lib/avatar-store';
import type { Slot } from '@/types/api';

// Draw order, back to front. The 2D renderer (Skia) will replace these boxes
// with garment cut-outs warped onto the body template's anchor points.
const SLOTS: { slot: Slot; label: string; top: string; height: string }[] = [
  { slot: 'bottom', label: 'Bottom', top: '48%', height: '36%' },
  { slot: 'one_piece', label: 'One-piece', top: '22%', height: '50%' },
  { slot: 'top', label: 'Top', top: '22%', height: '28%' },
  { slot: 'outerwear', label: 'Layer', top: '20%', height: '32%' },
  { slot: 'shoes', label: 'Shoes', top: '86%', height: '10%' },
  { slot: 'accessory', label: 'Accessory', top: '4%', height: '12%' },
];

export default function AvatarScreen() {
  const { equipped, unequip, clear } = useAvatar();

  return (
    <Screen title="Avatar">
      <ThemedView type="backgroundElement" style={styles.stage}>
        <View style={styles.body} />
        {SLOTS.map(({ slot, top, height }) => {
          const item = equipped[slot];
          if (!item) return null;
          return (
            <View key={slot} style={[styles.layer, { top, height } as object]}>
              {item.cutout_url ? (
                <Image source={item.cutout_url} style={styles.fill} contentFit="contain" />
              ) : (
                <ThemedView type="backgroundSelected" style={[styles.fill, styles.placeholder]}>
                  <ThemedText type="small">{item.category}</ThemedText>
                </ThemedView>
              )}
            </View>
          );
        })}
      </ThemedView>

      <View style={styles.slots}>
        {SLOTS.map(({ slot, label }) => (
          <Pressable key={slot} onPress={() => unequip(slot)}>
            <ThemedView type={equipped[slot] ? 'backgroundSelected' : 'backgroundElement'} style={styles.chip}>
              <ThemedText type="small">
                {label}: {equipped[slot]?.category ?? 'empty'}
              </ThemedText>
            </ThemedView>
          </Pressable>
        ))}
      </View>
      <ThemedText type="small" themeColor="textSecondary">
        Tap items in Wardrobe to equip them; tap a slot here to take it off.
      </ThemedText>
      <Pressable onPress={clear}>
        <ThemedText type="linkPrimary">Clear outfit</ThemedText>
      </Pressable>
    </Screen>
  );
}

const styles = StyleSheet.create({
  stage: { aspectRatio: 0.6, borderRadius: 24, overflow: 'hidden', alignItems: 'center' },
  body: {
    position: 'absolute',
    top: '6%',
    bottom: '4%',
    width: '34%',
    borderRadius: 80,
    backgroundColor: '#c9b8a8',
    opacity: 0.5,
  },
  layer: { position: 'absolute', width: '60%', alignSelf: 'center' },
  fill: { flex: 1 },
  placeholder: { alignItems: 'center', justifyContent: 'center', borderRadius: 16, opacity: 0.9 },
  slots: { flexDirection: 'row', flexWrap: 'wrap', gap: Spacing.two },
  chip: { borderRadius: 999, paddingVertical: Spacing.one, paddingHorizontal: Spacing.three },
});
