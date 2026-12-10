import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import * as Haptics from 'expo-haptics';
import { Image } from 'expo-image';
import { useEffect, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, useWindowDimensions, View } from 'react-native';

import { AvatarCanvas } from '@/components/avatar/avatar-canvas';
import { HAIR_COLORS, SKIN_TONES } from '@/components/avatar/geometry';
import { Screen } from '@/components/screen';
import { ThemedText } from '@/components/themed-text';
import { ThemedView } from '@/components/themed-view';
import { MaxContentWidth, Spacing } from '@/constants/theme';
import { api } from '@/lib/api';
import { useAvatar } from '@/lib/avatar-store';
import { equippedFromIds, randomOutfit } from '@/lib/outfit';
import type { AvatarLook, BodyShape, Hair, Item, Slot } from '@/types/api';

const SLOTS: { slot: Slot; label: string }[] = [
  { slot: 'top', label: 'Top' },
  { slot: 'bottom', label: 'Bottom' },
  { slot: 'one_piece', label: 'Dress' },
  { slot: 'outerwear', label: 'Layer' },
  { slot: 'shoes', label: 'Shoes' },
  { slot: 'accessory', label: 'Extra' },
];
const SHAPES: BodyShape[] = ['slim', 'regular', 'curvy', 'broad'];
const HAIRS: Hair[] = ['buzz', 'short', 'long', 'bun', 'curly'];
const DEFAULT_LOOK: AvatarLook = { body_shape: 'regular', skin_tone: '#C68E6A', hair: 'short', hair_color: '#2B1D14' };

const tap = () => Haptics.selectionAsync().catch(() => {});

export default function AvatarScreen() {
  const { width } = useWindowDimensions();
  const stageWidth = Math.min(width - Spacing.four * 2, MaxContentWidth, 320);
  const queryClient = useQueryClient();
  const { equipped, equip, unequip, setAll } = useAvatar();
  const [slot, setSlot] = useState<Slot>('top');
  const [customising, setCustomising] = useState(false);

  const items = useQuery({ queryKey: ['items'], queryFn: api.listItems });
  const outfits = useQuery({ queryKey: ['outfits'], queryFn: api.listOutfits });
  const saved = useQuery({ queryKey: ['avatar'], queryFn: api.getAvatar });
  const [look, setLook] = useState<AvatarLook>(DEFAULT_LOOK);
  useEffect(() => {
    if (saved.data) setLook(saved.data);
  }, [saved.data]);

  const saveLook = useMutation({ mutationFn: api.putAvatar });
  const saveOutfit = useMutation({
    mutationFn: (ids: string[]) => api.saveOutfit(ids, `Look ${(outfits.data?.length ?? 0) + 1}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['outfits'] }),
  });

  const all = items.data ?? [];
  const inSlot = all.filter((i) => i.slot === slot && i.status === 'active');
  const wornIds = Object.values(equipped).map((i) => i!.id);

  const updateLook = (patch: Partial<AvatarLook>) => {
    tap();
    const next = { ...look, ...patch };
    setLook(next);
    saveLook.mutate(next);
  };

  return (
    <Screen title="Avatar">
      <View style={styles.stage}>
        <AvatarCanvas look={look} equipped={equipped} width={stageWidth} />
      </View>

      <View style={styles.row}>
        <GameButton
          label="Randomise"
          onPress={() => {
            tap();
            setAll(randomOutfit(all));
          }}
        />
        <GameButton
          label={saveOutfit.isPending ? 'Saving…' : 'Save look'}
          disabled={wornIds.length === 0}
          onPress={() => {
            Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => {});
            saveOutfit.mutate(wornIds);
          }}
        />
        <GameButton label={customising ? 'Done' : 'Customise'} onPress={() => setCustomising((c) => !c)} />
      </View>

      {customising ? (
        <Customiser look={look} onChange={updateLook} />
      ) : (
        <>
          {/* Slot bar: like an equipment menu, with how many items each slot has */}
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.row}>
            {SLOTS.map(({ slot: s, label }) => {
              const count = all.filter((i) => i.slot === s && i.status === 'active').length;
              return (
                <Pressable key={s} onPress={() => (tap(), setSlot(s))}>
                  <ThemedView type={slot === s ? 'backgroundSelected' : 'backgroundElement'} style={styles.slotTab}>
                    <ThemedText type="smallBold">{label}</ThemedText>
                    <ThemedText type="small" themeColor="textSecondary">
                      {count}
                    </ThemedText>
                    {equipped[s] && <View style={styles.dot} />}
                  </ThemedView>
                </Pressable>
              );
            })}
          </ScrollView>

          {/* Item carousel for the chosen slot */}
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.row}>
            <Tile label="None" selected={!equipped[slot]} onPress={() => (tap(), unequip(slot))} />
            {inSlot.map((item) => (
              <Tile
                key={item.id}
                item={item}
                selected={equipped[slot]?.id === item.id}
                onPress={() => (tap(), equip(item))}
              />
            ))}
          </ScrollView>
          {inSlot.length === 0 && (
            <ThemedText type="small" themeColor="textSecondary">
              Nothing in this slot yet. Scan some clothes from the Wardrobe tab.
            </ThemedText>
          )}

          {/* Saved loadouts */}
          {(outfits.data?.length ?? 0) > 0 && (
            <>
              <ThemedText type="smallBold">Saved looks</ThemedText>
              <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.row}>
                {outfits.data!.map((o) => (
                  <Pressable key={o.id} onPress={() => (tap(), setAll(equippedFromIds(all, o.item_ids)))}>
                    <ThemedView type="backgroundElement" style={styles.loadout}>
                      <ThemedText type="small">{o.name ?? 'Look'}</ThemedText>
                    </ThemedView>
                  </Pressable>
                ))}
              </ScrollView>
            </>
          )}
        </>
      )}
    </Screen>
  );
}

function Customiser({ look, onChange }: { look: AvatarLook; onChange: (p: Partial<AvatarLook>) => void }) {
  return (
    <View style={styles.custom}>
      <ThemedText type="smallBold">Body shape</ThemedText>
      <View style={styles.wrap}>
        {SHAPES.map((s) => (
          <Chip key={s} label={s} selected={look.body_shape === s} onPress={() => onChange({ body_shape: s })} />
        ))}
      </View>
      <ThemedText type="smallBold">Skin tone</ThemedText>
      <Swatches colors={SKIN_TONES} value={look.skin_tone} onPick={(c) => onChange({ skin_tone: c })} />
      <ThemedText type="smallBold">Hair</ThemedText>
      <View style={styles.wrap}>
        {HAIRS.map((h) => (
          <Chip key={h} label={h} selected={look.hair === h} onPress={() => onChange({ hair: h })} />
        ))}
      </View>
      <Swatches colors={HAIR_COLORS} value={look.hair_color} onPick={(c) => onChange({ hair_color: c })} />
    </View>
  );
}

function Swatches({ colors, value, onPick }: { colors: string[]; value: string; onPick: (c: string) => void }) {
  return (
    <View style={styles.wrap}>
      {colors.map((c) => (
        <Pressable key={c} onPress={() => onPick(c)}>
          <View style={[styles.swatch, { backgroundColor: c }, value.toLowerCase() === c.toLowerCase() && styles.swatchOn]} />
        </Pressable>
      ))}
    </View>
  );
}

function Tile({ item, label, selected, onPress }: { item?: Item; label?: string; selected: boolean; onPress: () => void }) {
  return (
    <Pressable onPress={onPress}>
      <ThemedView type={selected ? 'backgroundSelected' : 'backgroundElement'} style={[styles.tile, selected && styles.tileOn]}>
        {item?.cutout_url ? (
          <Image source={item.cutout_url} style={styles.tileImage} contentFit="contain" />
        ) : (
          <ThemedText type="small">{label ?? item?.category}</ThemedText>
        )}
      </ThemedView>
    </Pressable>
  );
}

function Chip({ label, selected, onPress }: { label: string; selected: boolean; onPress: () => void }) {
  return (
    <Pressable onPress={onPress}>
      <ThemedView type={selected ? 'backgroundSelected' : 'backgroundElement'} style={styles.chip}>
        <ThemedText type="small">{label}</ThemedText>
      </ThemedView>
    </Pressable>
  );
}

function GameButton({ label, onPress, disabled }: { label: string; onPress: () => void; disabled?: boolean }) {
  return (
    <Pressable disabled={disabled} onPress={onPress} style={({ pressed }) => [pressed && { transform: [{ scale: 0.96 }] }]}>
      <View style={[styles.gameButton, disabled && { opacity: 0.4 }]}>
        <ThemedText type="smallBold" style={{ color: '#fff' }}>
          {label}
        </ThemedText>
      </View>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  stage: { alignItems: 'center' },
  row: { flexDirection: 'row', gap: Spacing.two, alignItems: 'center' },
  wrap: { flexDirection: 'row', flexWrap: 'wrap', gap: Spacing.two },
  slotTab: { borderRadius: 14, paddingVertical: Spacing.two, paddingHorizontal: Spacing.three, alignItems: 'center' },
  dot: { position: 'absolute', top: 6, right: 6, width: 7, height: 7, borderRadius: 4, backgroundColor: '#7C6CF2' },
  tile: { width: 84, height: 84, borderRadius: 16, alignItems: 'center', justifyContent: 'center', borderWidth: 2, borderColor: 'transparent' },
  tileOn: { borderColor: '#7C6CF2' },
  tileImage: { width: 70, height: 70 },
  loadout: { borderRadius: 999, paddingVertical: Spacing.two, paddingHorizontal: Spacing.three },
  custom: { gap: Spacing.two },
  chip: { borderRadius: 999, paddingVertical: Spacing.one, paddingHorizontal: Spacing.three },
  swatch: { width: 34, height: 34, borderRadius: 17, borderWidth: 3, borderColor: 'transparent' },
  swatchOn: { borderColor: '#7C6CF2' },
  gameButton: { backgroundColor: '#5B4BC4', borderRadius: 14, paddingVertical: Spacing.two, paddingHorizontal: Spacing.three },
});
